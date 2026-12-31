"""Automatické testy dashboardu: data, výpočty, grafy a všechny kombinace filtrů.

Spuštění ze složky, kde je app.py (nebo kod_dashboardu.py):
    python -m unittest discover tests -v
Testy používají jen standardní knihovnu (unittest); server se při nich nespouští.
"""

import sys
import unittest
from pathlib import Path

import plotly.graph_objects as go

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
# V repozitáři se aplikace jmenuje app.py, ve složce k odevzdání kod_dashboardu.py (stejný kód).
try:
    import app as A  # noqa: E402  (cesta k aplikaci se musí doplnit před importem)
except ModuleNotFoundError:
    import kod_dashboardu as A  # noqa: E402

U = A.UKAZATEL
UZEMI = ["Česko"] + A.KRAJE


class TestData(unittest.TestCase):
    """Kontrola vstupních dat: rozsah a součty."""

    def test_rozsah(self):
        self.assertEqual(len(A.df), 152_678)
        self.assertEqual(A.PRVNI_ROK, 2012)
        self.assertEqual(A.POSLEDNI_UPLNY_ROK, 2025)
        self.assertEqual((A.NEUPLNY_ROK, A.POSLEDNI_MESIC), (2026, 8))
        self.assertEqual(len(A.KRAJE), 14)

    def test_soucet_kraju_je_cesko(self):
        for typ in A.SKUPINY:
            kraje = A.rocne_kraje(U, typ).sum()
            cesko = A.rocne("Česko", U, typ)
            self.assertLessEqual((kraje - cesko).abs().max(), 0, typ)

    def test_rezidenti_a_nerezidenti_jsou_celkem(self):
        for uzemi in UZEMI:
            rozdil = (A.rocne(uzemi, U, "rezidenti") + A.rocne(uzemi, U, "nerezidenti")
                      - A.rocne(uzemi, U, "celkem")).abs().max()
            self.assertLessEqual(rozdil, 1, uzemi)

    def test_chybejici_hodnoty_nejsou_nuly(self):
        # ČSÚ některé kombinace nezveřejňuje; v datech zůstávají prázdné.
        self.assertEqual(int(A.df["hoste"].isna().sum()), 34)


class TestVypocty(unittest.TestCase):
    """Kontrolní hodnoty, které uvádíme v prezentaci a dokumentaci."""

    def test_index_cesko_2025(self):
        hodnoty = [round(A.index_2019("Česko", U, t).loc[2025], 1) for t in A.SKUPINY]
        self.assertEqual(hodnoty, [107.0, 113.8, 100.1])

    def test_zakladna_je_100(self):
        for uzemi in UZEMI:
            self.assertAlmostEqual(A.index_2019(uzemi, U, "celkem").loc[2019], 100.0)

    def test_neuplny_rok_2026(self):
        proti_2019, mezirocne = A.index_neuplny("Česko", U, "celkem")
        self.assertEqual((round(proti_2019, 1), round(mezirocne, 1)), (109.0, 3.1))

    def test_praha_2021(self):
        hodnoty = [round(A.index_2019("Hlavní město Praha", U, t).loc[2021], 1) for t in A.SKUPINY]
        self.assertEqual(hodnoty, [29.3, 76.1, 20.7])

    def test_rok_navratu(self):
        t = A.index_kraju_v_case(U, "nerezidenti", 2025)
        self.assertEqual(A.rok_navratu(t.loc["Karlovarský kraj"]), 2024)
        self.assertIsNone(A.rok_navratu(t.loc["Hlavní město Praha"]))

    def test_zmeny_zemi_dávají_celkovou_zmenu(self):
        # Graf E: součet změn všech zemí = změna počtu zahraničních hostů (± skupiny zemí).
        z = A.zmena_zemi("Česko", U, 2025)
        self.assertLess(abs(z["zmena"].sum()), 60_000)

    def test_formatovani(self):
        mezera = A.format_cislo(1000)[1]                    # nezlomitelná mezera mezi tisíci
        self.assertEqual(A.format_cislo(1769303.4), f"1{mezera}769{mezera}303")
        self.assertEqual(A.format_cislo(23.56, 1), "23,6")
        self.assertEqual(A.format_cislo(float("nan")), "\u2014")      # chybějící hodnota = pomlčka
        self.assertEqual(A.format_zmena(-524312), f"\u2212524{mezera}312")   # skutečné minus


class TestNadpisy(unittest.TestCase):
    """Akční nadpisy se počítají z dat."""

    def test_vychozi_stav(self):
        self.assertEqual(A.nadpis_kdy("Česko", U, 2025)[0], "Rekord táhnou domácí hosté")
        self.assertEqual(A.nadpis_kde(A.kraje_tabulka(U, 2025), 2025)[0],
                         "Domácí hosté rostou téměř všude, zahraniční ne")
        self.assertEqual(A.nadpis_odkud("Česko", U, 2025)[0],
                         "Zahraniční hosté se vrátili (+0,1 %), ale jiní")

    def test_rok_2019_je_zakladna(self):
        self.assertIn("srovnávací základna", A.list_odkud("Česko", 2019)[0])

    def test_rok_pred_covidem(self):
        self.assertTrue(A.nadpis_kdy("Česko", U, 2012)[0].startswith("Před covidem"))


class TestCallbacky(unittest.TestCase):
    """Všech 630 kombinací: 15 území × 14 roků × 3 záložky."""

    def test_vsechny_kombinace(self):
        chyby = []
        pocet = 0
        for cil in A.ROKY_SROVNANI:
            for uzemi in UZEMI:
                for nazev, funkce, delka in [("kdy", A.list_kdy, 12), ("kde", A.list_kde, 4),
                                             ("odkud", A.list_odkud, 4)]:
                    pocet += 1
                    try:
                        vystup = funkce(uzemi, cil)
                        self.assertEqual(len(vystup), delka)
                        self.assertTrue(all(isinstance(f, go.Figure) for f in vystup[-2:]))
                        self.assertTrue(vystup[0])                      # nadpis není prázdný
                    except Exception as e:                              # sbíráme všechny chyby
                        chyby.append((nazev, uzemi, cil, repr(e)[:100]))
        self.assertEqual(pocet, 630)
        self.assertEqual(chyby, [])

    def test_neplatny_vyber(self):
        for funkce in (A.list_kdy, A.list_kde, A.list_odkud):
            for uzemi, cil in [(None, 2025), ("Česko", None), ("Neexistující kraj", 2025)]:
                self.assertEqual(funkce(uzemi, cil)[1], A.CHYBI_VYBER)

    def test_mapa_pro_kazdy_rok(self):
        for rok in range(A.PRVNI_ROK, A.POSLEDNI_UPLNY_ROK + 1):
            fig = A.graf_kartogram(A.podil_nerez_kraju(U, rok), "Česko", rok)
            # Mapa je z vyplněných mnohoúhelníků (go.Scatter, fill="toself"), jeden kraj = 1+ obrysů.
            kraje = {t.text.split("</b>")[0][3:] for t in fig.data if t.fill == "toself"}
            self.assertEqual(kraje, set(A.KRAJE), rok)


if __name__ == "__main__":
    unittest.main()
