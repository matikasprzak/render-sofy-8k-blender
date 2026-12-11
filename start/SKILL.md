---
name: render-sofy-start
description: Start renderu sofy 8K – prowadzi operatora krok po kroku: instalacja Blendera, MCP for Blender, pliki, testowe podglądy, kalibracja, finalne 8K.
---

# Render sofy 8K – start dla operatora (krok po kroku)

Ten skill jest przewodnikiem. Merytoryka (ustawienia, liczby, skrypty) jest w głównym skillu
**`render-sofy-8k-blender`** (plik `SKILL.md` w tym samym repozytorium:
https://github.com/matikasprzak/render-sofy-8k-blender). Przeczytaj go przed pierwszym krokiem.

## Zasady prowadzenia rozmowy (dla Claude)

- **Jedno pytanie albo jeden krok naraz.** Czekaj na odpowiedź operatora, zanim przejdziesz dalej.
- Na początku każdego kroku napisz, w którym jesteś miejscu: „Krok 3 z 9 – …”.
- Pisz prostym językiem, bez żargonu; polecenia do wklejenia zawsze w bloku kodu, gotowe do skopiowania,
  dopasowane do systemu operatora (macOS / Windows / Linux).
- **Nigdy nie przechodź do finalnego 8K bez akceptacji podglądów** (kroki 6–8). Render 8K to ~5 min na widok
  na dobrym GPU – błąd kadru czy koloru wykryty dopiero w 8K to stracona godzina.
- Każdą decyzję (wybrany kadr, parametry koloru, wielkość splotu) zapisuj w pliku `dziennik.md` w folderze
  projektu: data, tkanina, polecenie, co operator zaakceptował. Przy kolejnej tkaninie zacznij od dziennika.
- Gdy coś nie działa – poproś o dokładny komunikat błędu lub zrzut ekranu, nie zgaduj.

## Krok 1 – rozpoznanie

Zapytaj (po kolei):
1. Jaki system: macOS (jaki procesor – Apple M1/M2/M3/M4?), Windows czy Linux? Jaka karta graficzna?
2. Czy Blender jest już zainstalowany? Jeśli tak – jaka wersja (Blender → About)?
3. Czy pracujemy w Claude Desktop / Claude Code z dostępem do terminala, czy operator będzie wklejał polecenia sam?
4. Co renderujemy: jaki mebel (nazwa, prawdziwe wymiary w cm), jaka tkanina, ile widoków
   (domyślnie przód, ukos, bok, tył), do czego (sklep – 4K JPG, druk – 8K PNG)?

Ostrzeż, jeśli nie ma GPU (zwykły laptop bez karty / Intel bez Arc): podglądy zadziałają, ale 8K potrwa
godzinami na widok – rozważcie inny komputer.

## Krok 2 – instalacja Blendera

- Pobierz z oficjalnej strony **https://www.blender.org/download/** wersję **4.2 LTS lub nowszą**
  (sprawdzone na 5.3). Nie używaj wersji ze Steama ani z nieznanych stron.
- macOS: otwórz .dmg, przeciągnij Blender do Aplikacji. Ścieżka do programu w terminalu:
  `/Applications/Blender.app/Contents/MacOS/Blender`
- Windows: instalator .msi. Ścieżka zwykle: `"C:\Program Files\Blender Foundation\Blender 4.x\blender.exe"`
  (z numerem wersji).
- Linux: archiwum .tar.xz, rozpakuj, program `blender` w środku.
- Sprawdzenie (operator wkleja, Ty czytasz wynik):
  ```bash
  /Applications/Blender.app/Contents/MacOS/Blender --version
  ```
  Ustal z operatorem skrót: w dalszych poleceniach `blender` = ta pełna ścieżka.
- **GPU:** w Blenderze Edit → Preferences → System → Cycles Render Devices: Mac – **Metal**,
  NVIDIA – **OptiX** (albo CUDA), AMD – **HIP**, Intel Arc – **oneAPI**; zaznacz kartę. Skrypt i tak wybiera GPU
  sam, ale to sprawdza, czy Blender kartę widzi. Jeśli lista jest pusta – zaktualizuj sterowniki karty.

## Krok 3 – narzędzia i skrypty

- Python 3 z bibliotekami (do wykończenia zdjęć i pomiaru koloru):
  ```bash
  python3 -m pip install numpy pillow
  ```
  (Windows: `py -m pip install numpy pillow`.)
- Skrypty: pobierz repo – `git clone https://github.com/matikasprzak/render-sofy-8k-blender`
  albo na stronie repo „Code → Download ZIP” i rozpakuj. Skrypty są w folderze `scripts/`.
- Załóż folder projektu, np. `render-<mebel>-<tkanina>/`, z podfolderami `pliki/`, `podglad/`, `final/`.

## Krok 4 – MCP for Blender (opcjonalnie, polecane przy pracy z Claude)

MCP for Blender pozwala Claude **zajrzeć do otwartego Blendera** (zrzut widoku, sprawdzenie modelu,
materiałów, uruchomienie kodu Python). Bez niego wszystko też działa – przez terminal i obrazy wynikowe.

Instalacja (stan na grudzień 2026, projekt https://github.com/ahujasid/blender-mcp):
1. Zainstaluj `uv` (macOS: `brew install uv`; albo instalator ze strony https://docs.astral.sh/uv/).
   Nie przez `pip install uv`.
2. Najprościej jednym poleceniem (instaluje serwer w Claude Desktop / Claude Code i dodatek do Blendera):
   ```bash
   uvx mcp-for-blender setup
   ```
   Ręcznie: Claude Code – `claude mcp add blender uvx mcp-for-blender`; Claude Desktop – w pliku konfiguracji
   `"mcpServers": {"blender": {"command": "uvx", "args": ["mcp-for-blender"]}}`;
   dodatek do Blendera – `uvx mcp-for-blender install-addon`.
3. Zamknij całkowicie i otwórz ponownie aplikację Claude, otwórz Blender. W widoku 3D klawisz `N` →
   zakładka **MCP for Blender** → „Start MCP Server”, jeśli nie działa.
4. Sprawdzenie: Claude prosi o zrzut widoku (narzędzie `look`) – operator widzi, że działa.

Zasady pracy z MCP:
- **Zapisz pracę w Blenderze przed użyciem MCP** – `execute_blender_code` uruchamia dowolny kod w otwartym Blenderze.
- MCP służy do **oglądania i sprawdzania** (import modelu, wymiary, kierunek frontu, nazwy materiałów, UV,
  podgląd w trybie Material / Rendered). **Rendery rób w tle przez terminal** (`blender -b -P …`), nie w otwartym
  Blenderze: `render_sofa.py` czyści scenę na starcie, a render 8K zablokowałby okno na wiele minut.
- Gotowe obrazy z renderu Claude może pokazać przez `look` (obraz z pliku) albo operator wysyła je do rozmowy.
- Telemetrię dodatku można wyłączyć narzędziem `disable_telemetry`.

## Krok 5 – pliki wejściowe i ich sprawdzenie

Poproś operatora o (do folderu `pliki/`):
- model `.glb` / `.gltf` (inny format → otwórz w Blenderze i wyeksportuj File → Export → glTF 2.0 .glb);
- mapy tkaniny: kolor (basecolor / albedo / diff), normal, opcjonalnie roughness – najlepiej pełna rozdzielczość
  od producenta;
- **zdjęcie próbki tkaniny przy dziennym świetle obok białej kartki** (do koloru);
- **zdjęcie próbki z linijką** (do wielkości splotu);
- czy producent podał format normal map (DirectX / OpenGL) – jeśli nie, sprawdzimy (główny skill, krok 1).

Sprawdzenie modelu (z MCP – zaimportuj i obejrzyj; bez MCP – podgląd z kroku 6 i log skryptu):
- wymiary w logu (`Wymiary modelu [cm]`) zgadzają się z prawdziwym meblem (inaczej: model w złych jednostkach);
- front sofy patrzy w stronę kamery „przod” (inaczej `--rotate 180` / `90` / `-90`);
- log `Material(y) tkaniny` wskazuje tapicerkę, a nie np. nogi (inaczej `--fabric-mat <fragment nazwy>`);
- na tkaninie są UV (inaczej `--boxmap`).
Ustal `--tile-cm` z linijki (główny skill, krok 1.3) i format normal map (`--dx` dla DirectX).

## Krok 6 – podgląd A: kadry (sekundy na widok)

Wszystkie widoki w małej rozdzielczości, żeby sprawdzić kadr, kierunek, materiał:
```bash
blender -b -P scripts/render_sofa.py -- --model pliki/sofa.glb --albedo pliki/kolor.jpg \
  --normal pliki/normal.png --tile-cm 45 --out podglad/A --size 1280x720 --spp 32
python3 scripts/finish.py --dir podglad/A --jpg 1280x720
```
Pokaż operatorowi `podglad/A/*_final.png` (cztery obrazy). Zapytaj: czy kadry są dobre, czy sofa na środku,
czy to właściwa strona, czy tkanina jest na właściwych częściach. Poprawiaj, aż powie „OK”.

## Krok 7 – podgląd B: kolor (jeden widok, ok. 30 s)

```bash
blender -b -P scripts/render_sofa.py -- … --out podglad/B1 --size 1920x1080 --spp 64 --views przod
python3 scripts/finish.py --dir podglad/B1 --jpg 1920x1080
python3 scripts/measure.py pliki/probka.jpg --white X,Y,W,H --fabric X,Y,W,H
python3 scripts/measure.py podglad/B1/przod_final.png --fabric X,Y,W,H
```
Pomóż operatorowi wybrać prostokąty (białą kartkę i płaski kawałek tkaniny, bez cienia i szwów).
Porównaj odcień / nasycenie / jasność, dobierz `--hue --sat --val --gamma` (główny skill, krok 4), zrób B2, B3…
Pokazuj kolejne wersje obok siebie z podpisanymi parametrami. Stop, gdy pomiar się zgadza i operator akceptuje.

## Krok 8 – podgląd C: splot w prawdziwym 8K (wycinek, ok. 1 min)

Splot oceniamy tylko w 8K. Zamiast całego kadru – wycinek z tkaniną (ułamki kadru, y od dołu):
```bash
blender -b -P scripts/render_sofa.py -- … --out podglad/C1 --views przod --region 0.4,0.35,0.6,0.55
```
Operator ogląda w 100% obok zdjęcia z linijką: wielkość splotu (`--tile-cm`), wypukłość (`--relief`),
połysk (`--sheen`, `--spec`), prążki / mora (lampa boczna `--rake`, `--rake-deg`). Plik `podglad/C1/przod.png`
nie przechodzi przez `finish.py` (to tylko wycinek). Powtarzaj do akceptacji.

## Krok 9 – finalne 8K i oddanie

1. Zapisz w `dziennik.md` pełne zaakceptowane polecenie.
2. Uruchom pełny render (domyślnie 8K, 256 próbek, bez odszumiania) do `final/`, potem `finish.py --dir final`.
   Uprzedź o czasie: ~5 min na widok na Macu M4 / dobrej karcie NVIDIA; operator może zostawić komputer.
3. Przejdź z operatorem listę kontrolną z głównego skilla (sekcja 6) na każdym zdjęciu.
4. Oddanie: `<widok>.jpg` (3840 × 2160, do sklepu) i `<widok>_final.png` (8K, archiwum / druk).
5. Kolejne tkaniny tego samego mebla: kroki 7–9 (kadry z kroku 6 zostają). Kolejne meble w tej samej tkaninie:
   krok 6 i od razu 9 – te same parametry tkaniny.
