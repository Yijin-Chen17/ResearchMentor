"""The same disappointment can mean a bad measurement, wide uncertainty or a useful negative."""
from test_cards import CardFixture


class PrecisionTests(CardFixture):
    def check(self, lower, upper, *args, target="at-least", cut="2", code=0, window="A"):
        return self.cli("precision", "--integrity", "checked", "--lower", lower, "--upper", upper,
                        "--target", target, "--threshold", cut, *args, code=code, window=window)

    def test_integrity_and_inclusive_threshold(self):
        for state, expected in (("invalid", "repair"), ("unknown", "verify")):
            result = self.cli("precision", "--integrity", state, "--upper", "0.1", "--lower", "-0.1")
            self.assertIsNone(result["relation"])
            self.assertEqual(result["route"], expected)
        for lower, upper, expected in [("-1", "4", "unresolved"), ("-0.6", "0.6", "excluded"),
                                        ("2", "2", "inside"), ("0", "2", "unresolved")]:
            self.assertEqual(self.check(lower, upper)["relation"], expected)
            self.assertEqual(self.check(str(-float(upper)), str(-float(lower)), target="at-most",
                                        cut="-2")["relation"], expected)

    def test_budget_sensitivity_changes_no_research_conclusion(self):
        before = self.cli("resume")["stack"]
        outputs = []
        for window, extra in (("A", "25"), ("B", "800")):
            outputs.append(self.check("-3", "3", "--iid-scaling", "--n", "100", "--extra", extra,
                                      "--half-width", "1", window=window))
        self.assertTrue(all(r["relation"] == "unresolved" for r in outputs))
        self.assertEqual([r["sensitivity"]["within_cap"] for r in outputs], [False, True])
        self.assertEqual(outputs[0]["sensitivity"]["additional_needed"], 800)
        self.assertAlmostEqual(outputs[0]["sensitivity"]["projected_half_width"], 2.683281573)
        self.assertEqual(outputs[1]["sensitivity"]["projected_half_width"], 1)
        self.assertEqual(outputs[0]["sensitivity"]["fresh_study"],
                         dict(total_needed=900, within_cap=False, projected_half_width=6))
        self.assertFalse(outputs[1]["sensitivity"]["fresh_study"]["within_cap"])
        empty = self.check("-3", "3", "--iid-scaling", "--n", "100", "--extra", "0", "--half-width", "1")
        self.assertIsNone(empty["sensitivity"]["fresh_study"]["projected_half_width"])
        self.assertEqual(before, self.cli("resume")["stack"])
        self.assertNotIn("sensitivity", self.check("-3", "3"))

    def test_bad_scenarios(self):
        self.check("1", "0", code=1)
        self.check("NaN", "1", code=1)
        self.check("-3", "3", "--n", "100", "--extra", "25", "--half-width", "1", code=1)
        self.check("-3", "3", "--iid-scaling", "--n", "0", "--extra", "25", "--half-width", "1", code=1)
        self.check("-3", "3", "--iid-scaling", "--n", "10", "--extra", "-1", "--half-width", "0", code=1)
        self.check("-3", "3", "--iid-scaling", code=1)
        self.cli("off")
        self.check("0", "3", code=1)
