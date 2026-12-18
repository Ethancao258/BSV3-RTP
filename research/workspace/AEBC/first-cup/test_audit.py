import unittest
from audit import HEADER, STOP, audit, optics


class TestScreen(unittest.TestCase):
    def setUp(self):
        self.r = [dict(zip(HEADER, [str(i),"50","70","1","1"]+["0"]*7+["30"], strict=True))
                  for i in range(1,101)]

    def test_nominal(self):
        self.assertTrue(audit(self.r).startswith("REVIEW 100/100"))

    def test_offsetting_doses(self):
        self.r[0]["ref_a_g"] = "53"
        self.assertIn("99/100", audit(self.r))
        self.assertIn("'B': 1", audit(self.r))

    def test_missing_attempt(self):
        self.assertIn("INCOMPLETE", audit(self.r[:-1]))

    def test_duplicate(self):
        self.r[1]["attempt"] = "1"
        self.assertRaises(ValueError, audit, self.r)

    def test_stop_each_hazard(self):
        for field in STOP:
            self.r[99][field] = "1"
            self.assertIn("STOP attempt 100", audit(self.r))
            self.r[99][field] = "0"

    def test_threshold(self):
        for r in self.r[:5]:
            r["manual"] = "1"
        self.assertIn("REVIEW 95", audit(self.r))
        self.r[5]["ref_ab_g"] = ""
        self.assertIn("HOLD 94", audit(self.r))

    def test_invalid(self):
        self.r[0]["ref_a_g"] = "NaN"
        self.assertRaises(ValueError, audit, self.r)

    def test_unknown(self):
        self.r[0]["wrong"] = ""
        self.assertRaises(ValueError, audit, self.r)

    def test_optics(self):
        self.assertAlmostEqual(optics(1920, 70, 500), 1.372, places=3)
        self.assertRaises(ValueError, optics, 1920, 0, 100)


if __name__ == "__main__":
    unittest.main()
