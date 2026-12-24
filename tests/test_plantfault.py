"""plantfault changes exactly one figure, and tells a check that looks from a check that does not."""
import csv, os, subprocess, sys, tempfile, unittest
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "plantfault")
sys.path.insert(0, HERE)
import plantfault as P


class PlantFault(unittest.TestCase):
    def test_decimal_slip(self):
        self.assertEqual([P.shift(x, 1) for x in ("1.87", "12", "0.5", "-3.2")], ["18.7", "120", "5", "-32"])
        self.assertEqual([P.shift(x, -1) for x in ("1.87", "12", "0.05", "-3.2")], ["0.187", "1.2", "0.005", "-0.32"])

    def test_every_cell_points_at_its_own_text(self):
        t = 'a,"b ""q"", c",d\r\n1,"2.5",x\r\n,"he, ""y""",-7\r\n'
        self.assertEqual([(c.field, t[c.start:c.end]) for c in P.csv_cells(t, "f.csv")], [("a", "1"), ('b ""q"", c', "2.5"), ("d", "-7")])
        j = '{"a":[{"b":1.5,"c":"9"},{"b":-2}],"d":{"e":[3,4]},"f":null,"g":7}'
        self.assertEqual([(c.field, j[c.start:c.end]) for c in P.json_cells(j, "f.json")],
                         [("a[].b", "1.5"), ("a[].b", "-2"), ("d.e[]", "3"), ("d.e[]", "4"), ("g", "7")])

    def score(self, check):
        with tempfile.TemporaryDirectory() as d:
            text = "name,x,y\n" + "".join("r%d,%d.5,%d\n" % (i, i + 10, i * 7 + 13) for i in range(20))
            for n in ("t.csv", "gold.csv"):
                open(os.path.join(d, n), "w").write(text)
            open(os.path.join(d, "check.py"), "w").write(check)
            out = os.path.join(d, "out.csv")
            r = subprocess.run([sys.executable, os.path.join(HERE, "plantfault.py"), "--root", d, "--data", "t.csv",
                                "--check", '"%s" check.py' % sys.executable, "-n", "25", "--out", out], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(open(os.path.join(d, "t.csv")).read(), text)
            return sum(int(x["caught"]) for x in csv.DictReader(open(out)))

    def test_a_check_that_compares_catches_all_and_one_that_does_not_catches_none(self):
        self.assertEqual(self.score("import sys; sys.exit(open('t.csv').read() != open('gold.csv').read())"), 25)
        self.assertEqual(self.score("open('t.csv').read()"), 0)


if __name__ == "__main__":
    unittest.main()
