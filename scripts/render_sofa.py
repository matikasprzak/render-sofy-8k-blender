# render_sofa.py - render produktowy sofy w Blenderze (Cycles), metoda OPTISOFA.
# Uruchomienie:
#   blender -b -P render_sofa.py -- --model sofa.glb --albedo kolor.jpg --normal normal.png \
#       --rough roughness.png --tile-cm 45 --out wyniki --views przod,ukos,bok,tyl
# Wynik w --out: <widok>.png (render RGBA, 16 bit) i <widok>_mask.png (sylwetka sofy).
# Potem: python3 finish.py --dir wyniki  (tlo, cien, 8K PNG + 4K JPG)
import bpy, sys, math, argparse, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--model", required=True)
p.add_argument("--albedo", required=True, help="mapa koloru tkaniny (sRGB)")
p.add_argument("--normal", help="normal map tkaniny")
p.add_argument("--dx", action="store_true", help="normal map w formacie DirectX (odwroc zielony)")
p.add_argument("--rough", help="mapa szorstkosci (opcjonalna)")
p.add_argument("--tile-cm", type=float, required=True, help="ile cm tkaniny pokazuje jeden kafel tekstury")
p.add_argument("--fabric-mat", default="", help="fragmenty nazw materialow tkaniny, po przecinku (domyslnie: material o najwiekszej powierzchni)")
p.add_argument("--boxmap", action="store_true", help="rzut pudelkowy zamiast UV (krzywe / brak UV)")
p.add_argument("--rotate", type=float, default=0, help="obrot modelu w stopniach (front sofy ma patrzec na -Y)")
p.add_argument("--hue", type=float, default=0, help="obrot odcienia w stopniach")
p.add_argument("--sat", type=float, default=1.0)
p.add_argument("--val", type=float, default=1.0)
p.add_argument("--gamma", type=float, default=1.0, help=">1 przyciemnia srednie tony")
p.add_argument("--relief", type=float, default=1.0, help="sila normal map (wypuklosc splotu)")
p.add_argument("--roughness", type=float, default=0.85)
p.add_argument("--spec", type=float, default=0.25, help="Specular IOR Level")
p.add_argument("--sheen", type=float, default=0.3, help="Sheen Weight (polysk welurowy)")
p.add_argument("--sheen-rough", type=float, default=0.5)
p.add_argument("--sheen-tint", type=float, default=1.0, help="0 = bialy polysk, 1 = w kolorze tkaniny")
p.add_argument("--sheen-dim", type=float, default=0.4, help="przyciemnienie zabarwionego polysku")
p.add_argument("--patches", type=float, default=0.0, help="delikatne plamy jasnosci tkaniny, np. 0.1-0.2")
p.add_argument("--views", default="przod,ukos,bok,tyl")
p.add_argument("--size", default="7680x4320")
p.add_argument("--spp", type=int, default=256)
p.add_argument("--denoise", action="store_true", help="NIE zalecane - wygladza splot")
p.add_argument("--mm", type=float, default=80)
p.add_argument("--exposure", type=float, default=0.0)
p.add_argument("--look", default="Medium High Contrast")
p.add_argument("--top", type=float, default=280, help="moc lampy gornej [W]")
p.add_argument("--front", type=float, default=70, help="moc lampy przedniej [W]")
p.add_argument("--rake", type=float, default=120, help="moc lampy bocznej wydobywajacej splot [W], 0 = wylaczona")
p.add_argument("--rake-deg", type=float, default=35, help="wysokosc lampy bocznej nad horyzontem")
p.add_argument("--rake2", type=float, default=0, help="druga lampa boczna z prawej [W] (ciemne tkaniny)")
p.add_argument("--world", type=float, default=0.15)
p.add_argument("--region", default="", help="podglad wycinka: x0,y0,x1,y1 jako ulamki kadru (0-1, y od dolu), np. 0.4,0.3,0.6,0.5")
p.add_argument("--out", default="render")
a = p.parse_args(argv)

VIEWS = {  # yaw (st.), elewacja (st.), szerokosc sofy w kadrze
    "przod": (0, 13, 0.88), "ukos": (-40, 7, 0.93), "bok": (-90, 4, 0.45), "tyl": (180, 4, 0.94)}
FITH = 0.86  # sofa nigdy wyzej niz 86% kadru
os.makedirs(a.out, exist_ok=True)
W, H = (int(v) for v in a.size.lower().split("x"))

# --- scena
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.model))
meshes = [o for o in sc.objects if o.type == "MESH"]
root = bpy.data.objects.new("SOFA", None); sc.collection.objects.link(root)
for o in sc.objects:
    if o.parent is None and o is not root: o.parent = root
root.rotation_euler.z = math.radians(a.rotate)
bpy.context.view_layer.update()

def world_pts():
    pts = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        e = o.evaluated_get(dg); m = e.to_mesh(); mw = o.matrix_world
        step = max(1, len(m.vertices) // 20000)
        pts += [mw @ v.co for v in m.vertices[::step]]
        e.to_mesh_clear()
    return pts
pts = world_pts()
mn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
mx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
root.location = Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))
bpy.context.view_layer.update()
pts = world_pts()
dims = mx - mn
print("Wymiary modelu [cm]: %.0f x %.0f x %.0f" % (dims.x * 100, dims.y * 100, dims.z * 100))

# --- material tkaniny
def area_of(mat):
    s = 0.0
    for o in meshes:
        for poly in o.data.polygons:
            if poly.material_index < len(o.material_slots) and o.material_slots[poly.material_index].material == mat:
                s += poly.area
    return s
mats = {s.material for o in meshes for s in o.material_slots if s.material}
if a.fabric_mat:
    keys = [k.strip().lower() for k in a.fabric_mat.split(",") if k.strip()]
    fabric = [m for m in mats if any(k in m.name.lower() for k in keys)]
else:
    fabric = [max(mats, key=area_of)]
print("Material(y) tkaniny:", [m.name for m in fabric])

def uv_per_m():
    import bmesh
    uva = wa = 0.0
    for o in meshes:
        if not o.data.uv_layers: continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        lay = bm.loops.layers.uv.active
        for f in bm.faces:
            if f.material_index >= len(o.material_slots) or o.material_slots[f.material_index].material not in fabric: continue
            uv = [l[lay].uv for l in f.loops]
            s = 0.0
            for i in range(1, len(uv) - 1):
                s += abs((uv[i].x - uv[0].x) * (uv[i + 1].y - uv[0].y) - (uv[i + 1].x - uv[0].x) * (uv[i].y - uv[0].y)) / 2
            uva += s; wa += f.calc_area()
        bm.free()
    return math.sqrt(uva / wa) if wa and uva else 0.0

def img(path, srgb):
    im = bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    return im

def build_fabric():
    m = bpy.data.materials.new("TKANINA"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); bsdf = N.new("ShaderNodeBsdfPrincipled")
    L.new(bsdf.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    if a.boxmap:
        L.new(tc.outputs["Object"], mp.inputs[0]); s = 100.0 / a.tile_cm
    else:
        L.new(tc.outputs["UV"], mp.inputs[0])
        d = uv_per_m()
        if not d: sys.exit("Model nie ma UV na tkaninie - uzyj --boxmap")
        s = (100.0 / a.tile_cm) / d
        print("Gestosc UV: %.2f UV/m -> skala mapowania %.3f" % (d, s))
    mp.inputs["Scale"].default_value = (s, s, s)
    def tex(path, srgb):
        t = N.new("ShaderNodeTexImage"); t.image = img(path, srgb)
        if a.boxmap: t.projection = "BOX"; t.projection_blend = 0.3
        L.new(mp.outputs[0], t.inputs[0]); return t
    col = tex(a.albedo, True)
    hs = N.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = 0.5 + a.hue / 360.0
    hs.inputs["Saturation"].default_value = a.sat
    hs.inputs["Value"].default_value = a.val
    L.new(col.outputs[0], hs.inputs["Color"])
    gm = N.new("ShaderNodeGamma"); gm.inputs[1].default_value = a.gamma
    L.new(hs.outputs[0], gm.inputs[0]); base = gm.outputs[0]
    if a.patches > 0:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.4
        L.new(tc.outputs["Object"], nz.inputs[0])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs[1].default_value, mr.inputs[2].default_value = 0.35, 0.65
        mr.inputs[3].default_value, mr.inputs[4].default_value = 1 - a.patches, 1 + a.patches
        L.new(nz.outputs[0], mr.inputs[0])
        mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
        mul.inputs[0].default_value = 1.0
        L.new(base, mul.inputs[6]); L.new(mr.outputs[0], mul.inputs[7]); base = mul.outputs[2]
    L.new(base, bsdf.inputs["Base Color"])
    if a.rough:
        r = tex(a.rough, False); rr = N.new("ShaderNodeMapRange")
        rr.inputs[3].default_value = max(0, a.roughness - 0.1); rr.inputs[4].default_value = min(1, a.roughness + 0.1)
        L.new(r.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = a.roughness
    if a.normal:
        n = tex(a.normal, False); src = n.outputs[0]
        if a.dx:
            sp = N.new("ShaderNodeSeparateColor"); cb = N.new("ShaderNodeCombineColor"); inv = N.new("ShaderNodeMath")
            inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
            L.new(src, sp.inputs[0]); L.new(sp.outputs[0], cb.inputs[0]); L.new(sp.outputs[1], inv.inputs[1])
            L.new(inv.outputs[0], cb.inputs[1]); L.new(sp.outputs[2], cb.inputs[2]); src = cb.outputs[0]
        nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = a.relief
        L.new(src, nm.inputs["Color"]); L.new(nm.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Specular IOR Level"].default_value = a.spec
    bsdf.inputs["Sheen Weight"].default_value = a.sheen
    bsdf.inputs["Sheen Roughness"].default_value = a.sheen_rough
    if a.sheen > 0 and a.sheen_tint > 0:
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[0].default_value = a.sheen_tint
        mix.inputs[6].default_value = (1, 1, 1, 1); L.new(base, mix.inputs[7])
        dim = N.new("ShaderNodeMix"); dim.data_type = "RGBA"; dim.blend_type = "MULTIPLY"
        dim.inputs[0].default_value = 1.0
        v = 1 - a.sheen_dim; dim.inputs[7].default_value = (v, v, v, 1)
        L.new(mix.outputs[2], dim.inputs[6]); L.new(dim.outputs[2], bsdf.inputs["Sheen Tint"])
    return m
fab = build_fabric()
for o in meshes:
    for s in o.material_slots:
        if s.material in fabric: s.material = fab

# --- podloga (lapacz cienia), swiat
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
floor = bpy.context.active_object; floor.is_shadow_catcher = True
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = a.world

# --- swiatla (obracaja sie razem z kamera: uchwyt RIG)
rig = bpy.data.objects.new("RIG", None); sc.collection.objects.link(rig)
aim = bpy.data.objects.new("AIM", None); aim.location = (0, 0, 0.4); sc.collection.objects.link(aim)
def area(name, loc, sx, sy, power, shadow=True):
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = sx, sy
    d.energy = power; d.use_shadow = shadow
    o = bpy.data.objects.new(name, d); o.location = loc; o.parent = rig; sc.collection.objects.link(o)
    c = o.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
area("Top", (0, 0.5, 4), 2.5, 3, a.top)
area("Front", (0, -6, 1.6), 6, 2, a.front, shadow=False)
rz = 0.4 + 5 * math.tan(math.radians(a.rake_deg))
if a.rake > 0: area("Rake", (-4, -3, rz), 0.4, 0.4, a.rake)
if a.rake2 > 0: area("Rake2", (4, -3, rz), 0.4, 0.4, a.rake2)

# --- render
r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = 100
r.film_transparent = True
if a.region:
    x0, y0, x1, y1 = (float(v) for v in a.region.split(","))
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = x0, y0, x1, y1
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"; r.image_settings.color_depth = "16"
cy = sc.cycles; cy.samples = a.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.01
cy.use_denoising = a.denoise; cy.max_bounces = 8
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
    try:
        prefs.compute_device_type = kind; prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices: d.use = d.type == kind
            cy.device = "GPU"; print("GPU:", kind); break
    except TypeError: pass
else:
    print("UWAGA: brak GPU - render na CPU (8K moze trwac godzinami)")
vs = sc.view_settings; vs.view_transform = "AgX"; vs.exposure = a.exposure
for look in (a.look, "AgX - " + a.look):
    try: vs.look = look; break
    except TypeError: pass
print("Look:", vs.look)

# --- kamera z automatycznym kadrem
cd = bpy.data.cameras.new("CAM"); cd.lens = a.mm; cd.sensor_width = 36; cd.sensor_fit = "HORIZONTAL"
cam = bpy.data.objects.new("CAM", cd); sc.collection.objects.link(cam); sc.camera = cam
ctr = Vector((0, 0, (mx.z - mn.z) / 2))
def place(yaw, el, dist, tgt):
    y, e = math.radians(yaw), math.radians(el)
    cam.location = tgt + dist * Vector((math.sin(y) * math.cos(e), -math.cos(y) * math.cos(e), math.sin(e)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
def frame():
    q = [world_to_camera_view(sc, cam, v) for v in pts]
    x0, x1 = min(v.x for v in q), max(v.x for v in q); y0, y1 = min(v.y for v in q), max(v.y for v in q)
    return x0, x1, y0, y1
def fit(yaw, el, want):
    dist, tgt = 2 * max(dims) + 3, ctr.copy()
    for _ in range(60):
        place(yaw, el, dist, tgt)
        x0, x1, y0, y1 = frame()
        k = max((x1 - x0) / want, (y1 - y0) / FITH)
        dist *= 1 + (k - 1) * 0.7
        # przesun cel tak, by sofa byla na srodku kadru
        right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0)); up = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
        fw = 2 * dist * math.tan(math.atan(18 / a.mm)); fh = fw * H / W
        tgt += right * ((x0 + x1) / 2 - 0.5) * fw * 0.7 + up * ((y0 + y1) / 2 - 0.5) * fh * 0.7
    place(yaw, el, dist, tgt)
    x0, x1, y0, y1 = frame()
    print("  sofa w kadrze: szer. %.0f%%, wys. %.0f%%" % ((x1 - x0) * 100, (y1 - y0) * 100))

for name in a.views.split(","):
    name = name.strip(); yaw, el, want = VIEWS[name]
    rig.rotation_euler.z = math.radians(yaw)
    floor.hide_render = False; sc.view_layers[0].material_override = None
    cy.samples = a.spp; cy.use_denoising = a.denoise
    print("Widok", name); fit(yaw, el, want)
    r.filepath = os.path.join(os.path.abspath(a.out), name + ".png")
    bpy.ops.render.render(write_still=True)
    if a.region: continue  # wycinek do oceny splotu - bez maski
    # maska sylwetki: bez podlogi, 4 probki
    floor.hide_render = True; cy.samples = 4; cy.use_denoising = False
    r.image_settings.color_depth = "8"
    r.filepath = os.path.join(os.path.abspath(a.out), name + "_mask.png")
    bpy.ops.render.render(write_still=True)
    r.image_settings.color_depth = "16"
print("Gotowe:", os.path.abspath(a.out))
