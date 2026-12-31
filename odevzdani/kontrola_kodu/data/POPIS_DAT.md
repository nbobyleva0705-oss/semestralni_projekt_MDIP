# Popis dat

## HUZ_podle_zemi_2012-2026_spojeno.csv

Hosté a přenocování v hromadných ubytovacích zařízeních (HUZ) podle země trvalého bydliště.
Vzniká skriptem `priprava_dat.py` spojením dvou exportů ČSÚ (viz `zdroje/`).

**Jeden řádek = jeden měsíc × jedno území × jedna skupina hostů**
(Celkem, Rezidenti, Nerezidenti nebo jedna země / skupina zemí).

| Sloupec | Význam | Příklad (Jihomoravský kraj, Němci, červenec 2025) |
| --- | --- | --- |
| `datum` | první den měsíce | 2025-07-01 |
| `rok`, `mesic` | rok a číslo měsíce (1–12) | 2025, 7 |
| `uroven_uzemi` | `stát` (Česko) nebo `kraj` | kraj |
| `uzemi` | Česko nebo název kraje | Jihomoravský kraj |
| `typ_rezidence` | `celkem`, `rezidenti` (z Česka), `nerezidenti` (ze zahraničí), `země`, `skupina zemí` | země |
| `rezidence` | podrobná skupina: Celkem / Rezidenti / Nerezidenti / název země / skupina zemí | Německo |
| `hoste` | počet hostů = příjezdů (osoba, která přijela vícekrát, se počítá vícekrát) | 8 581 |
| `prenocovani` | počet přenocování | 18 552 |
| `prumer_prenocovani` | přenocování na jednoho hosta | 2,162 |
| `predbezne` | `ano` = předběžná data (2025–2026) | ano |
| `zdroj` | ze kterého exportu ČSÚ řádek pochází | ČSÚ DataStat CRU02MT2 |

- Rozsah: leden 2012 – srpen 2026, Česko + 14 krajů, 53 zemí a 5 skupin zemí (Oceánie, ostatní evropské / asijské / africké / americké země), 152 678 řádků.
- Rezidenti + nerezidenti = celkem; nerezidenti = součet zemí a skupin zemí (rozdíl nejvýš 1 host kvůli zaokrouhlení ČSÚ).
- Součet 14 krajů = Česko (kontroluje `priprava_dat.py`).
- Chybějící kombinace země × kraj × měsíc ČSÚ nezveřejňuje (malé počty); **nedoplňujeme je nulou**.
- Roky 2012–2024 pocházejí z Veřejné databáze ČSÚ (020063), roky 2025–2026 z DataStatu
  (CRU02MT2). Rok 2025 je v obou zdrojích a hodnoty se shodují.
- Dashboard používá jen sloupec `hoste` (příběh stojí na počtu hostů).

## kraje_CR.geojson

Hranice 14 krajů (vlastnost `kraj` = název kraje stejný jako ve sloupci `uzemi`).
Zdroj: ČÚZK via geoBoundaries, licence CC BY 4.0.

## zdroje/

| Soubor | Obsah |
| --- | --- |
| `020063-25data020926.zip` | Veřejná databáze ČSÚ 020063, leden 2012 – prosinec 2025 (CSV zabalené kvůli velikosti) |
| `020063-25schema020926.json` | popis sloupců exportu 020063 (schéma ČSÚ) |
| `020063-22dds.docx` | metodika ČSÚ k datové sadě 020063 |
| `DataStat_HUZ_podle_zemi_2025-2026.xlsx` | DataStat ČSÚ CRU02MT2, leden 2025 – srpen 2026 |

Data stažena 9. 10. 2026.
