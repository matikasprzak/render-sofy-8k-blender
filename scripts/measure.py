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
