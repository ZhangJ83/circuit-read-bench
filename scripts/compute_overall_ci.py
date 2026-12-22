"""Compute CircuitRead-Bench v0.1 Overall scores from evaluation directories."""

import argparse
import json
from pathlib import Path

import numpy as np


ELECTRICAL = ("names", "refs", "values", "pins", "networks", "pairs")
FIELDS = ELECTRICAL + ("coord_endpoints", "coord_pairs")
WEIGHTS = np.array([.10, .15, .15, .15, .175, .175, .05, .05])


def counts(metric):
    triple = tuple(metric[key] for key in ("hit", "pred", "ref"))
    if any(type(x) is not int or x < 0 for x in triple) or triple[0] > min(triple[1:]):
        raise ValueError("Invalid hit/pred/ref counts")
    return triple


def overall(array):
    """Input shape (..., 8 metrics, 3 counts). Empty versus empty scores 1."""
    hit, pred, ref = np.moveaxis(array, -1, 0)
    denom = pred + ref
    scores = np.divide(2 * hit, denom, out=np.ones_like(hit), where=denom != 0)
    return 100 * (scores @ WEIGHTS)


def evaluate(pages):
    if not isinstance(pages, list) or not pages:
        raise ValueError("Expected a nonempty list in pages.json")
    rows = []
    for page in pages:
        score = page["score"]
        rows.append([counts(score["elec_counts"][k] if k in ELECTRICAL else score[k])
                     for k in FIELDS])
    data = np.asarray(rows, dtype=float)
    n = len(data)
    per_page = overall(data)
    result = dict(n=n, micro=float(overall(data.sum(axis=0))),
                  macro=float(per_page.mean()), micro_ci=None, macro_ci=None)
    if n >= 5:
        rng = np.random.default_rng(42)
        micro, macro = [], []
        # Batching preserves the RNG stream while bounding temporary storage.
        batch = max(1, min(5000, 100000 // n))
        for start in range(0, 5000, batch):
            idx = rng.integers(0, n, size=(min(batch, 5000 - start), n))
            micro.extend(overall(data[idx].sum(axis=1)))
            macro.extend(per_page[idx].mean(axis=1))
        for key, samples in (("micro_ci", micro), ("macro_ci", macro)):
            result[key] = np.percentile(samples, [2.5, 97.5]).tolist()
    return result


def sealed(summary):
    metrics = summary["metrics"]
    scores = []
    for key in FIELDS:
        if key == "coord_endpoints" and key not in metrics:
            key = "coord_ep"
        value = metrics[key]
        if isinstance(value, dict):
            if "f1" in value:
                value = value["f1"]
            else:
                hit, pred, ref = counts(value)
                value = 2 * hit / (pred + ref) if pred + ref else 1.0
        if not 0 <= float(value) <= 1:
            raise ValueError("Aggregate F1 must be in [0, 1]")
        scores.append(float(value))
    return dict(micro=float(100 * (WEIGHTS @ scores)), macro=None,
                micro_ci=None, macro_ci=None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path, help="One directory per suite")
    args = parser.parse_args()
    results = {}
    for directory in args.directories:
        summary = directory / "summary_blind_only.json"
        blind = any("test27_blind" in str(p).lower() for p in (directory, directory.resolve()))
        try:
            if blind or summary.is_file():
                result = sealed(json.loads(summary.read_text(encoding="utf-8-sig")))
            else:
                path = (directory / "pages.json").resolve()
                if "test27_blind" in str(path).lower():
                    parser.error("Sealed split requires summary_blind_only.json")
                result = evaluate(json.loads(path.read_text(encoding="utf-8-sig")))
        except (OSError, KeyError, ValueError, TypeError) as exc:
            parser.error(f"{directory}: {exc}")
        results[str(directory)] = result
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
