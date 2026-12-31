# Návrat turistů do Česka po covidu

Autoři: Jirka Urban, Natalia Bobyleva, Maryia Shmatava

Semestrální práce do předmětu **MDIP – Interpretace a prezentace dat** (ZS 2026/2027).
Interaktivní dashboard v Pythonu (Plotly + Dash) o tom, jak se turisté vrátili do českých
hromadných ubytovacích zařízení po pandemii covidu-19. Jedna příběhová linka
**kdy → kde → odkud** a jedna srovnávací základna: **rok 2019 proti zvolenému roku**
(výchozí poslední úplný rok 2025).

## Struktura projektu

| Složka / soubor | Obsah |
| --- | --- |
| `app.py` | dashboard (Dash): data → grafy → layout se záložkami → callbacky → server |
| `priprava_dat.py` | spojení dvou exportů ČSÚ do jednoho CSV (stačí spustit jednou) |
| `export_grafu.py` | uloží grafy dashboardu jako PNG a PDF do `vystupy/` (pro prezentaci) |
| `assets/dashboard.css` | vzhled dashboardu (Dash načítá složku `assets` automaticky) |
| `data/` | hotová data pro dashboard, hranice krajů, popis dat `POPIS_DAT.md`, zdroje ČSÚ v `data/zdroje/` |
| `prezentace/` | storytellingová prezentace a papírový návrh (domácí úkol) |
| `odevzdani/` | soubory k odevzdání ve dvou verzích: `kontrola_kodu/` a `graficka_kontrola/` (prezentace, kód, dokumentace ke kódu, snímky obrazovky s popisy) |
| `vystupy/` | grafy exportované skriptem `export_grafu.py` |
| `nahledy/` | snímky obrazovky všech tří záložek |
| `tests/` | automatické testy (`test_dashboard.py`) a kontrola rozvržení v různých velikostech okna (`kontrola_rozvrzeni.py`) |
| `requirements.txt` | verze knihoven (Dash, Plotly, pandas, openpyxl, Kaleido) |

## Záložky a grafy

| Záložka | Akční nadpis (výchozí stav) | Grafy |
| --- | --- | --- |
| Kdy | Rekord táhnou domácí hosté | 4 KPI v % roku 2019; **A** roční index 2019 = 100; **B** sezónnost (tis. hostů v měsíci) |
| Kde | Domácí hosté rostou téměř všude, zahraniční ne | **C** kartogram: kdo v kraji převažuje (ve zvoleném roce); **D** kraje v % roku 2019 + rok návratu na úroveň 2019 |
| Odkud | Zahraniční hosté se vrátili, ale jiní | **E** změna počtu hostů podle zemí; **F** hlavní trhy v krajích (teplotní mapa) |

Filtry **Území** a **Rok srovnání s 2019** platí pro všechny záložky (na záložce Kde vybrané území
zvýrazní kraj na mapě a v grafu D). Rok lze vybrat 2012–2025: po roce 2019 grafy ukazují návrat
po covidu, roky před ním růst do roku 2019 a rok 2019 je základna (100 %), takže grafy E a F
místo srovnání vyzvou k výběru jiného roku. Akční nadpisy se počítají z dat a mění se s filtry.

## Spuštění

1. Otevřít složku projektu v PyCharmu, Python 3.12, vlastní virtuální prostředí.
2. V terminálu PyCharmu: `python -m pip install -r requirements.txt`
3. Run na `app.py`, potom v prohlížeči http://127.0.0.1:8050/
4. Po změně kódu: Stop, Run a obnovení stránky.

Export obrázků pro prezentaci: Run na `export_grafu.py` → soubory ve `vystupy/`.
PNG/PDF potřebují Kaleido a Chrome (pokud Chrome chybí: v terminálu `plotly_get_chrome`).

## Testy

Z kořenové složky projektu: `python -m unittest discover tests -v` (17 testů, asi 1–2 minuty, jen standardní
knihovna). Ověřují data (součet krajů = Česko, rezidenti + nerezidenti = celkem, chybějící hodnoty nejsou nuly),
kontrolní hodnoty z prezentace, akční nadpisy a všech 630 kombinací filtrů (15 území × 14 roků × 3 záložky).

Volitelná kontrola rozvržení (potřebuje `pip install playwright` a `python -m playwright install chromium`):
v jednom terminálu `python app.py`, ve druhém `python tests/kontrola_rozvrzeni.py`.

## Kontrolní scénáře

| Akce | Očekávaný výsledek |
| --- | --- |
| Výchozí stav (Česko, 2025), záložka Kdy | nadpis „Rekord táhnou domácí hosté“; KPI 107,0 % / 113,8 % / 100,1 %; rok 2026* 109,0 % |
| Území Hlavní město Praha, 2025, Kdy | domácí 127,0 % (+334 tis.), zahraniční 98,5 % (−103 tis.) |
| Pardubický kraj, 2025, Kdy | „Rekord táhnou domácí hosté“ – domácích přibylo +59 tis., zahraničních jen +22 tis. (v procentech je to naopak) |
| Rok srovnání 2020, Kde | „V roce 2020 se žádný kraj nevrátil na úroveň 2019“ |
| Výchozí stav, Kde | domácí nad úrovní 2019 ve 13 ze 14 krajů, zahraniční v 11 ze 14 |
| Výchozí stav, Odkud | „Zahraniční hosté se vrátili (+0,1 %), ale jiní“; nejvíc ubylo Rusko a Čína (−925 tis.) |
| Území Praha na záložce Odkud, pak přepnout na Kdy | výběr zůstane (filtry jsou společné) |
| Rok srovnání 2012, Kde | mapa C za rok 2012; „V roce 2012 měla většina krajů méně hostů než v roce 2019“ |
| Rok srovnání 2019, Odkud | „Rok 2019 je srovnávací základna (100 %)“; grafy E a F vyzvou k výběru jiného roku |
| Data (`priprava_dat.py`) | součet 14 krajů = Česko; rok 2025 je v obou zdrojích stejný |

## Technická řešení

- **Záložky** jsou `dcc.Tabs` / `dcc.Tab`: obsah je přímo
  v záložce, přepínání nepotřebuje callback. Každá záložka má jeden callback pro všechny své výstupy.
- **Společné filtry** stojí nad záložkami, protože příběh kdy → kde → odkud sleduje stále stejné
  území a rok; mapu C i ostatní grafy řídí jeden výběr roku.
- **Roční součty** se spočítají jednou při startu, callbacky jen vybírají hotová čísla
  (odezva do 0,3 s).
- **Mapa** je kreslená jako vyplněné mnohoúhelníky (`go.Scatter`, `fill="toself"`), takže nepotřebuje
  internet ani mapové podklady.
- **Akční nadpisy** se počítají z dat. Kdo růst „táhne“, se určuje podle přírůstku v počtu hostů,
  ne v procentech.
- **Neúplný rok 2026** (leden–srpen) je jen kroužek a srovnává se se stejným obdobím roku 2019.
- **Chybějící údaje** se nedoplňují nulou; neplatný výběr ukáže prázdný graf s vysvětlením.
- **Vzhled** je ve stylech `assets/dashboard.css` (třídy `className`), ne ve slovnících v Pythonu:
  celý dashboard se tak vejde na jednu obrazovku a má i úpravu pro telefon.
- Barvy: jedna barva = jeden význam (modrá = rezidenti, oranžová = nerezidenti,
  šalvějová = všichni hosté / ovládání, šedá = kontext a pokles).

## Data

`data/HUZ_podle_zemi_2012-2026_spojeno.csv` (výstup `priprava_dat.py` ze zdrojů ČSÚ
v `data/zdroje`) a `data/kraje_CR.geojson` (hranice krajů). Podrobný popis sloupců:
[`data/POPIS_DAT.md`](data/POPIS_DAT.md).
Jen hromadná ubytovací zařízení; 2025–2026 předběžná data; chybějící kombinace země × kraj
nedoplňujeme nulou.
