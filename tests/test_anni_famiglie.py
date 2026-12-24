"""Test degli anni del confronto e delle famiglie dal file madre (data/build.py) su dati INVENTATI:
questo repo è pubblico.

    /usr/bin/python3 -m unittest discover -s tests
"""
import datetime
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))
import build as B  # noqa: E402

try:
    import openpyxl
except ImportError:  # il Python di Homebrew non ce l'ha: usare /usr/bin/python3
    openpyxl = None

SEGRETI = ["cl000111.xx", "PWD-SEGRETA-123"]


class TestAnniConfronto(unittest.TestCase):
    def test_prima_del_cambio(self):
        fisso = {"a": 2025, "b": 2026, "taglio": "12-31"}
        self.assertEqual(B.anni_confronto("2026-12-24", "2026-12-23"), fisso)
        self.assertEqual(B.anni_confronto("2027-01-05", "2027-01-04"), fisso)
        self.assertEqual(B.anni_confronto("2027-06-30", "2027-06-29"), fisso)

    def test_dopo_il_cambio(self):
        self.assertEqual(B.anni_confronto("2027-07-01", "2027-06-30"), {"a": 2026, "b": 2027, "taglio": None})


@unittest.skipIf(openpyxl is None, "serve openpyxl: usare /usr/bin/python3")
class TestFamiglie(unittest.TestCase):
    def crea(self, anni=(24, 25, 26), righe=()):
        intest = ["CLIENTE", "COD.", "ID", "PWD"] + [f"{f} {a}" for f in B.FAMIGLIE for a in anni]
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Clienti"
        ws.append(intest)
        for r in righe:
            ws.append(r + [0] * (len(intest) - len(r)))
        self.tmp = tempfile.mkdtemp()
        p = os.path.join(self.tmp, "madre.xlsx")
        wb.save(p)
        return p

    def test_valori(self):
        # LEGA: 24 'NO', 25 data testo, 26 datetime; ACCIAIO: 24 vuoto, 25 '#N/A', 26 0
        p = self.crea(righe=[["GOMME PROVA", "000111", SEGRETI[0], SEGRETI[1],
                              "NO", "2025-03-04", datetime.datetime(2026, 5, 6), None, "#N/A", 0]])
        fam, anni = B.leggi_famiglie(p, [2024, 2025, 2026])
        self.assertEqual(anni, [2024, 2025, 2026])
        self.assertEqual(fam["000111"][0], ["", "2025-03-04", "2026-05-06"])
        self.assertEqual(fam["000111"][1], ["", "", ""])
        self.assertEqual(len(fam["000111"]), 10)

    def test_codice_numerico(self):
        p = self.crea(righe=[["GOMME PROVA", 9052, "", "", "2024-01-02"]])
        fam, _ = B.leggi_famiglie(p, [2024, 2025, 2026])
        self.assertEqual(fam["009052"][0], ["2024-01-02", "", ""])

    def test_niente_credenziali(self):
        p = self.crea(righe=[["GOMME PROVA", "000111", SEGRETI[0], SEGRETI[1]]])
        fam, _ = B.leggi_famiglie(p, [2024, 2025, 2026])
        testo = json.dumps(fam)
        for s in SEGRETI:
            self.assertNotIn(s, testo)

    def test_anni_famiglie_ripiego(self):
        p = self.crea(righe=[["GOMME PROVA", "000111", "", "", "2024-01-02"]])
        fam, anni = B.leggi_famiglie(p, [2025, 2026, 2027])
        self.assertEqual(anni, [2024, 2025, 2026])
        self.assertEqual(fam["000111"][0], ["2024-01-02", "", ""])

    def test_file_assente(self):
        fam, anni = B.leggi_famiglie("/percorso/che/non/esiste.xlsx", [2024, 2025, 2026])
        self.assertEqual((fam, anni), ({}, [2024, 2025, 2026]))


if __name__ == "__main__":
    unittest.main()
