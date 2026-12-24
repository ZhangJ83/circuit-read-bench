# Scoring Mini 50

The [evaluator](eval/score.py) compares one prediction file per page with its same-named reference. Use the same page order for paired comparisons. The command-line evaluator sorts reference filenames. The official run used manifest order.

## Files

- [Prediction](examples/predictions/divider.json) uses the two keys `components` and `networks`. Each component supplies a unique `ref`, a nonempty `kind`, a string `value` and one or more pins. Each pin is `[number, net, x, y]`. Pin numbers are unique within a component. The unique network list must contain exactly the IDs used by pins.
- [Reference](examples/references/divider.json) uses `c` rows of the form `[ref, kind, value, reserved, reserved, pins]` and `t` rows whose first element is visible text. For custom data, the reserved fields can be null. Supply the visible label text in `t` so the Names metric can identify named pins.
- Coordinates are integers from 0 to 4096, measured independently along each axis from the top-left corner. Give each unnamed net or isolated pin a distinct ID. Power symbols supply labels, not components.

## Metrics

| Metric | Matching rule | Weight |
|---|---|---:|
| Refs | Reference designator | 15% |
| Values | Designator and value, with unit normalization for numbered R, C and L parts | 15% |
| Pins | Designator and pin number | 15% |
| Networks | Exact set of pins in each net, regardless of net ID | 17.5% |
| Pairs | Unordered pairs of pins on the same net | 17.5% |
| Names | Designator, pin and literal net label, restricted to visible names | 10% |
| CoordEp | Greedy one-to-one matches by increasing Euclidean distance, at most 8 grid units | 5% |
| CoordPairs | Same-net pairs after coordinate matching | 5% |

For Names, leading slashes are stripped only for the visibility lookup. The literal label is kept for matching. Kind is required by the schema but does not carry its own weight.

For each metric, add hits, predictions and references over pages before computing micro-F1 as `2 × hits / (predictions + references)`. Both sets empty gives 1. A missing or structurally invalid page contributes its reference counts and zero predictions or hits. An entirely invalid run scores zero. Overall is the weighted mean on a 0–100 scale. Without geometry uses the first six metrics with their weights divided by 0.90. Macro averages page scores.

For at least five pages the evaluator reports percentile intervals from 5,000 bootstrap samples of pages with replacement, using NumPy seed 42 and the 2.5th and 97.5th percentiles. For paired differences, use identical resampled page indices for both systems.
