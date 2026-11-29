"""The whole Column B table (Implementing Regulation (EU) 2025/2620, Annex, point 5.3) and the CN8 arithmetic built on it."""
import csv, json, os, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import cbam_egypt as C

ROWS = C.load()
TABLE = C.load_benchmarks()


class BenchmarkTable(unittest.TestCase):
    def test_570_rows(self):
        self.assertEqual(len(TABLE), 570)
        self.assertTrue(all(len(k) == 8 and k.isdigit() for k in TABLE))

    def test_every_constant_in_the_module_agrees_with_the_table(self):
        # BENCHMARK_B holds one figure per line; the table must give that same figure for every CN8 row under the line.
        for code, want in C.BENCHMARK_B.items():
            line = ROWS[code]
            route = (line.get("production_route") or {}).get("code")
            kids = [line["code_digits"][:8]] if len(line["code_digits"]) >= 8 else [k for k in TABLE if k.startswith(line["code_digits"])]
            self.assertTrue(kids, code)
            for k in kids:
                self.assertEqual(C.benchmark_b(k, route, 2026, TABLE)[0], want, (code, k))
                self.assertEqual(C.benchmark_b(k, route, 2028, TABLE)[0], C.BENCHMARK_B_2028.get(code, want), (code, k))

    def test_every_line_has_a_benchmark_in_both_periods(self):
        for line in ROWS.values():
            route = (line.get("production_route") or {}).get("code")
            kids = [line["code_digits"][:8]] if len(line["code_digits"]) >= 8 else [k for k in TABLE if k.startswith(line["code_digits"])]
            self.assertTrue(kids, line["cn_code"])
            for k in kids:
                for year in (2026, 2028):
                    self.assertIsNotNone(C.benchmark_b(k, route, year, TABLE)[0], (line["cn_code"], k, year))

    def test_route_and_alloy_grade_rule(self):
        # 7228 30 69: the fallback default names routes (C)/(F); the row gives (F) 1.613 and (G) 0.788 among others.
        self.assertEqual(C.benchmark_b("7228 30 69", "(C)/(F)", 2026, TABLE), (1.613, "route F"))
        self.assertEqual(C.benchmark_b("7228 30 41", "(C)/(F)", 2026, TABLE)[0], 1.435)
        self.assertEqual(C.benchmark_b("2523 10 00", "(A)", 2026, TABLE), (0.666, "route A"))
        self.assertEqual(C.benchmark_b("2523 10 00", "(B)", 2026, TABLE), (0.859, "route B"))
        # where several grades carry the route, the highest applies (Annex, point 5.1)
        self.assertEqual(C.select_benchmark([(1.2, {"C"}, set()), (1.5, {"C"}, set()), (0.3, {"E"}, set())], {"C"}, 2026), (1.5, "route C (highest of several grades)"))
        # a lone figure without a route letter does not depend on the route
        self.assertEqual(C.select_benchmark([(0.9, set(), set())], {"C"}, 2026)[0], 0.9)
        # a route-specific row and a default line without a route: no figure, rather than a guess
        self.assertIsNone(C.select_benchmark([(1.2, {"C"}, set()), (0.3, {"E"}, set())], set(), 2026)[0])

    def test_period_indicators(self):
        vals = [(1.361, set(), {1}), (1.277, set(), {2})]
        self.assertEqual(C.select_benchmark(vals, set(), 2027)[0], 1.361)
        self.assertEqual(C.select_benchmark(vals, set(), 2028)[0], 1.277)
        self.assertEqual(C.select_benchmark(vals, set(), 2034)[0], 1.277)      # carried forward

    def test_cn8_examples_by_hand(self):
        self.assertAlmostEqual(C.for_cn8("3102 10 19", 1, 2026), 1.39 * 1.01 - 0.975 * 0.902, places=9)          # 0.52445
        self.assertAlmostEqual(C.for_cn8("7601 10 90", 1, 2026), 1.87 * 1.10 - 0.975 * 1.423, places=9)
        self.assertAlmostEqual(C.for_cn8("7228 30 69", 1, 2026), 5.4 * 1.10 - 0.975 * 1.613, places=9)           # 4.367325
        self.assertAlmostEqual(C.for_cn8("7228 30 69", 1, 2028), 5.4 * 1.30 - 0.90 * 1.446, places=9)            # (F)(2): 1.446 from 2028
        self.assertAlmostEqual(C.for_cn8("7214 20 00", 1, 2026), 3.996 * 1.10 - 0.975 * 1.364, places=9)         # 3.0657
        self.assertAlmostEqual(C.for_cn8("7214 20 00", 1, 2034), 3.996 * 1.30, places=9)

    def test_line_for_picks_the_longest_match(self):
        self.assertEqual(C.line_for("7610 90 90", ROWS)["cn_code"], "7610 90 90")
        self.assertEqual(C.line_for("7610 90 10", ROWS)["cn_code"], "7610 90 10")
        self.assertEqual(C.line_for("7228 30 69", ROWS)["cn_code"], "7228 30")
        self.assertEqual(C.line_for("7208 27 00", ROWS)["cn_code"], "7208")
        self.assertIsNone(C.line_for("2523 10 00", ROWS))       # only TARIC lines sit under it
        self.assertIsNone(C.line_for("0901 21 00", ROWS))       # not a CBAM good

    def test_factor_table_and_correction_factor(self):
        self.assertEqual(C.CBAM_FACTOR, {2026: 0.975, 2027: 0.95, 2028: 0.90, 2029: 0.775, 2030: 0.515, 2031: 0.39, 2032: 0.265, 2033: 0.14, 2034: 0.0})
        self.assertEqual(C.CSCF, {y: 1.0 for y in range(2026, 2031)})

    def test_floor_at_zero(self):
        # calcined clay, fallback default 0.28: 0.28 x 1.10 is below 0.975 x 0.666, so nothing is due in 2026
        line = ROWS["2507 00 80 80"]
        self.assertEqual(C.certificates(1, line["default_values"]["total_tco2e_per_t"], 0.666, 2026, line["sector"]), 0.0)

    def test_basis_flags(self):
        self.assertEqual(C.basis(2026), "in force")
        self.assertEqual({C.basis(y) for y in range(2027, 2031)}, {"in force, update foreseen"})
        self.assertEqual({C.basis(y) for y in range(2031, 2035)}, {"carried forward"})
        with self.assertRaises(ValueError):
            C.basis(2035)


class CostTable(unittest.TestCase):
    def test_table_reproduces_the_summary(self):
        rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "cbam-egypt-cn8-cost-table-2025-trade.csv"), encoding="utf-8")))
        summ = json.load(open(os.path.join(ROOT, "data", "summary-2025-trade.json"), encoding="utf-8"))
        traded = [r for r in rows if r["eu_imports_from_egypt_2025_eur"] != ""]
        self.assertEqual(len(traded), summ["cn8_goods_assigned_to_one_default_line"]["count"])
        self.assertEqual(len({r["cn8_or_taric"] for r in traded}), len(traded))
        for y in range(2026, 2035):
            total = sum(float(r["certificates_per_t_%d" % y]) * float(r["eu_imports_from_egypt_2025_tonnes"]) for r in traded)
            self.assertEqual(int(round(total)), summ["certificates"][str(y)], y)

    def test_each_row_matches_the_module(self):
        rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "cbam-egypt-cn8-cost-table-2025-trade.csv"), encoding="utf-8")))
        for r in rows:
            if r["eu_imports_from_egypt_2025_eur"] == "":
                continue
            for y in (2026, 2028, 2031, 2034):
                self.assertAlmostEqual(float(r["certificates_per_t_%d" % y]), C.for_cn8(r["cn8_or_taric"], 1, y, ROWS, TABLE), places=6, msg=(r["cn8_or_taric"], y))


if __name__ == "__main__":
    unittest.main()
