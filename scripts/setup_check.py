# setup_check.py - sprawdza i przygotowuje Blendera do renderu (uruchamia Claude, nie operator)
#   blender -b --factory-startup --python setup_check.py
# Sprawdza wersje (>= 4.2), karte graficzna dla Cycles i doinstalowuje Pillow do Pythona Blendera
# (finish.py i measure.py dzialaja wtedy przez Blendera - operator nie potrzebuje osobnego Pythona).
import bpy, sys, subprocess
ok = True
v = bpy.app.version
print("BLENDER", bpy.app.version_string)
if v < (4, 2, 0):
    print("BLAD: potrzebny Blender 4.2 lub nowszy"); ok = False
prefs = bpy.context.preferences.addons["cycles"].preferences
found = None
for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
    try:
        prefs.compute_device_type = kind; prefs.get_devices()
        devs = [d.name for d in prefs.devices if d.type == kind]
        if devs: found = (kind, devs); break
    except TypeError: pass
print("GPU", found if found else "BRAK - render tylko na CPU (8K bardzo wolno)")
try:
    import numpy; print("NUMPY", numpy.__version__)
except Exception as e:
    print("BLAD numpy:", e); ok = False
import os
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib")  # Pillow obok skryptow
sys.path.insert(0, LIB)
try:
    import PIL; print("PILLOW", PIL.__version__)
except ImportError:
    print("Instaluje Pillow do", LIB)
    py = sys.executable
    subprocess.call([py, "-m", "ensurepip"])
    r = subprocess.call([py, "-m", "pip", "install", "--disable-pip-version-check", "--target", LIB, "pillow"])
    try:
        import importlib; importlib.invalidate_caches(); import PIL; print("PILLOW", PIL.__version__)
    except ImportError:
        print("BLAD: nie udalo sie zainstalowac Pillow (kod %s)" % r); ok = False
print("WYNIK", "OK" if ok else "PROBLEM")
