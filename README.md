# Circuit OCR Dataset Final

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PaddleOCR-VL](https://img.shields.io/badge/Model-PaddleOCR--VL--0.9B-blue)](https://github.com/PaddlePaddle/PaddleOCR)
[![HuggingFace](https://img.shields.io/badge/Demo-HuggingFace-orange)](https://huggingface.co/spaces/yingchu83/CircuitOCR)

面向电路原理图 OCR 的高质量标注数据集，用于视觉语言模型（VLM）微调与评估。配套训练代码、评测脚本、技术报告见 [主项目仓库 (circuit-ocr-paddle)](https://github.com/ZhangJ83/circuit-ocr-paddle)。

---

## CircuitRead-Bench Mini 50 排行榜

Mini 50 覆盖 8 个电路领域，每个模型按相同顺序识别 50 张完整原理图。每页只提交一次预测。以下成绩对应表中列出的模型、推理档位和运行环境，独立于下方 v0.1 的 20 页验证集。

| 排名 | 模型 | 推理档 | Harness | 结构有效 | Micro Overall ↑（95% CI） | 去几何 ↑ |
|---:|---|---|---|---:|---:|---:|
| 1 | Gemini Neon | — | Gemini App + Cloud VM | 50/50 | **82.90 [79.93, 85.58]** | **89.05** |
| 2 | Qwen-4.0-Max | 极高 | Qoder CN | 50/50 | 77.90 [74.77, 80.80] | 86.17 |
| 3 | Gemini Helium | — | Gemini App | 50/50 | 77.03 [72.88, 80.66] | 84.89 |
| 4 | DeepSeek-V4.1-Flash-1214 | Max | DeepSeek Harness | 48/50 | 70.35 [66.59, 73.85] | 78.11 |
| 5 | GLM-5.4 | 最高 | ZCode Desktop | 35/50 | 49.17 [38.79, 59.30] | 54.21 |
| 6 | Tencent Hunyuan Hy4 Flash | High | WorkBuddy | 46/50 | 38.71 [34.03, 43.71] | 42.92 |

六组预测的 JSON 语法有效率均为 100%。评分器进一步校验位号、引脚和网络引用等结构约束。结构无效的页面按零命中计入总分。95% 置信区间由 5,000 次按页有放回抽样计算。去几何分移除 CoordEp 和 CoordPairs 后，将其余六项权重归一化。

### Mini 50 分项成绩

| 模型 | Refs | Values | Pins | Networks | Pairs | Names | CoordEp | CoordPairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Gemini Neon | **100.00** | **99.29** | 99.53 | **83.66** | **84.05** | **59.74** | **38.89** | **16.20** |
| Qwen-4.0-Max | 99.88 | 96.56 | 99.64 | 78.04 | 78.91 | 56.73 | 6.35 | 0.72 |
| Gemini Helium | **100.00** | 97.87 | **99.80** | 72.40 | 76.23 | 57.43 | 9.41 | 3.14 |
| DeepSeek-V4.1-Flash-1214 | 97.64 | 89.40 | 95.26 | 64.63 | 65.16 | 52.38 | 0.97 | 0.03 |
| GLM-5.4 | 70.26 | 64.87 | 68.57 | 41.24 | 41.66 | 37.29 | 6.84 | 0.72 |
| Tencent Hunyuan Hy4 Flash | 78.77 | 47.59 | 74.22 | 15.27 | 20.87 | 22.18 | 1.53 | 0.06 |

Gemini Neon 的运行日志记录总耗时为 41 分 46 秒，配置中仅标注 Gemini，Neon 型号由评测者确认。Gemini Helium 在 Gemini App 中完成，用户报告总耗时少于 20 分钟，推理档位未提供。模型名称与推理档位按运行配置及界面记录标注。不同 Harness 的图像显示方式和上下文管理可能影响结果。

---

## CircuitRead-Bench v0.1 综合评分

冻结版 **CircuitRead v15.5** 的 Overall 取值为 0–100。各项输入均为 0–1 的 F1，预测和参考同时为空时记为 1。

```text
Overall = 100 * (0.10*Names + 0.15*Refs + 0.15*Values + 0.15*Pins + 0.35*(Networks+Pairs)/2 + 0.10*(CoordEp+CoordPairs)/2)
```

Micro 先跨页汇总各项命中数、预测数和参考数，再计算 F1 和 Overall。Macro 先计算每页 Overall，再取算术平均。Networks 和 Pairs 分别衡量电气网络和端点对，CoordEp 和 CoordPairs 分别衡量坐标端点和坐标端点对。

### 验证集排行榜

三款模型均在 `dev20_color` 的同 20 张完整 PNG 上评测，按 Micro Overall 降序排列。分项为 Micro-F1（%），方括号为按页 Bootstrap 5,000 次的 95% 置信区间（seed = 42）。CircuitRead 在开发时使用过该验证集调优，榜单仅反映验证集表现。

| Model | Harness | Valid JSON (%) | Overall (95% CI) | Refs | Values | Pins | Networks | Pairs | Names | Coord Ep | Coord Pairs |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **CircuitRead v15.5** | Dedicated Pipeline · CircuitRead | N/A | **85.62 [77.63, 90.97]** | 94.84 | 87.23 | 93.43 | 70.91 | 87.73 | 74.94 | 93.15 | 87.59 |
| DeepSeek-V4.1-Flash | End-to-End VLM · DeepSeek Harness | 100 | 60.42 [47.19, 72.68] | 76.12 | 64.44 | 92.09 | 68.21 | 53.72 | 38.77 | 5.39 | 0.72 |
| Tencent Hunyuan Hy4 Flash | End-to-End VLM · WorkBuddy AI | 100 | 36.69 [18.63, 50.85] | 59.18 | 34.81 | 58.80 | 43.48 | 24.77 | 13.66 | 6.41 | 2.86 |

两个通用模型均使用统一提示词，每张图在独立、无状态的子任务中预测一次，无重试或事后修复。DeepSeek Harness 使用 `deepseek-flash`（4.1），推理强度为 `high`。WorkBuddy AI 使用 `hy4flash-free`，未报告推理强度。两端均未提供 Harness 版本、采样温度或输出上限。WorkBuddy AI 未报告 Token 用量。

**DeepSeek-V4.1-Flash 本轮用量**来自 DeepSeek Harness 界面（`deepseek-account/deepseek-flash`）。以下为整轮汇总，逐页日志未提供 Token 明细。

| 总计（Token） | 未缓存输入 | 缓存读取 | 缓存写入 | 输出 | 缓存命中率 | 消费金额（CNY） |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **891,847** | 27,383 | 831,872 | 0 | 32,592 | 96.8% | **¥7.37** |

Valid JSON 只统计语法解析成功率。DeepSeek 有 20/20 页通过结构校验，混元有 16/20 页通过。结构无效的页面按零命中计入 Micro，保留参考计数。CircuitRead 使用专用管线，JSON 生成率不适用。

### CircuitRead v15.5 冻结版成绩

| 评测集 | 页数 | Micro Overall (95% CI) | Macro Overall (95% CI) |
| --- | ---: | ---: | ---: |
| `dev20_color` | 20 | **85.62 [77.63, 90.97]** | **76.76 [70.11, 83.51]** |
| `dark_mode` | 20 | **85.62 [77.33, 90.97]** | **76.76 [70.22, 83.38]** |
| `dev20_gray` | 20 | **81.97 [71.33, 89.87]** | **73.46 [66.93, 80.28]** |
| `external2` / `external2_hue120` | 各 2 | **68.86** | **75.69** |
| `test27_blind`（封存，仅汇总） | 27 | **50.29** | — |

每个套件独立使用 NumPy `default_rng(42)`，按原始页序有放回抽样 5,000 次，每次抽取与原套件等量的页面。Micro 和 Macro 共享抽样索引，95% CI 取第 2.5 和 97.5 百分位。少于 5 页时不报告区间。封存测试仅报告汇总 Micro。

安装 NumPy 后运行[评分脚本](scripts/compute_overall_ci.py)，可同时指定多个含 `pages.json` 的评测目录。每页的 `score.elec_counts` 提供名称、位号、值、引脚、网络及端点对计数，`score.coord_endpoints` 和 `score.coord_pairs` 提供坐标计数，每项包含 `hit`、`pred`、`ref`。封存目录只读取 `summary_blind_only.json` 的 `metrics`。

```sh
python scripts/compute_overall_ci.py results/dev20_color results/dev20_gray
```

## 早期评测基准 (Phase 1 / V10-Fixed)

> 评测环境：使用 `eval_benchmark_v3.py` 在 easy50-pure 测试集（44 样本）上运行，采用 `LoRAModel` 封装器逐参数注入。

| 模型 / 检查点 | ExactMatch | CompF1 (标号F1) ↑ | CompPrec ↑ | CompRec ↑ | TokenRec ↑ | NED ↓ | RepRate ↓ | Diversity ↑ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **PaddleOCR-VL-0.9B 基座** | 0% | 0.0455 | 0.0455 | 0.0455 | 0.0016 | 0.9296 | 6.8% | 90.9% |
| **S400 (LoRA step 400)** | 0% | 0.1820 | 0.1862 | 0.2501 | 0.1302 | 0.8298 | 20.5% | 95.5% |
| **S600 (LoRA step 600) ★** | 0% | **0.2061** | **0.2024** | **0.3114** | **0.1540** | **0.8031** | **15.9%** | **90.9%** |
| **S800 (LoRA step 800)** | 0% | 0.2080 | 0.2862 | 0.1996 | 0.1191 | 0.8063 | 40.9% | 93.2% |

- **S600 检查点表现最优**：CompF1 较基座提升 4.5×，Token 召回率提升 96×，NED 相对误差降低 13.6%。
- **S800 出现过拟合**：重复率（RepRate）上升至 40.9%。
- **ExactMatch 均为 0%**：模型能定位并识别主要元器件，但暂无法单次无错重建整张复杂图纸。

---

## 数据集构成与划分

| 数据集划分 | 样本量 | 平均行数 | 平均字符数 | 数据构成与说明 |
| :--- | :---: | :---: | :---: | :--- |
| **训练集 (Train)** | 1,554 | 32.1 | 265 | 包含 KiCad 真实原理图 + 300 张合成文字对抗图 |
| **验证集 (Val)** | 171 | 33.4 | 278 | 独立原理图样本，经 7 轮质量校验 |
| **测试集 (Test)** | 44 / 89 | 30.5 | 250 | clean PNG 测试子集（easy50-pure: 44, easy100-pure: 89） |

---

## 数据收集与清洗流程

整个数据集经过 7 步递进式质量控制流程构建，确保标注质量和数据多样性：

```
KiCad 原理图设计
      │
      ▼
  SVG 矢量导出
      │
      ▼
  stroked-text 文字提取 ─── 自动提取所有可见文字
      │
      ▼
  初版 GT 标注生成
      │
      ▼
  第 1-3 轮：自动化校验 ─── 格式检查、路径验证、非法字符过滤
      │
      ▼
  第 4-5 轮：半自动清洗 ─── 元件标号正则匹配、参数值单位标准化
      │
      ▼
  第 6 轮：对比校验 ─── 与原始 KiCad 网表交叉验证
      │
      ▼
  第 7 轮：人工抽检 ─── 随机抽取 10% 样本逐行校对（标注准确率 > 99%）
      │
      ▼
  最终数据集 (Dataset A) ─── 混入 20% 合成文字对抗图片防模态塌缩
```

### 7 轮递进式质量验证

| 轮次 | 校验方法 | 检验工具/方式 | 覆盖率 | 发现与解决问题 |
|:----:|------|------|:----:|------|
| 1 | JSON 格式校验 | Python `json.loads` + schema 验证 | 100% | 解析失败样本直接剔除 |
| 2 | 图片路径验证 | `os.path.exists` 遍历 | 100% | 缺失图片标记并重新导出 |
| 3 | 非法字符过滤 | 正则匹配控制字符/乱码 | 100% | Unicode 替换、BOM 头清理 |
| 4 | 元件标号匹配 | `\b([RCDLQUJYF])\d+\b` 正则 | 100% | 检测标号格式不一致 |
| 5 | 参数值标准化 | 单位归一化（Ω/F/H/V/A） | 100% | `10k`/`10K`/`10kΩ` 统一 |
| 6 | KiCad 网表交叉验证 | 网表导出对比 | 100% | 缺失元件、多余元件标记 |
| 7 | 人工抽检 | 随机抽取 10%（152 样本）逐行校对 | 10% | 发现并修正边缘 case，准确率 > 99% |

---

## 数据集文件清单

- `ocr_vl_sft-train-v9-pure.jsonl` — 1,554 训练样本
- `ocr_vl_sft-val-v9-pure.jsonl` — 171 验证样本
- `ocr_vl_sft-synthetic-v3.jsonl` — 500 合成文字样本（参考）

---

## 引用

```bibtex
@misc{zhang2026circuitocr,
  title={CircuitOCR: LoRA Fine-Tuning PaddleOCR-VL for Circuit Schematic Understanding},
  author={Jianning Zhang},
  year={2026},
  publisher={GitHub},
  howpublished={\url{https://github.com/ZhangJ83/circuit-ocr-paddle}}
}
```

## 许可证

本项目采用 [MIT License](LICENSE) 许可证。
