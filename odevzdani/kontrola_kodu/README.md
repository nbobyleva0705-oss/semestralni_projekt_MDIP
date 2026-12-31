# Návrat turistů do Česka po covidu – soubory k odevzdání

Jiří Urban, Natalia Bobyleva, Maryia Shmatava · MDIP Interpretace a prezentace dat · ZS 2026/2027

| Soubor / složka | Obsah |
| --- | --- |
| `kod_dashboardu.py` | kompletní kód dashboardu (Python, Plotly, Dash); totožný s `app.py` v repozitáři |
| `data/` | data, která kód načítá: spojená tabulka ČSÚ (CSV), hranice krajů (GeoJSON), popis dat |
| `assets/dashboard.css` | vzhled dashboardu (Dash ho načítá automaticky) |
| `requirements.txt` | verze knihoven |
| `prezentace_kod.pdf` | prezentace (PDF) |
| `dokumentace_kod.pdf` | dokumentace ke kódu ve stylu referenčního manuálu |
| `snimky_popis.pdf`, `snimky/` | grafický výstup: snímky obrazovky s popisy (PDF) a všechny snímky v PNG |
| `tests/` | automatické testy: `python -m unittest discover tests -v` (17 testů); volitelná kontrola rozvržení |

## Spuštění

```
python -m venv .venv
.venv\Scripts\activate            (Windows; macOS/Linux: source .venv/bin/activate)
python -m pip install -r requirements.txt
python kod_dashboardu.py
```

Potom v prohlížeči http://127.0.0.1:8050/ . Celý projekt včetně skriptu pro přípravu dat
a zdrojových exportů ČSÚ: https://github.com/nbobyleva0705-oss/semestralni_projekt_MDIP
