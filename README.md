# Circuit OCR Dataset Final

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PaddleOCR-VL](https://img.shields.io/badge/Model-PaddleOCR--VL--0.9B-blue)](https://github.com/PaddlePaddle/PaddleOCR)
[![HuggingFace](https://img.shields.io/badge/Demo-HuggingFace-orange)](https://huggingface.co/spaces/yingchu83/CircuitOCR)

面向电路原理图 OCR 的高质量标注数据集，用于视觉语言模型（VLM）微调与评估。配套训练代码、评测脚本、技术报告见 [主项目仓库 (circuit-ocr-paddle)](https://github.com/ZhangJ83/circuit-ocr-paddle)。

---

## CircuitRead-Bench Mini 50 排行榜

Mini 50 覆盖 8 个电路领域，共 50 张完整原理图。主榜按 Micro Overall 降序排列，CircuitRead 只列本次冻结的最终版本。下方 v0.1 的 20 页验证集单独计分。

| 排名 | 模型 | 推理设置 | Harness | 结构有效 | Micro Overall ↑（95% CI） | 去几何 ↑ |
|---:|---|---|---|---:|---:|---:|
| 1 | **CircuitRead-Paddle-v5-4MP** | 4.0 MP 稀疏输入 | CircuitRead 冻结推理管线 · H100 | 50/50 | **84.80 [81.56, 88.30]** | 84.84 |
| 2 | Gemini Neon | — | Gemini App + Cloud VM | 50/50 | 82.90 [79.93, 85.58] | **89.05** |
| 3 | Qwen-4.0-Max | 极高 | Qoder CN | 50/50 | 77.90 [74.77, 80.80] | 86.17 |
| 4 | Gemini Helium | — | Gemini App | 50/50 | 77.03 [72.88, 80.66] | 84.89 |
| 5 | DeepSeek-V4.1-Flash-1214 | Max | DeepSeek Harness | 48/50 | 70.35 [66.59, 73.85] | 78.11 |
| 6 | GLM-5.4 | 最高 | ZCode Desktop | 35/50 | 49.17 [38.79, 59.30] | 54.21 |
| 7 | Tencent Hunyuan Hy4 Flash | High | WorkBuddy | 46/50 | 38.71 [34.03, 43.71] | 42.92 |

**CircuitRead v5** 的综合得分比 Gemini Neon 高 1.90 分，主要优势在网络命名和两项坐标指标。去掉坐标指标后，Gemini Neon 以 89.05 分居首。对同一批页面做配对 Bootstrap，v5 减去 Neon 的综合分差的 95% 置信区间为 **[−2.02, +6.02]**。区间包含零，当前名次只描述这 50 页的实测排序。

### Mini 50 分项成绩

各列为 Micro-F1（%），粗体标出列内最高值。

| 模型 | Refs | Values | Pins | Networks | Pairs | Names | CoordEp | CoordPairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CircuitRead-Paddle-v5-4MP | 98.81 | 94.62 | 97.07 | 68.40 | 71.35 | **83.23** | **94.94** | **74.10** |
| Gemini Neon | **100.00** | **99.29** | 99.53 | **83.66** | **84.05** | 59.74 | 38.89 | 16.20 |
| Qwen-4.0-Max | 99.88 | 96.56 | 99.64 | 78.04 | 78.91 | 56.73 | 6.35 | 0.72 |
| Gemini Helium | **100.00** | 97.87 | **99.80** | 72.40 | 76.23 | 57.43 | 9.41 | 3.14 |
| DeepSeek-V4.1-Flash-1214 | 97.64 | 89.40 | 95.26 | 64.63 | 65.16 | 52.38 | 0.97 | 0.03 |
| GLM-5.4 | 70.26 | 64.87 | 68.57 | 41.24 | 41.66 | 37.29 | 6.84 | 0.72 |
| Tencent Hunyuan Hy4 Flash | 78.77 | 47.59 | 74.22 | 15.27 | 20.87 | 22.18 | 1.53 | 0.06 |

### Mini 50 耗时与资源消耗

统计范围为 50 页推理，不含训练。耗时按时、分、秒列出。每页费用按全部 50 页均摊。横线表示未记录或无法归属，不能按零计算。

| 模型 | 耗时 | 计时依据 | Token 用量 | 费用或平台扣款 | 每页费用或扣款 |
|---|---:|---|---:|---:|---:|
| CircuitRead-Paddle-v5-4MP | 00:02:30 | H100 首末页写入间隔 | 58,769（仅输出） | GPU 费用未单列 | — |
| Gemini Neon | 00:41:45.795 | 运行日志 | — | — | — |
| Qwen-4.0-Max | 01:23:00 | 界面，109 次调用 | 29,204,961（当日界面） | 约 ¥35.31（估算） | 约 ¥0.7062 |
| Gemini Helium | < 00:20:00 | 评测者报告 | — | — | — |
| DeepSeek-V4.1-Flash-1214 | 00:51:30 | 界面 | 90,873,276 | ¥5.27（账单合计） | ¥0.1054 |
| GLM-5.4 | 02:29:00 | 界面 | 26,563,516（当日界面） | 约 ¥75.93（估算） | 约 ¥1.5187 |
| Tencent Hunyuan Hy4 Flash | 00:26:18 | 界面 | — | 15.19 平台代币 | 0.3038 代币 |

**计时与计量范围不同。** v5 的 150 秒来自原始归档内第 1 页至第 50 页的预测文件时间戳，不含加载模型及生成第一页的时间。50 次解码均正常结束，平均输出 1,175.38 Token/页，未计图片、提示词和缓存。通用模型的界面统计可能包含多轮上下文、工具调用与缓存读取。两类记录不能直接换算为端到端加速倍数或成本节省比例。

<details>
<summary>查看 Token 分项、费用依据和其他计时记录</summary>

| 模型 | 未缓存输入 | 缓存读取 | 输出 | 界面缓存命中率 | 配置起止差（秒） | 逐页累计（秒） |
|---|---:|---:|---:|---:|---:|---:|
| CircuitRead-Paddle-v5-4MP | — | — | 58,769 | — | — | — |
| Gemini Neon | — | — | — | — | 2,505.795 | 2,505.795 |
| Qwen-4.0-Max | 666,241 | 29,334,594 | 466,016 | 97.8% | 4,909.946 | 4,871.634 |
| DeepSeek-V4.1-Flash-1214 | 321,043 | 89,907,840 | 644,393 | 99.6% | 3,046.216 | 2,849.717 |
| GLM-5.4 | 972,194 | 24,938,496 | 652,826 | 96.2% | 8,535.989 | 8,435.804 |
| Tencent Hunyuan Hy4 Flash | — | — | — | — | 1,510.000 | 1,386.067 |

- **Qwen** 的 12 月 23 日界面总数与分项之和 30,466,851 相差 1,261,890。沿用评测时的[北京标准价](https://help.aliyun.com/zh/model-studio/model-pricing)和[缓存价格参考](https://news.qiniu.com/articles/qwen4-max-api-price-comparison-all-platforms)，未缓存输入、缓存读取、输出每百万 Token 分别按 ¥10、¥0.5、¥30 计算。[缓存计费](https://help.aliyun.com/zh/model-studio/context-cache)以控制台账单为准。
- **GLM** 沿用评测记录中的[智谱 API 价格](https://docs.bigmodel.cn/cn/guide/start/pricing)，三项每百万 Token 分别按 ¥8、¥2、¥28 计算。Qwen 与 GLM 的估算都假设当天分项全部归属本次评测，实际套餐扣款未知。
- **DeepSeek** 按评测者确认的 18:00–19:00 和 19:00–20:00 两个账单时段合计，¥2.26 + ¥3.01 = ¥5.27。
- **WorkBuddy** 记录的是评测者确认的实际平台代币扣款，未折算成人民币或模型 Token。Gemini 两次运行均未提供 Token 或独立费用。

</details>

### 评测说明

- **版本与输入**　v5 使用冻结的 `v5_sft_ep2`，由 PaddleOCR-VL-1.8 与 DFHP 组成 913.87M 参数阅读器，另配冻结的 30.8M U-Net v3、`reconcile_v4` 和引脚吸附。4.0 MP 是阅读器的像素预算。最终选择的是第二轮 SFT 权重。通用模型使用各自 Harness 的图像显示与上下文管理方式，模型名及推理档位据配置、界面和评测者记录标注。
- **评分**　每个系统按相同顺序提交 50 页，每页一份预测，350 份 JSON 均可解析。评分器另行检查位号、引脚、网络引用等结构约束。结构无效页按零命中计入。Gemini Helium 的原始提交分为 35 页和压缩包内的 15 页，按唯一 ID 合并后计分。
- **权重与区间**　Refs、Values、Pins 各占 15%，Networks、Pairs 各占 17.5%，Names 占 10%，CoordEp、CoordPairs 各占 5%。去几何分移除后两项再归一化。置信区间按页有放回抽样 5,000 次，随机种子 42，比较两个系统时每轮使用相同的页面索引。
- **适用范围**　v5 在 Mini 50 推理前已冻结，训练报告记录本轮选模未用 Mini 50。早期训练数据仍有仓库所有者或项目别名交集记录，尚不能据此排除所有历史同源风险。榜单只比较列出的系统与运行设置。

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
