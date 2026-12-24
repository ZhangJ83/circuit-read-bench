# CircuitRead-Bench

[简体中文](README.zh-CN.md) · [Scoring](SCORING.md) · [Prompt](prompts/recognition.txt) · [Run the example](#run-the-example)

CircuitRead-Bench evaluates how well a system recovers components, pin locations and electrical connections from a complete schematic. Mini 50 covers 50 pages across eight circuit domains. This repository includes the evaluator and an independent voltage-divider example. Official test images and reference answers are held out.

<a id="circuitread-bench-mini-50-排行榜"></a>

## Mini 50 leaderboard

| Rank | Model | Setting | Harness | Valid structure | Micro Overall ↑ (95% CI) | Without geometry ↑ |
|---:|---|---|---|---:|---:|---:|
| 1 | **CircuitRead** | 4.0 MP sparse | Frozen pipeline · H100 | 50/50 | **84.80 [81.56, 88.30]** | 84.84 |
| 2 | Gemini Neon | — | Gemini App + Cloud VM | 50/50 | 82.90 [79.93, 85.58] | **89.05** |
| 3 | Qwen-4.0-Max | Extra high | Qoder CN | 50/50 | 77.90 [74.77, 80.80] | 86.17 |
| 4 | Gemini Helium | — | Gemini App | 50/50 | 77.03 [72.88, 80.66] | 84.89 |
| 5 | DeepSeek-V4.1-Flash-1214 | Max | DeepSeek Harness | 48/50 | 70.35 [66.59, 73.85] | 78.11 |
| 6 | GLM-5.4 | Highest | ZCode Desktop | 35/50 | 49.17 [38.79, 59.30] | 54.21 |
| 7 | Tencent Hunyuan Hy4 Flash | High | WorkBuddy | 46/50 | 38.71 [34.03, 43.71] | 42.92 |

CircuitRead leads by 1.90 points on this set. The paired 95% bootstrap interval for the difference from Gemini Neon is [−2.02, +6.02], which includes zero. Gemini Neon leads when coordinate metrics are excluded.

### Metric breakdown

Each column reports micro-F1 in percent. Bold marks the highest score per column.

| Model | Refs | Values | Pins | Networks | Pairs | Names | CoordEp | CoordPairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CircuitRead | 98.81 | 94.62 | 97.07 | 68.40 | 71.35 | **83.23** | **94.94** | **74.10** |
| Gemini Neon | **100.00** | **99.29** | 99.53 | **83.66** | **84.05** | 59.74 | 38.89 | 16.20 |
| Qwen-4.0-Max | 99.88 | 96.56 | 99.64 | 78.04 | 78.91 | 56.73 | 6.35 | 0.72 |
| Gemini Helium | **100.00** | 97.87 | **99.80** | 72.40 | 76.23 | 57.43 | 9.41 | 3.14 |
| DeepSeek-V4.1-Flash-1214 | 97.64 | 89.40 | 95.26 | 64.63 | 65.16 | 52.38 | 0.97 | 0.03 |
| GLM-5.4 | 70.26 | 64.87 | 68.57 | 41.24 | 41.66 | 37.29 | 6.84 | 0.72 |
| Tencent Hunyuan Hy4 Flash | 78.77 | 47.59 | 74.22 | 15.27 | 20.87 | 22.18 | 1.53 | 0.06 |

### Runtime and usage

| Model | Time (h:m:s) | Measurement and cost | Tokens |
|---|---:|---|---:|
| **CircuitRead** | **00:02:30** | H100, first to last file write | 58,769 (output only) |
| Gemini Neon | 00:41:45.795 | Run log | — |
| Qwen-4.0-Max | 01:23:00 | UI, 109 calls (est. ¥35.31) | 29,204,961 (daily UI total) |
| Gemini Helium | < 00:20:00 | Operator report | — |
| DeepSeek-V4.1-Flash-1214 | 00:51:30 | UI (billed ¥5.27) | 90,873,276 |
| GLM-5.4 | 02:29:00 | UI (est. ¥75.93) | 26,563,516 (daily UI total) |
| Tencent Hunyuan Hy4 Flash | 00:26:18 | UI (15.19 platform credits) | — |

CircuitRead’s 150 seconds exclude loading and generation of the first page. No separate GPU charge was recorded. Hardware, timing boundaries and token accounting vary across systems. These measurements do not establish end-to-end speedups or cost savings. [Usage notes and cost assumptions (Chinese)](docs/usage.md)

### Evaluation protocol

- General-purpose models received one attempt per page in the same order, without external OCR, EDA tools, web search, other models or post-hoc corrections. Each harness controlled image display and context management.
- CircuitRead used a frozen 4.0 MP pipeline with a PaddleOCR-VL and DFHP reader, a U-Net and connectivity processing. The run report records no Mini 50 model selection. Earlier training records contain owner or project alias overlaps, so historical source overlap cannot be ruled out.
- All 350 submissions parsed as JSON. Invalid structures receive zero hits. The [scoring guide](SCORING.md) defines the eight metrics and page-level confidence intervals.

## Run the example

Use Python 3.10 or newer from the repository root.

```bash
python -m pip install -r requirements.txt
python eval/score.py --references examples/references --predictions examples/predictions
python -m unittest discover -s tests
```

The example [prediction](examples/predictions/divider.json) matches its [reference](examples/references/divider.json) and scores 100. Supply your own labeled directories to evaluate other schematics.

![Two-resistor voltage divider used in the scoring example](examples/divider.svg)
