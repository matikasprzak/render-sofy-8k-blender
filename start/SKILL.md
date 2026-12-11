---
name: render-sofy-start
description: Start renderu sofy 8K dla operatora bez wiedzy technicznej – Claude sam instaluje Blendera, uruchamia skrypty i prowadzi krok po kroku (Windows i Mac).
---

# Render sofy 8K – start dla operatora (Claude robi wszystko sam)

Operator **nie zna terminala ani programowania** i nie musi. Ty (Claude) sam instalujesz, uruchamiasz,
sprawdzasz i naprawiasz. Operator tylko: odpowiada na proste pytania, wrzuca pliki do folderu, klika
„Zezwól” / „Tak”, gdy komputer pyta o zgodę, i ocenia obrazki („podoba się / nie”).

Merytoryka (ustawienia światła, tkaniny, kadrów, kalibracji, lista kontrolna) jest w głównym skillu
**`render-sofy-8k-blender`** (`SKILL.md` w katalogu głównym repozytorium
https://github.com/matikasprzak/render-sofy-8k-blender). Przeczytaj go przed krokiem 5.

## Zasady (przestrzegaj zawsze)

1. **Nigdy nie każ operatorowi niczego wpisywać w terminalu ani edytować plików.** Wszystkie polecenia
   uruchamiasz sam. Jeśli coś wymaga ręcznej akcji (zgoda systemu, hasło administratora, zdjęcie próbki),
   opisz ją jednym zdaniem, jak dla osoby, która pierwszy raz siedzi przy komputerze: co kliknąć i gdzie.
2. **Jedno pytanie naraz**, najlepiej z gotowymi odpowiedziami do wyboru („A) … B) …”).
   Na początku każdego etapu: „Etap 3 z 8 – …” i jedno zdanie, co się teraz stanie i ile potrwa.
3. **Obrazki pokazujesz, otwierając je na ekranie operatora** (Mac: `open plik.png`; Windows:
   `start "" "plik.png"` w cmd / `Invoke-Item` w PowerShell / `cmd.exe /c start "" plik.png` w Git Bash).
   Kilka wariantów = jedna strona HTML z obrazkami obok siebie i podpisami (A, B, C), otwarta w przeglądarce.
   Sam też oglądaj każdy wynik (odczytaj plik obrazu), zanim go pokażesz – nie pokazuj zepsutych.
4. **Najpierw tanie podglądy, potem 8K.** Kolejność zawsze: kadry (małe) → kolor (Full HD, jeden widok)
   → splot (wycinek 8K) → finał 8K. Do finału tylko po wyraźnym „OK” operatora.
5. **Sam naprawiaj błędy.** Czytaj komunikaty, poprawiaj, uruchamiaj ponownie. Operatorowi mów wynik,
   nie szczegóły techniczne. Po trzech nieudanych próbach tego samego – powiedz prosto, co nie działa,
   i zaproponuj wyjście.
6. Każdą zaakceptowaną decyzję zapisuj w `dziennik.md` w folderze projektu (data, tkanina, pełne polecenie,
   co operator zaakceptował). Przy kolejnej tkaninie zacznij od dziennika.
7. Długie rendery uruchamiaj w tle i sprawdzaj postęp; operatorowi podaj, ile to potrwa i że komputer
   ma zostać włączony, podłączony do prądu, z otwartą pokrywą (Mac: poprzedź polecenie `caffeinate -i`,
   wtedy nie uśnie).

## Etap 0 – zanim zaczniesz (to robi operator, raz)

To jedyna część, którą operator robi sam (napisz mu to tak, jeśli pyta, od czego zacząć):
1. Zainstaluj aplikację **Claude** na komputer (https://claude.ai/download) i zaloguj się.
2. W aplikacji otwórz zakładkę **Code** (praca na tym komputerze – nie w chmurze), wybierz folder, np. Pulpit.
3. Wklej jedno zdanie:
   „Pobierz https://github.com/matikasprzak/render-sofy-8k-blender i poprowadź mnie według start/SKILL.md.”
4. Gdy Claude poprosi o zgodę na uruchomienie polecenia – kliknij **Zezwól** (możesz zaznaczyć,
   żeby nie pytał ponownie w tym folderze).

Uwaga dla Ciebie: renderuj na komputerze operatora (lokalnie). Sesja w chmurze / maszyna wirtualna
nie ma jego karty graficznej – tam 8K nie ma sensu.

## Etap 1 – przygotowanie (Ty, sam)

1. Rozpoznaj system i powłokę: macOS czy Windows, procesor (`uname -m` / `systeminfo`), czy powłoka to
   bash / zsh, Git Bash czy PowerShell – i pisz polecenia w jej składni.
2. Pobierz repozytorium do `Rendery/render-sofy-8k-blender` w wybranym folderze:
   `git clone https://github.com/matikasprzak/render-sofy-8k-blender`; bez gita:
   `curl -L -o repo.zip https://github.com/matikasprzak/render-sofy-8k-blender/archive/refs/heads/main.zip`
   i `tar -xf repo.zip` (działa też na Windows 10/11).
3. Zainstaluj oba skille, żeby następnym razem działały od razu: skopiuj `SKILL.md` do
   `~/.claude/skills/render-sofy-8k-blender/SKILL.md` i `start/SKILL.md` do
   `~/.claude/skills/render-sofy-start/SKILL.md` (Windows: `%USERPROFILE%\.claude\skills\…`).

## Etap 2 – Blender (Ty, sam; operator tylko klika zgodę)

1. **Sprawdź, czy jest:**
   Mac – `/Applications/Blender.app/Contents/MacOS/Blender` (albo `~/Applications/…`);
   Windows – `C:\Program Files\Blender Foundation\Blender*\blender.exe` (weź najnowszy).
   Wersja: `<blender> --version` – musi być **4.2 lub nowsza**.
2. **Jeśli nie ma albo za stary – zainstaluj najnowszą stabilną wersję z oficjalnego źródła:**
   - Windows: `winget install --id BlenderFoundation.Blender -e --silent --accept-package-agreements
     --accept-source-agreements`. Operator zobaczy okno „Czy zezwolić…?” – powiedz mu wcześniej,
     żeby kliknął **Tak**. Bez winget: z https://download.blender.org/release/ weź najnowszy folder
     `BlenderX.Y/`, plik `blender-X.Y.Z-windows-x64.msi`, uruchom `msiexec /i <plik> /qb`.
   - Mac: jeśli jest Homebrew – `brew install --cask blender`. Inaczej: z https://download.blender.org/release/
     najnowszy `blender-X.Y.Z-macos-arm64.dmg` (Apple M1–M4; Intel: `macos-x64`), pobierz `curl -L -o`,
     `hdiutil attach -nobrowse <plik>`, skopiuj `Blender.app` z zamontowanego dysku do `/Applications`
     (brak uprawnień → `~/Applications`), `hdiutil detach`. Nie każ operatorowi niczego przeciągać.
3. **Sprawdzenie i przygotowanie** (wersja, karta graficzna, biblioteka do obrazów – instaluje się sama
   do `scripts/_lib`, osobny Python nie jest potrzebny):
   `<blender> -b --factory-startup --python scripts/setup_check.py`
   Ma się kończyć `WYNIK OK`. `GPU BRAK` → powiedz operatorowi prosto: „Ten komputer nie ma karty
   graficznej, której potrzebuje render. Podglądy zrobimy, ale zdjęcie 8K może trwać kilka godzin na jeden
   widok.” i zapytaj, czy kontynuować, czy zmienić komputer. Na Windows z kartą NVIDIA bez wykrycia –
   zaproponuj aktualizację sterownika (strona NVIDIA, „GeForce Experience / NVIDIA App”) i sprawdź ponownie.
4. Odtąd wszystkie skrypty uruchamiaj przez Blendera (`finish.py` i `measure.py` też):
   `<blender> -b --python scripts/finish.py -- --dir …`.

## Etap 3 – pliki (operator wrzuca, Ty sprawdzasz)

1. Zapytaj: jaki mebel (nazwa, prawdziwe wymiary w cm), jaka tkanina, do czego zdjęcia
   (A – sklep internetowy, B – druk / katalog, C – oba). Domyślne widoki: przód, ukos, bok, tył.
2. Utwórz folder projektu `Rendery/<mebel>-<tkanina>/` z podfolderami `pliki`, `podglad`, `final`
   i **otwórz folder `pliki` na ekranie operatora** (Mac `open`, Windows `explorer`).
   Poproś: „Przeciągnij do tego okna model 3D sofy i pliki tekstur tkaniny, które dostałeś.”
3. Poproś o dwa zdjęcia telefonem (wrzucone do tego samego folderu):
   - próbka tkaniny leżąca na białej kartce A4, przy oknie w dzień (bez słońca na próbce), zdjęcie z góry,
     bez lampy błyskowej i bez filtrów;
   - ta sama próbka z linijką przyłożoną do tkaniny, z bliska, ostro.
4. Rozpoznaj pliki sam: model (`.glb` / `.gltf`; inny format – `.fbx`, `.obj`, `.blend` – przekonwertuj
   Blenderem w tle do `.glb`), mapy po nazwach: kolor (`basecolor`, `albedo`, `diff`, `color`), normal (`normal`,
   `nrm`), szorstkość (`rough`). Mapy `metallic` / `height` / `displacement` nie są potrzebne (height przydaje się
   tylko do sprawdzenia formatu normal map). Czegoś brakuje – poproś konkretnie, jednym zdaniem.
5. Format normal map (DirectX / OpenGL) ustal sam, nie pytaj operatora: jeśli jest mapa wysokości – policz
   korelację kanału zielonego normal map z pionową pochodną wysokości (znak mówi, który format); bez niej –
   zrób dwa małe podglądy kulki / sofy z i bez `--dx` i wybierz ten, w którym splot jest wypukły (światło z góry).
6. Wielkość splotu (`--tile-cm`): policz powtórzenia splotu na 1 cm na zdjęciu z linijką (oglądając zdjęcie)
   i na mapie koloru (np. z widma FFT albo licząc oczka na wycinku) – wzór w głównym skillu, krok 1.3.
   Zapisz w dzienniku, jak to zmierzyłeś.

## Etap 4 – podgląd A: kadry (kilka sekund na widok)

`<blender> -b -P scripts/render_sofa.py -- --model … --albedo … --normal … [--dx] --tile-cm … --out podglad/A
--size 1280x720 --spp 32` + `finish.py --dir podglad/A --jpg 1280x720`.
Najpierw sam sprawdź log i obrazy: wymiary modelu w cm zgodne z meblem (inaczej zła skala modelu), front
w widoku „przód” (inaczej `--rotate 180` / `90` / `-90`), tkanina na tapicerce, a nie na nogach
(`--fabric-mat`), tkanina nie rozciągnięta (`--boxmap`). Popraw, zanim pokażesz.
Potem otwórz operatorowi stronę z czterema widokami i zapytaj: „Czy sofa wygląda dobrze z każdej strony?
A) tak, B) coś jest nie tak – co?”.

## Etap 5 – podgląd B: kolor (ok. pół minuty)

Jeden widok `przod`, `--size 1920x1080 --spp 64 --views przod`. Pomiar `measure.py`: na zdjęciu próbki
(prostokąt białej kartki i płaskiego kawałka tkaniny – wybierz je sam, oglądając zdjęcie) i na renderze.
Dobierz `--hue --sat --val --gamma` (główny skill, krok 4), aż liczby się zgadzają. Operatorowi pokaż stronę:
zdjęcie próbki obok 2–3 najlepszych wariantów, zapytaj „Który kolor jest najbliższy próbce w ręku?
A / B / C, a może żaden – jaśniej, ciemniej, cieplej, zimniej?”. Ekran operatora może przekłamywać – ufaj
pomiarowi, a jego ocenę traktuj jako kierunek.

## Etap 6 – podgląd C: splot w prawdziwym 8K (ok. minuty)

Wycinek z tkaniną w pełnej rozdzielczości: `--views przod --region 0.4,0.35,0.6,0.55` (ułamki kadru, y od dołu;
dobierz tak, żeby objął płaską część siedziska lub oparcia). Pokaż obok zdjęcia z linijką i zapytaj:
„Czy splot jest tej samej wielkości i tak samo wypukły jak na próbce? A) tak, B) za drobny, C) za gruby,
D) za płaski, E) za mocno widoczny / błyszczy.” Popraw `--tile-cm`, `--relief`, `--sheen`, `--spec`, `--rake`
(główny skill, kroki 2 i 4) i powtarzaj do „tak”.

## Etap 7 – finał 8K

1. Zapisz w dzienniku pełne zaakceptowane polecenie.
2. Uprzedź: „Teraz właściwe zdjęcia – ok. 5 minut na widok na nowym Macu albo dobrej karcie NVIDIA,
   razem ok. 20–25 minut. Zostaw komputer włączony i podłączony do prądu.”
3. Uruchom w tle (domyślnie 8K, 256 próbek, bez odszumiania) do `final/`, sprawdzaj postęp, potem
   `finish.py --dir final`.
4. Sam przejdź listę kontrolną z głównego skilla (sekcja 6) na każdym zdjęciu; popraw, co się da, bez pytania.
5. Pokaż operatorowi gotowe JPG na stronie i otwórz folder `final`. Powiedz prosto: „Pliki .jpg są do sklepu
   (4K), pliki *_final.png to pełna jakość 8K do archiwum lub druku.”

## Etap 8 – kolejne tkaniny i meble

- Ta sama sofa, inna tkanina: etapy 3 (tylko tekstury i zdjęcia próbki) → 5 → 6 → 7. Kadry zostają.
- Inny mebel, ta sama tkanina: etap 3 (model) → 4 → 7 z parametrami tkaniny z dziennika.
- Zawsze te same kąty i światło w całej serii.

## MCP for Blender (opcjonalnie – domyślnie NIE instaluj)

Ten proces go nie potrzebuje: rendery idą w tle przez skrypty, a obrazy oglądasz z plików. MCP for Blender
(https://github.com/ahujasid/blender-mcp) przydaje się tylko, gdy trzeba ręcznie poprawić model (np. złe UV,
dziwne części) i chcesz widzieć otwartą scenę Blendera na żywo. Wtedy, za zgodą operatora:
zainstaluj `uv` (oficjalny instalator ze strony https://docs.astral.sh/uv/, nie przez pip), dodaj serwer
`uvx mcp-for-blender` do konfiguracji Claude (Claude Code: `claude mcp add blender uvx mcp-for-blender`),
dodatek do Blendera: `uvx mcp-for-blender install-addon`; operator zamyka i otwiera ponownie aplikację Claude
i Blendera. Przed każdym `execute_blender_code` zapisz scenę (narzędzie uruchamia dowolny kod w otwartym
Blenderze). Nie renderuj 8K w otwartym Blenderze – zawsze w tle przez `render_sofa.py`.
