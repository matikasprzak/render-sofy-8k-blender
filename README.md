# Render sofy 8K w Blenderze

Kompletna instrukcja i skrypty do renderu produktowego sofy w Blenderze (Cycles):
z modelu 3D (`.glb`) i map tkaniny do zdjęć 8K PNG i 4K JPG na białym tle z miękkim cieniem –
tą samą metodą, którą robimy zdjęcia produktowe w OPTISOFA.

- **[start/SKILL.md](start/SKILL.md)** – **zacznij tutaj.** Skill startowy: Claude pyta operatora i prowadzi go
  krok po kroku – instalacja Blendera, MCP for Blender, pliki, testowe podglądy (kadry → kolor → wycinek 8K),
  finalne 8K i kontrola jakości.
- **[SKILL.md](SKILL.md)** – cała instrukcja: wymagania, przygotowanie tekstur, ustawienia światła i tkaniny,
  kadry, kalibracja koloru z próbką, kontrola jakości. Działa też jako *skill* dla Claude
  (wgraj oba pliki SKILL.md w ustawieniach Claude → Skills).
- **[scripts/render_sofa.py](scripts/render_sofa.py)** – render w Blenderze 4.2+ (`blender -b -P render_sofa.py -- …`).
- **[scripts/finish.py](scripts/finish.py)** – białe tło, cień, 8K PNG + 4K JPG (Python, numpy + pillow).
- **[scripts/measure.py](scripts/measure.py)** – pomiar koloru tkaniny względem bieli (zdjęcie próbki albo render).

Szybki start:

```bash
blender -b -P scripts/render_sofa.py -- --model sofa.glb --albedo kolor.jpg --normal normal.png \
  --tile-cm 45 --out proba --size 1280x720 --spp 32 --views przod
python3 scripts/finish.py --dir proba --jpg 1280x720
```

Pełny render 8K: bez `--size` i `--spp` (domyślnie 7680 × 4320, 256 próbek, bez odszumiania).
