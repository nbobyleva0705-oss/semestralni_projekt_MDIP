"""Export grafů dashboardu do PNG a PDF pro storytellingovou prezentaci.

Cíl: stejné grafy jako v dashboardu uložit jako obrázky do složky vystupy/.
Export přes fig.write_image(...). PNG/PDF vyžadují Kaleido a Chrome
(Kaleido 1.x si Chrome umí stáhnout sám: příkazem plotly_get_chrome v terminálu).
Spuštění: Run v PyCharmu (dashboard při tom nemusí běžet).
Ověření: ve složce vystupy/ vzniknou soubory A_index_Cesko_2025.png … F_trhy_kraju_2025.png.
"""

from pathlib import Path

import app as dashboard      # grafy bereme přímo z app.py, aby obrázky byly stejné jako v dashboardu

SLOZKA = Path(__file__).resolve().parent / "vystupy"
UZEMI = "Česko"
CIL = dashboard.POSLEDNI_UPLNY_ROK
U = dashboard.UKAZATEL


def grafy():
    """Slovník název souboru → graf (go.Figure) pro Česko a rok CIL; mapa C také za rok 2019."""
    tab = dashboard.kraje_tabulka(U, CIL)
    return {
        f"A_index_Cesko_{CIL}": dashboard.graf_index(UZEMI, U, CIL),
        f"B_sezonnost_Cesko_{CIL}": dashboard.graf_sezonnost(UZEMI, U, CIL),
        f"C_mapa_{dashboard.ZAKLAD}": dashboard.graf_kartogram(
            dashboard.podil_nerez_kraju(U, dashboard.ZAKLAD), UZEMI, dashboard.ZAKLAD),
        f"C_mapa_{CIL}": dashboard.graf_kartogram(dashboard.podil_nerez_kraju(U, CIL), UZEMI, CIL),
        f"D_kraje_{CIL}": dashboard.graf_cinky_kraju(tab, U, CIL, UZEMI),
        f"E_zeme_Cesko_{CIL}": dashboard.graf_mustek(UZEMI, U, CIL),
        f"F_trhy_kraju_{CIL}": dashboard.graf_trhy_kraju(U, CIL, UZEMI),
    }


def uloz_vystupy():
    """Uloží každý graf z grafy() jako PNG (2× rozlišení) a PDF do složky vystupy/."""
    SLOZKA.mkdir(exist_ok=True)
    for nazev, fig in grafy().items():
        # Pevná velikost: v dashboardu se graf přizpůsobuje kartě, obrázek potřebuje rozměr.
        fig.update_layout(width=1200, height=700)
        fig.write_image(SLOZKA / f"{nazev}.png", scale=2)
        fig.write_image(SLOZKA / f"{nazev}.pdf")
        print("uloženo:", nazev)


if __name__ == "__main__":
    uloz_vystupy()
