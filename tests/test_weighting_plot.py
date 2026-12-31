"""Check the actual two-weight diagnostic and the counterexample at the public CLI."""
from importlib.util import find_spec
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree


@unittest.skipUnless(find_spec("matplotlib"), "Optional plotting dependency")
class WeightingPlotTests(unittest.TestCase):
    def test_plot_from_raw_sources_keeps_counterexample(self):
        example = Path(__file__).resolve().parents[1] / "docs/examples/delivery/report"
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "report"
            runpy.run_path(str(example / "render.py"))["render"](root)
            for case, label in (("unequal", "-27.22"), ("balanced", "+15.00")):
                output = root / case / "charts"
                metadata = json.loads((output / "summary.json").read_text())
                text = " ".join(ElementTree.parse(output / "weighting.svg").getroot().itertext())
                self.assertIn(label, text)
                self.assertEqual(text.count("+15.00"), 2 if case == "balanced" else 1)
                self.assertIn("n=100", text)
                self.assertIn("n=2", text)
                self.assertIn("90, 10" if case == "unequal" else "50, 50", text)
                self.assertEqual(f'{metadata["equal_group_mean_change"]:+.2f}', label)
                self.assertTrue((output / "weighting.pdf").read_bytes().startswith(b"%PDF"))
                self.assertTrue((output / "change.png").is_file())
