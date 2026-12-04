"""Pruebas sin red de los parsers y de la lógica de cálculo. Ejecutar:  python3 -m unittest discover -s tests -v"""
import csv, sys, tempfile, unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import fetch_indices as F
import derived_spv as spv_mod
import derived_wemoi as WE

class Parsers(unittest.TestCase):
    def test_psl_fila_parcial_y_faltantes(self):
        t = "  1950  2026\n 2025  1.0  -2.0  3.0  4.0  5.0  6.0  7.0  8.0  9.0  10.0  11.0  12.0\n 2026  0.5  -99.9  1.5\nfooter text\n"
        s = F.parse_psl(t)
        self.assertEqual(s[-1], ("2026-03", 1.5))                       # fila incompleta: último valor válido
        self.assertNotIn("2026-02", [p for p, _ in s])                  # -99.9 = faltante
        self.assertEqual(len(s), 12 + 2)

    def test_tele_valores_pegados(self):
        t = "yyyy mm NAO EA WP EP PNA EAWR SCA TNH POL PT Var\n2026 10   1.81  1.21  1.66 -0.44  0.47 -1.74  0.02-99.90 -0.42-99.90   75.1\n"
        self.assertEqual(F.parse_tele(0)(t), [("2026-10", 1.81)])
        self.assertEqual(F.parse_tele(5)(t), [("2026-10", -1.74)])      # EA/WR
        self.assertEqual(F.parse_tele(8)(t), [("2026-10", -0.42)])      # POL, pegado a un -99.90
        self.assertEqual(F.parse_tele(7)(t), [])                        # TNH = -99.9 → sin dato

    def test_oni_mes_central(self):
        t = " SEAS  YR   TOTAL   ANOM\n  DJF 2026  27.0   1.0\n  ASO 2026  29.28   2.51\n"
        self.assertEqual(F.parse_seasonal(3)(t), [("2026-01", 1.0), ("2026-09", 2.51)])

    def test_soi_usa_bloque_estandarizado(self):
        t = ("ANOMALY\nYEAR   JAN   FEB\n2026   9.0   9.0\n"
             "STANDARDIZED    DATA\nYEAR   JAN   FEB\n2026   1.1   -2.0\n")
        self.assertEqual(F.parse_soi(t), [("2026-01", 1.1), ("2026-02", -2.0)])

    def test_cpc_primer_bloque(self):
        t = "YEAR JAN FEB\n2026 1.0 2.0\nYEAR JAN FEB\n2026 8.0 9.0\n"
        self.assertEqual(F.parse_year_month_table(t), [("2026-01", 1.0), ("2026-02", 2.0)])

    def test_pdo_ncei_ignora_cabecera_y_99(self):
        t = " ERSST PDO Index:\nYear  Jan   Feb   Mar\n2026 -1.24 -1.00 99.99\n"
        self.assertEqual(F.parse_pdo_ncei(t), [("2026-01", -1.24), ("2026-02", -1.0)])

    def test_romi_diario_y_ventana(self):
        t = "".join(f"2026 11 {d:02d} 0  0.1 0.2 0.{d}\n" for d in range(1, 10))
        s = F.parse_daily_romi(t, keep=3)
        self.assertEqual(len(s), 3); self.assertEqual(s[-1][0], "2026-11-09")

class Guardarrail(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); (self.tmp / "history").mkdir()
        self._old = F.DATA; F.DATA = self.tmp
        with open(self.tmp / "history" / "X.csv", "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["period", "value"]); w.writerows([(f"2026-{m:02d}", 1.0) for m in range(1, 11)])
    def tearDown(self): F.DATA = self._old
    def test_serie_truncada_se_rechaza(self):
        with self.assertRaises(ValueError): F.check_series("X", [("2026-01", 1.0)])
    def test_serie_que_retrocede_se_rechaza(self):
        with self.assertRaises(ValueError): F.check_series("X", [(f"2025-{m:02d}", 1.0) for m in range(1, 13)])
    def test_serie_valida_y_sin_historial(self):
        F.check_series("X", [(f"2026-{m:02d}", 1.0) for m in range(1, 12)])     # crece: ok
        F.check_series("NUEVO", [("2026-01", 1.0)])                              # sin histórico: ok

class VorticePolar(unittest.TestCase):
    def test_dias_completos_y_reintentos(self):
        tmp = Path(tempfile.mkdtemp()); spv_mod.CACHE = tmp / "c.csv"; calls = []
        def fake_fetch(d, hh):
            calls.append(d + hh)
            return None if (d == "20261203" and hh in ("12", "18")) else b"GRIB"
        spv_mod._fetch, spv_mod._decode = fake_fetch, (lambda b: 20.0)
        spv_mod.time.sleep = lambda s: None
        now = datetime(2026, 12, 3, 13, 0, tzinfo=timezone.utc)
        s = spv_mod.spv_series(now)
        self.assertEqual(s[-1], ("2026-12-02", 20.0))                  # el 03 está incompleto → no se publica
        self.assertNotIn("2026-12-03", [d for d, _ in s])
        calls.clear(); spv_mod.spv_series(now)
        self.assertEqual(sorted(calls), ["2026120312"])                # solo se reintenta lo que falta y ya existe (18z es futuro)

class WeMOi(unittest.TestCase):
    def test_estandarizacion_por_mes(self):
        m = {(y, mo): float(y - 2010) + mo for y in range(2010, 2020) for mo in range(1, 13)}
        z = WE._standardize(m)
        for mo in range(1, 13):                                         # media 0 y desviación 1 por mes en la base
            v = [z[(y, mo)] for y in range(2010, 2020)]
            self.assertAlmostEqual(sum(v) / len(v), 0, places=9)
    def test_base_insuficiente(self):
        with self.assertRaises(ValueError): WE._standardize({(2010, 1): 1.0})

if __name__ == "__main__":
    unittest.main()


class MOi(unittest.TestCase):
    def test_bilineal_y_diferencia(self):
        import derived_moi as M
        grid = {(la, lo): 1000.0 for la in (35.0, 37.5, 30.0, 32.5) for lo in (2.5, 5.0, 30.0, 32.5)}
        self.assertAlmostEqual(M._bilin(grid, 36.4, 3.1), 1000.0)
        have = {f"{y}-01-{d:02d}": (1010.0 + d % 3, 1005.0 - d % 3) for y in (1991, 1992) for d in range(1, 29)}
        out = M.moi_daily(have)
        self.assertEqual(len(out), 56)
        self.assertAlmostEqual(sum(out.values()), 0.0, places=6)
