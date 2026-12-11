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
