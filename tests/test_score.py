import json
import unittest
from pathlib import Path

from eval.score import evaluate, score

ROOT = Path(__file__).resolve().parents[1]
GOLD = json.loads((ROOT / "examples/references/divider.json").read_bytes())
PRED = (ROOT / "examples/predictions/divider.json").read_text(encoding="utf8")


class TestScoring(unittest.TestCase):
    def test_example(self):
        result = evaluate({"a": GOLD}, {"a": PRED})
        self.assertAlmostEqual(result["micro"], 100)
        self.assertAlmostEqual(result["without_geometry"], 100)
        self.assertEqual(result["valid_structure"], 1)

    def test_missing(self):
        data = evaluate({"a": GOLD, "b": GOLD}, {"a": PRED})
        self.assertEqual(data["missing"], 1)
        self.assertAlmostEqual(data["micro"], 200 / 3)
        self.assertEqual(evaluate({"a": GOLD}, {})["micro"], 0)

    def test_invalid(self):
        self.assertEqual(score("not JSON", GOLD)[1:], (False, False))
        self.assertEqual(score("{}", GOLD)[1:], (True, False))
        self.assertFalse(score(PRED.replace("896", "4097"), GOLD)[2])
        self.assertFalse(score(PRED.replace('"R1"', '"R2"'), GOLD)[2])

    def test_geometry(self):
        for shift in (8, 9):
            metrics = evaluate({"a": GOLD}, {"a": PRED.replace("896", str(896 + shift))})
            self.assertAlmostEqual(metrics["without_geometry"], 100)
            self.assertEqual(metrics["metrics"]["coord_endpoints"], 100 if shift == 8 else 75)

    def test_connectivity(self):
        pred = json.loads(PRED)
        pred["components"][1]["pins"][0][1] = "VIN"
        metrics = evaluate({"a": GOLD}, {"a": json.dumps(pred)})["metrics"]
        self.assertEqual(metrics["pairs"], 0)
        self.assertEqual(metrics["coord_pairs"], 0)
        self.assertEqual(metrics["pins"], 100)
