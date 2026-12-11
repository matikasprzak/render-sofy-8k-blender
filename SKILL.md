---
name: render-sofy-8k-blender
description: Render produktowy sofy 8K w Blenderze (Cycles) z modelu 3D i tekstur tkaniny – kadry, światło, tkanina, kalibracja koloru, 4K JPG do sklepu.
---

# Render sofy 8K w Blenderze – metoda OPTISOFA

Ten skill prowadzi od pliku modelu 3D i map tkaniny do gotowych zdjęć produktowych: 8K PNG (7680 × 4320)
i 4K JPG (3840 × 2160) na białym tle z miękkim cieniem. Wszystkie liczby pochodzą z prawdziwego procesu
OPTISOFA (rendery sof Hug, Cloud, Lazy, Slay i tkanin Fargotex GOLDEN / KEDO, Textafoam, grudzień 2026).
Nie potrzeba planera ani żadnego serwera – tylko Blender i Python.

Pierwszy raz? Zacznij od skilla **`render-sofy-start`** (`start/SKILL.md`): instalacja Blendera i MCP for Blender,
pliki wejściowe, testowe podglądy (kadry → kolor → wycinek 8K) i dopiero potem finalne 8K.

Gdzie wartość była dobierana na oko dla konkretnej tkaniny, skill podaje ją jako **wartość startową**
i opisuje pętlę kalibracji. Nie zgaduj „gotowych” liczb dla nowej tkaniny – zmierz ją (krok 4).

## 0. Co jest potrzebne

- **Blender 4.2 lub nowszy** (sprawdzone na 5.3; skrypt używa nazw wejść Principled BSDF v2:
  `Specular IOR Level`, `Sheen Weight`, `Sheen Roughness`, `Sheen Tint` – w Blenderze 3.x nie zadziała).
- **GPU.** Mac z Apple Silicon (Metal), NVIDIA (OptiX / CUDA), AMD (HIP), Intel Arc (oneAPI). Skrypt wybiera sam.
  Czas odniesienia: Mac M4, 8K, 256 próbek, bez odszumiania – **ok. 5 min na jeden widok**. Bez GPU 8K trwa godzinami.
- **Python z `numpy` i `pillow`** do wykończenia zdjęcia – albo bez osobnego Pythona: `blender -b --python scripts/setup_check.py` doinstaluje Pillow, a `finish.py` / `measure.py` uruchamia się przez Blendera (`blender -b --python finish.py -- --dir …`).
- **Model sofy** w `.glb` / `.gltf` (z UV na tkaninie; jeśli UV są krzywe albo ich nie ma – opcja `--boxmap`).
  Jednostki: metry. Front sofy ma patrzeć na −Y Blendera (glTF eksportowany „przodem” do +Z tak trafia
  po imporcie). Jeśli patrzy gdzie indziej – `--rotate 180` (albo 90 / −90).
- **Mapy tkaniny** od producenta: kolor (albedo / basecolor), normal, opcjonalnie roughness.
  Najlepsze są pełne mapy producenta (u nas 4480 px, bezszwowe) – były wyraźnie lepsze niż te same tkaniny
  zmniejszone do 2048 px. Mapa metallic i height nie są potrzebne (metallic = 0).
- **Fizyczna próbka tkaniny** + linijka + biała kartka – do kalibracji koloru i wielkości splotu.

## 1. Przygotowanie tekstur tkaniny

1. **Format normal map.** Sprawdź, czy normal map jest w formacie DirectX czy OpenGL:
   na wypukłości oświetlonej z góry kanał zielony w OpenGL jest jasny u góry, w DirectX – ciemny.
   Pewniej: porównaj z mapą wysokości (height) – w OpenGL zielony rośnie tam, gdzie wysokość rośnie ku górze obrazka.
   DirectX → dodaj `--dx` (skrypt odwraca zielony). U nas: Fargotex GOLDEN = DirectX, Fargotex KEDO = OpenGL.
2. **Bezszwowość.** Ułóż mapę 2 × 2 w dowolnym programie i obejrzyj łączenia. Widoczna linia co kafel
   daje pasy na całej sofie (mieliśmy to w jednej tkaninie lnianej) – popraw szew przed renderem.
3. **Wielkość kafla (`--tile-cm`).** Ile centymetrów tkaniny pokazuje jedna mapa. Producent rzadko to podaje.
   Zmierz linijką: policz powtórzenia splotu (oczka, prążki) na 1 cm próbki i na mapie,
   `tile_cm = (liczba powtórzeń na całej mapie) / (powtórzeń na 1 cm próbki)`.
   Przykład z praktyki: próbka 7,9 oczka/cm, a przy pierwszym założeniu render dawał 10,8 → splot 1,4× za drobny,
   trzeba było go powiększyć. Pierwsze zgadywanie (30 cm) było za małe; dla tej tkaniny wyszło 45 cm.
   Skrypt sam mierzy gęstość UV modelu, więc `--tile-cm` to prawdziwe centymetry niezależnie od modelu.

## 2. Ustawienia, które działają (i te odrzucone)

| Element | Wartość | Uwagi |
|---|---|---|
| Silnik | Cycles, GPU | |
| Rozdzielczość | 7680 × 4320 | 16:9 |
| Próbki | **256**, adaptacyjne (próg 0,01) | |
| Odszumianie | **wyłączone** | denoiser wygładzał splot tkaniny; szum 8K znika przy zmniejszaniu do 4K |
| Odbicia | max 8 | |
| Tło | przezroczyste (film transparent) + podłoga jako shadow catcher | |
| Kolor | AgX, look **Medium High Contrast**, ekspozycja 0 | wcześniej +0,3 – za jasno |
| Obiektyw | 80 mm, sensor 36 mm | |
| Światło górne „Top” | area 2,5 × 3 m, (0; 0,5; 4) m, **280 W** | |
| Światło przednie „Front” | area 6 × 2 m, (0; −6; 1,6) m, 70 W, bez cienia | |
| Lampa boczna „Rake” | mała twarda area 0,4 × 0,4 m z lewej z przodu, **~35° nad horyzontem** | wydobywa splot; przy ~9° (prawie poziomo) za mocne prążki |
| Druga lampa boczna | lustrzana z prawej, słabsza | tylko ciemne tkaniny (u nas Tobacco: obie po ~80 W) |
| Świat | biały, siła 0,15 | |
| Światła | obracają się razem z kamerą | każdy widok oświetlony tak samo |
| Tkanina – roughness | **~0,85** | 1,0 – „martwa”, niżej – plastik |
| Tkanina – Specular IOR Level | **0,25** (0,08–0,12 dla tkanin z połyskiem) | |
| Tkanina – Sheen | waga ~0,3, roughness 0,5, **zabarwiony kolorem tkaniny** i przyciemniony o 40% | biały połysk dawał świecące łączenia (np. jasnozielona poświata na zielonej tkaninie) |
| Metallic | 0 | |
| HDRI | **odrzucone** | testowane studio HDRI – tkanina wyglądała plastikowo, splot się spłaszczał |

Zasada nadrzędna, którą usłyszeliśmy od właściciela przy ocenie: tkanina ma być **matowa** –
za dużo połysku i odbić wygląda jak „plandeka”. Jeśli masz wątpliwość – mniej połysku.

## 3. Kadry (widoki)

Kamera ustawia się sama: sofa na środku, szerokość sofy = podany ułamek szerokości kadru,
ale sofa nigdy wyżej niż **86%** wysokości kadru.

| Widok | Obrót kamery | Kamera nad horyzontem | Szerokość sofy w kadrze |
|---|---|---|---|
| `przod` | 0° | 13° | 88% |
| `ukos` | −40° | 7° | 93% |
| `bok` | −90° | 4° | 45% |
| `tyl` | 180° | 4° | 94% |

Ujemny obrót = kamera po lewej stronie sofy (patrząc od frontu). Narożniki: dodatkowy ukos od drugiej strony
(+40°, 7°) – dopisz go do słownika `VIEWS` w skrypcie. Seria sof jednej kolekcji: te same kąty dla wszystkich
(u nas przy jednej serii przód 8° zamiast 13° – ważne, żeby cała seria była spójna).

Moduły, pufy, poduszki (małe meble) nie powinny wypełniać kadru jak duża sofa – wtedy wygląda na tę samą
wielkość. Nasza zasada: zapas wokół mebla zależy od jego dłuższego boku – 3 m i więcej → 20%,
~60 cm → 150%, pomiędzy logarytmicznie (1 m ~109%, 1,5 m ~76%, 2 m ~53%). W praktyce: dla małych mebli zmniejsz
trzecią liczbę w `VIEWS` (np. moduł 85 cm ~0,45, poduszka ~0,40).

## 4. Kalibracja koloru i splotu (najważniejszy krok)

Render ma wyglądać jak fizyczna próbka, a nie jak mapa producenta – mapy bywają za jasne, za nasycone
albo w złym odcieniu.

1. **Zdjęcie próbki:** światło dzienne (nie słońce), próbka obok białej kartki / białego stołu,
   najlepiej z kartą ColorChecker. Bez filtrów, bez trybu HDR.
2. **Pomiar** skryptem `measure.py` (niżej): odcień w stopniach, nasycenie i jasność **względem bieli** na zdjęciu.
   Przykłady z naszych pomiarów: beżowa Teak – odcień 31°, nasycenie 0,35, jasność 0,49
   (pierwszy render: 33° / 0,37 / 0,60 – o ~20% za jasno); niebieska Nile – 213°, 0,19–0,22, 0,68–0,74;
   zielona Matcha – 56–60°, 0,25–0,31, ciemna.
3. **Render testowy** jednego widoku (`przod`), zmierz tę samą płaską część tkaniny na `*_final.png`.
4. **Dostrój:** `--hue` (stopnie), `--sat`, `--val`, `--gamma` (>1 przyciemnia średnie tony, nie ruszając bieli).
   Powtarzaj, aż różnica będzie poniżej ~2° odcienia i ~0,03 nasycenia / jasności.
   Uwaga: nasycenie za wysokie o kilka setnych daje „plastikowy” kolor (u nas Nile przy 0,24 zamiast ~0,21 – odrzucone).
5. **Głębia splotu.** `measure.py` podaje stosunek jasnych do ciemnych pikseli tkaniny. Nasze rendery
   wzorcowe (sofa Hug w bouclé, sofa Lazy) miały ~4×, pierwsze płaskie próby ~2×. Za płasko → mocniejsza lampa
   boczna (`--rake`) albo `--relief`; za „retro”, wyraźne prążki → słabsze `--relief` (np. −30%).
6. **Wielkość splotu** sprawdź na 100% powiększenia 8K przy linijce na zdjęciu próbki; kolor oceniaj na całym kadrze.

Wartości startowe, od których zaczynaliśmy każdą tkaninę: `--roughness 0.85 --spec 0.25 --sheen 0.3
--sheen-tint 1 --sheen-dim 0.4 --relief 1`. Ciemne i nasycone tkaniny zwykle potrzebowały mniej połysku
(`--sheen 0.15`, `--spec 0.1`), a jedna ciemnozielona – praktycznie bez połysku (`--sheen 0`).
Tkaniny z mapą połysku jasną na całej powierzchni szarzeją w ciemnych kolorach – wtedy też mniej sheen.

## 5. Procedura krok po kroku

1. Skopiuj trzy skrypty z sekcji 7 do jednego folderu (`render_sofa.py`, `finish.py`, `measure.py`).
2. Szybka próba ustawienia kadru i materiału (kilka sekund):
   ```bash
   blender -b -P render_sofa.py -- --model sofa.glb --albedo kolor.jpg --normal normal.png \
     --tile-cm 45 --out proba --size 1280x720 --spp 32 --views przod
   python3 finish.py --dir proba --jpg 1280x720
   ```
   Sprawdź w logu: nazwę wybranego materiału tkaniny (jeśli zła – `--fabric-mat nazwa`), wymiary modelu
   w cm (czy zgadzają się z prawdziwą sofą), procent szerokości sofy w kadrze.
3. Kalibracja (krok 4) na jednym widoku. **Oceniaj splot tylko na 8K** – przy Full HD różnic w splocie
   nie widać i łatwo przestroić. Do samego koloru wystarczy mniejszy render.
4. Komplet:
   ```bash
   blender -b -P render_sofa.py -- --model sofa.glb --albedo kolor.jpg --normal normal.png --dx \
     --rough roughness.png --tile-cm 45 --hue -2 --sat 0.9 --val 0.85 --out sofa-teak
   python3 finish.py --dir sofa-teak
   ```
   Wynik: `<widok>_final.png` (8K, białe tło z cieniem) i `<widok>.jpg` (4K do sklepu).
5. Testy rób na jednym produkcie – wielkość modelu prawie nie zmienia czasu renderu, a jedna sofa
   wystarcza do oceny tkaniny. Ustawienia tkaniny potem stosuj do wszystkich mebli.
6. Przy kilku wariantach zrób galerię obok siebie (te same kadry) i zapisuj, który wariant wybrano i dlaczego –
   oszczędza to powtarzania tych samych prób przy kolejnej tkaninie.

## 6. Wykończenie i kontrola jakości

`finish.py` robi to samo, co nasz proces:
- tło białe (255), cień tylko z shadow catchera, **siła 0,5**, wygasa z odległością od obrysu sofy
  (rozmycie maski o 1,2% szerokości kadru);
- tylko na sofie: ekspozycja **−0,15 EV** i lekka krzywa S (**kontrast 0,1**);
- JPG: zmniejszenie Lanczos do **3840 × 2160**, wyostrzenie Unsharp Mask (promień 0,8, 60%, próg 2),
  **jakość 92**, bez podpróbkowania koloru. 4K, nie 5K – w sklepie powiększenie zdjęcia ma limit 3840 px.

Lista kontrolna przed wysłaniem:
- [ ] Róg zdjęcia = 255, 255, 255 (`finish.py` wypisuje), brak szarego tła.
- [ ] Sofa nie dotyka krawędzi kadru, jest na środku, nie wyżej niż 86% kadru.
- [ ] Kolor porównany z próbką (pomiar, nie tylko oko); wszystkie widoki w tym samym kolorze.
- [ ] Splot na 100% powiększenia 8K: widoczny, bez mory, bez pasów co kafel, właściwa wielkość względem linijki.
- [ ] Brak świecących łączeń / szwów (za mocny lub biały sheen), brak plastikowego połysku.
- [ ] Cień miękki, sofa „stoi” na podłodze (cień przy nogach), bez czarnej plamy pod spodem.
- [ ] Brak szumu w 4K JPG (w 8K delikatny szum jest normalny przy wyłączonym odszumianiu).
- [ ] Cała seria (wszystkie tkaniny, wszystkie sofy kolekcji) z tymi samymi kątami i światłem.

Problemy i przyczyny, które już mieliśmy:
- **Splot rozmyty, „plastelina”** → włączone odszumianie. Wyłącz, podnieś próbki do 256.
- **Plastik / plandeka** → za dużo specular / sheen albo HDRI. Wróć do wartości z tabeli.
- **Za płasko, bez głębi** → lampa boczna za nisko albo za słaba; sprawdź stosunek jasne/ciemne (~4× wzorce).
- **Prążki / mora w splocie** → lampa boczna za nisko (prawie pozioma) albo splot za drobny względem rozdzielczości.
- **Zielona / różowa poświata na łączeniach** → biały sheen; ustaw `--sheen-tint 1` i `--sheen-dim 0.4`.
- **Tkanina krzywo, rozciągnięta** → złe UV; `--boxmap`.
- **Cała sofa ciemnieje** → za mocny `--gamma` albo za niska ekspozycja; poprawiaj jasność `--val`.

## 7. Skrypty

### render_sofa.py (uruchamiany przez Blendera)

```python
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
```

### finish.py (Python z numpy + pillow albo przez Blendera)

```python
# finish.py - render RGBA -> zdjecie na bialym tle z cieniem, 8K PNG + 4K JPG (metoda OPTISOFA)
# python3 finish.py --dir wyniki  albo bez Pythona:  blender -b --python finish.py -- --dir wyniki
# [--shadow 0.5 --ev -0.15 --contrast 0.1 --jpg 3840x2160 --sharp 0.6]
import argparse, sys, glob, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib"))  # Pillow z setup_check.py
from PIL import Image, ImageFilter
p = argparse.ArgumentParser()
p.add_argument("--dir", required=True)
p.add_argument("--shadow", type=float, default=0.5, help="sila cienia na podlodze")
p.add_argument("--ev", type=float, default=-0.15, help="ekspozycja sofy w EV")
p.add_argument("--contrast", type=float, default=0.1, help="krzywa S na sofie")
p.add_argument("--jpg", default="3840x2160")
p.add_argument("--quality", type=int, default=92)
p.add_argument("--sharp", type=float, default=0.6)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
for f in sorted(glob.glob(os.path.join(a.dir, "*.png"))):
    if f.endswith(("_mask.png", "_final.png")): continue
    m = f[:-4] + "_mask.png"
    if not os.path.exists(m): continue
    im = Image.open(f); im.load()
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255.0
    rgb, al = arr[..., :3], arr[..., 3:4]
    mk = Image.open(m).convert("RGBA").getchannel("A")
    M = np.asarray(mk, dtype=np.float32)[..., None] / 255.0
    Hh, Ww = M.shape[:2]
    # cien: alfa poza sofa, wygaszana z odlegloscia od obrysu
    near = np.asarray(mk.filter(ImageFilter.GaussianBlur(0.012 * Ww)), dtype=np.float32)[..., None] / 255.0
    fade = np.clip(near * 2.5, 0, 1) ** 1.5
    sh = np.clip(al * (1 - M), 0, 1) * a.shadow * fade
    bg = 1.0 - sh  # biale tlo przyciemnione cieniem (lapacz cienia daje czarny kolor)
    c = np.clip(rgb * 2 ** a.ev, 0, 1)
    c = c + a.contrast * (c - 0.5) * 4 * c * (1 - c)
    out = np.clip(c * M + bg * (1 - M), 0, 1)
    full = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
    base = f[:-4]
    full.save(base + "_final.png")
    jw, jh = (int(v) for v in a.jpg.split("x"))
    small = full.resize((jw, jh), Image.LANCZOS)
    if a.sharp > 0: small = small.filter(ImageFilter.UnsharpMask(radius=0.8, percent=int(100 * a.sharp), threshold=2))
    small.save(base + ".jpg", quality=a.quality, subsampling=0, optimize=True)
    # kontrola: srodek kadru (tkanina) i rog (tlo musi byc 255)
    cx = out[Hh // 2 - 20:Hh // 2 + 20, Ww // 2 - 20:Ww // 2 + 20].mean(axis=(0, 1)) * 255
    print("%s: srodek RGB %s, rog %s" % (os.path.basename(base), cx.round(), (out[5, 5] * 255).round()))
```

### measure.py (pomiar koloru)

```python
# measure.py - kolor tkaniny wzgledem bieli (zdjecie probki albo render)
# (albo: blender -b --python measure.py -- <te same argumenty>)
# python3 measure.py zdjecie.jpg --white x,y,w,h --fabric x,y,w,h
# render (tlo i tak biale): python3 measure.py przod_final.png --fabric x,y,w,h
import argparse, sys, os, colorsys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib"))  # Pillow z setup_check.py
from PIL import Image
p = argparse.ArgumentParser(); p.add_argument("img")
p.add_argument("--white", help="prostokat bialej kartki / stolu: x,y,w,h")
p.add_argument("--fabric", required=True, help="prostokat tkaniny: x,y,w,h")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
im = np.asarray(Image.open(a.img).convert("RGB"), dtype=np.float64) / 255
def patch(s):
    x, y, w, h = (int(v) for v in s.split(",")); return im[y:y + h, x:x + w].reshape(-1, 3)
f = patch(a.fabric)
wref = patch(a.white).mean(0) if a.white else np.ones(3)
c = np.clip(f.mean(0) / wref, 0, 1)
h, s, v = colorsys.rgb_to_hsv(*c)
lum = f @ [0.2126, 0.7152, 0.0722]
hi, lo = np.percentile(lum, 95), np.percentile(lum, 5)
print("odcien %.0f st., nasycenie %.2f, jasnosc %.2f (wzgledem bieli)" % (h * 360, s, v))
print("glebia splotu: jasne/ciemne %.1fx, rozrzut %.1f" % (hi / max(lo, 1e-3), lum.std() * 255))
```

Sprawdzone: skrypty uruchomione w Blenderze 5.3.1 (moduł `bpy`) na modelu testowym – import, automatyczny materiał
tkaniny, gęstość UV, cztery widoki, maski, wykończenie i JPG działają. Czas 8K na GPU podany z renderów na Macu M4.

## 8. Jak pracować z tym skillem (dla Claude)

- Zapytaj o: plik modelu, mapy tkaniny, wymiary prawdziwej sofy, zdjęcie próbki z białą kartką, jakie widoki.
- Zanim ruszy 8K: jedna szybka próba (sekcja 5, krok 2), pokaż wynik i log (materiał, wymiary, kadr).
- Kalibruj na jednym widoku, pokazuj warianty obok siebie, proś o ocenę; zapisuj wybrane parametry.
- Nie zmieniaj świateł, kątów ani wykończenia w środku serii – spójność serii jest ważniejsza niż pojedyncze zdjęcie.
