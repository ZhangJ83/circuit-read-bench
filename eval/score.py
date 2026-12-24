"""Eight-metric scoring for complete circuit schematics."""

from __future__ import annotations
from typing import Any
import re, json, argparse
from pathlib import Path
from math import dist
from itertools import combinations
from collections import defaultdict
from decimal import Decimal
import numpy as np

FIELDS = "refs values pins networks pairs names coord_endpoints coord_pairs".split()
WEIGHTS = np.array([0.15, 0.15, 0.15, 0.175, 0.175, 0.10, 0.05, 0.05])


def norm(r, v):
    if not re.fullmatch("[RCL][0-9]+", r):
        return v
    s = v.replace("μ", "u").replace("µ", "u").replace(" ", "")
    s = re.sub({"R": "Ω$|ohm$", "C": "F$", "L": "H$"}[r[0]], "", s)
    m = re.fullmatch(r"(\d+)([RkKmunpM])(\d+)", s)
    if m:
        s = m[1] + "." + m[3] + m[2]
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([RkKmunpM]?)", s)
    if not m:
        return v
    return Decimal(m[1]).scaleb(
        {"": 0, "R": 0, "k": 3, "K": 3, "M": 6, "m": -3, "u": -6, "n": -9, "p": -12}[
            m[2]
        ]
    )


def facts(rows, explicit):
    """Validate the netlist schema independently of any reference or training data."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("empty or invalid netlist")
    components, attrs, pins, labels = {}, {}, set(), set()
    nets = defaultdict(set)
    for row in rows:
        if not isinstance(row, list) or len(row) != 4:
            raise ValueError("component schema")
        ref, kind, value, terminals = row
        if (
            not all(isinstance(v, str) for v in (ref, kind, value))
            or not ref
            or ref in components
            or not isinstance(terminals, list)
            or not terminals
        ):
            raise ValueError("component identity")
        components[ref] = kind
        attrs[ref] = value
        for terminal in terminals:
            if not isinstance(terminal, list) or len(terminal) != 2:
                raise ValueError("terminal schema")
            pin, net = terminal
            if (
                not all(isinstance(v, str) and v for v in (pin, net))
                or (ref, pin) in pins
            ):
                raise ValueError("unknown or duplicate terminal")
            pins.add((ref, pin))
            nets[net].add((ref, pin))
            if net in explicit:
                labels.add((ref, pin, net))
    groups = {tuple(sorted(group)) for group in nets.values()}
    pairs = {edge for group in groups for edge in combinations(group, 2)}
    return components.items(), attrs.items(), pins, groups, pairs, labels


def electrical(graph):
    return [
        [ref, kind, value, [[pin, net] for pin, net, *_ in pins]]
        for ref, kind, value, _, _, pins in graph["c"]
    ]


def signature(rows, visible):
    """Use the same kind suffix, value normalization and literal net names for electrical matching."""
    components, values, pins, groups, pairs, _ = facts(rows, set())
    named = {
        (ref, pin, net)
        for ref, _, _, terms in rows
        for pin, net in terms
        if net.lstrip("/") in visible
    }
    return dict(
        kinds={(r, k.split(":")[-1]) for r, k in components},
        values={(r, norm(r, v)) for r, v in values},
        pins=pins,
        networks=groups,
        pairs=pairs,
        names=named,
    )


def doc_to_electrical_rows(doc: dict[str, Any]) -> list[list[Any]]:
    """Convert universal doc to CircuitRead electrical rows [[ref, kind, value, [[pin, net], ...]], ...]."""
    by_ref: dict[str, list[list[str]]] = defaultdict(list)
    for t in doc.get("terminals", []):
        # Fusion-suppressed terminals are physical observations only (no reliable
        # ref/pin-to-net binding); they must not assert electrical pins or nets.
        if t.get("evidence") == "geometric_only":
            continue
        by_ref[t["ref"]].append([str(t["pin"]), str(t["net"])])
    rows = []
    for c in doc.get("components", []):
        ref = c["ref"]
        terms = sorted(by_ref.get(ref, []), key=lambda x: x[0])
        if not terms:
            continue
        rows.append([ref, c.get("category", "unknown"), c.get("value", ""), terms])
    return rows


def _pairs_from_groups(
    groups: dict[str, set[tuple[str, str]]]
) -> set[tuple[tuple[str, str], tuple[str, str]]]:
    pairs = set()
    for members in groups.values():
        ordered = sorted(members)
        for i in range(len(ordered)):
            for j in range(i + 1, len(ordered)):
                pairs.add((ordered[i], ordered[j]))
    return pairs


def score_page_against_gold(
    doc: dict[str, Any],
    gold_graph: dict[str, Any],
    grid: int,
    physical_gold: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Score a universal Markdown-parsed document against a CircuitRead gold graph.

    Electrical metrics use gold_graph (full netlist incl. hidden power pins, if represented in the reference). Physical/coordinate metrics use physical_gold
    when provided (visible-pin variant for external pages).
    """

    phys_graph = physical_gold if physical_gold is not None else gold_graph

    # 1. Standard electrical metrics (using exact CircuitRead-Bench signature logic)
    visible_text = {row[0] for row in gold_graph["t"]}
    expected_sig = signature(electrical(gold_graph), visible_text)
    pred_rows = doc_to_electrical_rows(doc)
    try:
        pred_sig = signature(pred_rows, visible_text)
        valid_elec = True
    except Exception:
        pred_sig = {k: set() for k in expected_sig}
        valid_elec = False

    elec_counts = {}
    for key in ("values", "pins", "networks", "pairs", "names"):
        e_set, p_set = expected_sig[key], pred_sig[key]
        elec_counts[key] = {
            "hit": len(e_set & p_set),
            "pred": len(p_set),
            "ref": len(e_set),
        }

    # Reference designator counts
    gold_refs = {c[0] for c in gold_graph["c"]}
    pred_refs = {c["ref"] for c in doc["components"]}
    elec_counts["refs"] = {
        "hit": len(gold_refs & pred_refs),
        "pred": len(pred_refs),
        "ref": len(gold_refs),
    }

    # 2. Physical visible-topology metrics (unpolarized R/C by physical top/bottom or left/right)
    # Coordinate-matched physical pairs (allows anonymous components + unprinted pin order by pure geometry within 8 grid units!)
    w, h = doc["metadata"]["size"]
    pred_xy = []
    for t in doc["terminals"]:
        gx, gy = t["xy"][0] * grid / max(1, w), t["xy"][1] * grid / max(1, h)
        pred_xy.append((t["ref"], t["pin"], t["net"], gx, gy))

    # One-to-one greedy coordinate match within 8 grid units (for diagnostic physical-graph recall even on anonymous parts)
    gold_xy = []
    for ref, kind, val, _, _, pins in phys_graph["c"]:
        for pnum, net, gx, gy in pins:
            gold_xy.append((ref, pnum, net, float(gx), float(gy)))

    cand_matches = []
    for pi, (_, _, _, px, py) in enumerate(pred_xy):
        for gi, (_, _, _, gx, gy) in enumerate(gold_xy):
            d = dist((px, py), (gx, gy))
            if d <= 8.0:
                cand_matches.append((d, pi, gi))
    cand_matches.sort()
    used_p, used_g = set(), set()
    p_to_g: dict[int, int] = {}
    for _, pi, gi in cand_matches:
        if pi not in used_p and gi not in used_g:
            used_p.add(pi)
            used_g.add(gi)
            p_to_g[pi] = gi

    gold_net_by_idx = defaultdict(set)
    for gi, (_, _, net, _, _) in enumerate(gold_xy):
        gold_net_by_idx[net].add(("G", str(gi)))
    pred_net_by_gidx = defaultdict(set)
    for pi, (_, _, net, _, _) in enumerate(pred_xy):
        if pi in p_to_g:
            pred_net_by_gidx[net].add(("G", str(p_to_g[pi])))
        else:
            pred_net_by_gidx[net].add(("U", str(pi)))
    g_pairs = _pairs_from_groups(gold_net_by_idx)
    p_pairs = _pairs_from_groups(pred_net_by_gidx)

    return {
        "valid_electrical": valid_elec,
        "strict_cem": int(valid_elec and expected_sig == pred_sig),
        "elec_counts": elec_counts,
        "coord_endpoints": {
            "hit": len(p_to_g),
            "pred": len(pred_xy),
            "ref": len(gold_xy),
        },
        "coord_pairs": {
            "hit": len(g_pairs & p_pairs),
            "pred": len(p_pairs),
            "ref": len(g_pairs),
        },
        "review_flags": len(doc.get("review_flags", [])),
    }


def _zero_score(
    gold_graph: dict[str, Any], grid: int, physical_gold: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Aggregate-only zero-hit score (ref counts preserved) for a failed blind page.

    Keep the reference counts for an invalid prediction.
    """

    phys_graph = physical_gold if physical_gold is not None else gold_graph
    visible_text = {row[0] for row in gold_graph["t"]}
    expected_sig = signature(electrical(gold_graph), visible_text)
    elec_counts = {
        k: {"hit": 0, "pred": 0, "ref": len(expected_sig[k])}
        for k in ("values", "pins", "networks", "pairs", "names")
    }
    elec_counts["refs"] = {
        "hit": 0,
        "pred": 0,
        "ref": len({c[0] for c in gold_graph["c"]}),
    }
    gold_xy = [
        (ref, pnum, net, float(gx), float(gy))
        for ref, kind, val, _, _, pins in phys_graph["c"]
        for pnum, net, gx, gy in pins
    ]
    gold_net_by_idx = defaultdict(set)
    for gi, (_, _, net, _, _) in enumerate(gold_xy):
        gold_net_by_idx[net].add(("G", str(gi)))
    g_pairs = _pairs_from_groups(gold_net_by_idx)
    return {
        "valid_electrical": False,
        "strict_cem": 0,
        "physical_page_exact": 0,
        "physical_wiring_only": 0,
        "elec_counts": elec_counts,
        "coord_endpoints": {"hit": 0, "pred": 0, "ref": len(gold_xy)},
        "coord_pairs": {"hit": 0, "pred": 0, "ref": len(g_pairs)},
        "within_eight": 0,
        "review_flags": 0,
    }


def check(condition):
    if not condition:
        raise ValueError("Invalid graph")


def unique(items):
    check(len(items) == len(dict(items)))
    return dict(items)


def parse(text):
    s = text.strip()
    match = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", s, re.S | re.I)
    return json.loads(
        match[1] if match else s,
        object_pairs_hook=unique,
        parse_constant=lambda x: check(False),
    )


def document(obj):
    check(isinstance(obj, dict) and set(obj) == {"components", "networks"})
    nets = obj["networks"]
    check(type(nets) is list and all(type(n) is str and n.strip() for n in nets))
    check(type(obj["components"]) is list)
    components, terminals, refs = [], [], set()
    for c in obj["components"]:
        check(type(c) is dict and set(c) == {"ref", "kind", "value", "pins"})
        r = c["ref"]
        check(
            type(r) is str and r.strip() and r not in refs and type(c["value"]) is str
        )
        refs.add(r)
        check(type(c["kind"]) is str and c["kind"].strip())
        components.append(dict(ref=r, category=c["kind"], value=c["value"]))
        check(type(c["pins"]) is list and c["pins"])
        pins = set()
        for pin in c["pins"]:
            check(type(pin) is list and len(pin) == 4)
            p, n, x, y = pin
            check(type(p) is str and p.strip() and p not in pins and n in nets)
            check(all(type(v) is int and 0 <= v <= 4096 for v in (x, y)))
            pins.add(p)
            terminals.append(dict(ref=r, pin=p, net=n, xy=[x, y]))
    check(len(set(nets)) == len(nets) and set(nets) == {t["net"] for t in terminals})
    return dict(
        metadata={"size": [4096, 4096]},
        components=components,
        terminals=terminals,
        nets=[
            dict(name=n, scope="anonymous" if n.startswith("#") else "local")
            for n in nets
        ],
    )


def score(text, gold):
    syntax = False
    try:
        obj = parse(text)
        syntax = True
        doc = document(obj)
    except (ValueError, TypeError, RecursionError):
        return _zero_score(gold, 4096), syntax, False
    return score_page_against_gold(doc, gold, 4096), syntax, True


def summary(scores, valid):
    counts = np.asarray(
        [
            [
                [
                    s["elec_counts"][k][f] if j < 6 else s[k][f]
                    for f in ("hit", "pred", "ref")
                ]
                for j, k in enumerate(FIELDS)
            ]
            for s in scores
        ],
        float,
    )

    def metrics(c):
        h, p, r = np.moveaxis(c, -1, 0)
        return np.divide(2 * h, p + r, out=np.ones_like(h), where=p + r != 0)

    def micro(idx):
        return (
            metrics(counts[idx].sum(axis=1))
            * np.asarray(valid)[idx].any(axis=1)[:, None]
        )

    n = len(scores)
    m = micro(np.arange(n)[None, :])[0]
    page = (metrics(counts) @ WEIGHTS) * 100 * np.asarray(valid)
    result = dict(
        micro=float(m @ WEIGHTS * 100),
        macro=float(page.mean()),
        metrics=(100 * m).tolist(),
    )
    if n >= 5:
        idx = np.random.default_rng(42).integers(0, n, (5000, n))
        result["ci"] = np.percentile(micro(idx) @ WEIGHTS * 100, [2.5, 97.5]).tolist()
        result["macro_ci"] = np.percentile(page[idx].mean(axis=1), [2.5, 97.5]).tolist()
    return result


def evaluate(references, predictions):
    """Score predictions keyed by page ID. Missing pages remain in the denominator."""
    if not references:
        raise ValueError("no reference pages")
    scores, syntax, valid = [], [], []
    for key, gold in references.items():
        result, parsed, usable = score(predictions.get(key, ""), gold)
        scores.append(result)
        syntax.append(parsed)
        valid.append(usable)
    result = summary(scores, valid)
    values = result["metrics"]
    result["without_geometry"] = float(np.dot(values[:6], WEIGHTS[:6]) / 0.90)
    result["metrics"] = dict(zip(FIELDS, values))
    result.update(
        n=len(scores),
        valid_json=sum(syntax),
        valid_structure=sum(valid),
        missing=len(references.keys() - predictions.keys()),
    )
    return result


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate schematic predictions on a labeled set."
    )
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, required=True)
    args = parser.parse_args()
    if not args.references.is_dir() or not args.predictions.is_dir():
        parser.error("both arguments must be directories")
    refs = {
        p.stem: parse(p.read_text(encoding="utf-8-sig"))
        for p in sorted(args.references.glob("*.json"))
    }
    preds = {
        p.stem: p.read_text(encoding="utf-8-sig", errors="surrogateescape")
        for p in args.predictions.glob("*.json")
    }
    if not refs or preds.keys() - refs.keys():
        parser.error("expected a nonempty reference set and no extra prediction IDs")
    print(json.dumps(evaluate(refs, preds), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
