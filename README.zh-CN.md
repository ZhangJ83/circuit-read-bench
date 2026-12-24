# CircuitRead-Bench

[English](README.md) · [评分规则](SCORING.md) · [识别提示词](prompts/recognition.txt) · [示例](#运行示例)

CircuitRead-Bench 评测从整页电路原理图还原元器件、引脚坐标和电气连接的能力。公开仓库提供评分代码、提示词和一份独立的分压电路示例。Mini 50 的正式题图与参考答案保持封闭。

## CircuitRead-Bench Mini 50 排行榜

Mini 50 覆盖 8 个电路领域，共 50 张完整原理图。主榜按 Micro Overall 降序排列，CircuitRead 采用首次公开发布的模型。

| 排名 | 模型 | 推理设置 | Harness | 结构有效 | Micro Overall ↑（95% CI） | 去几何 ↑ |
|---:|---|---|---|---:|---:|---:|
| 1 | **CircuitRead** | 4.0 MP 稀疏输入 | CircuitRead 冻结推理管线 · H100 | 50/50 | **84.80 [81.56, 88.30]** | 84.84 |
| 2 | Gemini Neon | — | Gemini App + Cloud VM | 50/50 | 82.90 [79.93, 85.58] | **89.05** |
| 3 | Qwen-4.0-Max | 极高 | Qoder CN | 50/50 | 77.90 [74.77, 80.80] | 86.17 |
| 4 | Gemini Helium | — | Gemini App | 50/50 | 77.03 [72.88, 80.66] | 84.89 |
| 5 | DeepSeek-V4.1-Flash-1214 | Max | DeepSeek Harness | 48/50 | 70.35 [66.59, 73.85] | 78.11 |
| 6 | GLM-5.4 | 最高 | ZCode Desktop | 35/50 | 49.17 [38.79, 59.30] | 54.21 |
| 7 | Tencent Hunyuan Hy4 Flash | High | WorkBuddy | 46/50 | 38.71 [34.03, 43.71] | 42.92 |

**CircuitRead** 的综合得分比 Gemini Neon 高 1.90 分，主要优势在网络命名和两项坐标指标。去掉坐标指标后，Gemini Neon 以 89.05 分居首。对同一批页面做配对 Bootstrap，CircuitRead 减去 Neon 的综合分差的 95% 置信区间为 **[−2.02, +6.02]**。区间包含零，当前名次只描述这 50 页的实测排序。

### Mini 50 分项成绩

各列为 Micro-F1（%），粗体标出列内最高值。

| 模型 | Refs | Values | Pins | Networks | Pairs | Names | CoordEp | CoordPairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CircuitRead | 98.81 | 94.62 | 97.07 | 68.40 | 71.35 | **83.23** | **94.94** | **74.10** |
| Gemini Neon | **100.00** | **99.29** | 99.53 | **83.66** | **84.05** | 59.74 | 38.89 | 16.20 |
| Qwen-4.0-Max | 99.88 | 96.56 | 99.64 | 78.04 | 78.91 | 56.73 | 6.35 | 0.72 |
| Gemini Helium | **100.00** | 97.87 | **99.80** | 72.40 | 76.23 | 57.43 | 9.41 | 3.14 |
| DeepSeek-V4.1-Flash-1214 | 97.64 | 89.40 | 95.26 | 64.63 | 65.16 | 52.38 | 0.97 | 0.03 |
| GLM-5.4 | 70.26 | 64.87 | 68.57 | 41.24 | 41.66 | 37.29 | 6.84 | 0.72 |
| Tencent Hunyuan Hy4 Flash | 78.77 | 47.59 | 74.22 | 15.27 | 20.87 | 22.18 | 1.53 | 0.06 |

### Mini 50 耗时与资源消耗

**CircuitRead · H100 · 2 分 30 秒**。第 1 页到第 50 页的预测文件写入时间相隔 150 秒，49 次相邻写入平均间隔为 **3.06 秒**。此计时不含模型加载和第 1 页生成。50 页共输出 58,769 个 Token，平均每页 1,175.38 个。

| 模型 | 耗时（时:分:秒） | 计时依据 | Token 用量 |
|---|---:|---|---:|
| **CircuitRead** | **00:02:30** | H100 首末页写入间隔 | 58,769（仅输出） |
| Gemini Neon | 00:41:45.795 | 运行日志 | — |
| Qwen-4.0-Max | 01:23:00 | 界面，109 次调用（估算 ¥35.31） | 29,204,961（当日界面） |
| Gemini Helium | < 00:20:00 | 评测者报告 | — |
| DeepSeek-V4.1-Flash-1214 | 00:51:30 | 界面（账单合计 ¥5.27） | 90,873,276 |
| GLM-5.4 | 02:29:00 | 界面（估算 ¥75.93） | 26,563,516（当日界面） |
| Tencent Hunyuan Hy4 Flash | 00:26:18 | 界面（扣款 15.19 平台代币） | — |

仅统计推理。CircuitRead 没有独立的 GPU 费用记录，输出量未计图片、提示词和缓存。通用模型的界面统计可能包含多轮上下文、工具调用与缓存读取。计时起止点与硬件不同，不能直接换算为端到端加速倍数或成本节省比例。横线表示用量未知。

[查看用量明细与计费依据](docs/usage.md)

### 评测说明

- **模型与输入**　CircuitRead 使用第二轮监督微调后冻结的权重。PaddleOCR-VL-1.8 与 DFHP 组成 913.87M 参数阅读器，另配冻结的 30.8M U-Net、网络连接校正与引脚吸附。阅读器的像素预算为 4.0 MP。通用模型使用各自 Harness 的图像显示与上下文管理方式，模型名及推理档位据配置、界面和评测者记录标注。
- **评分**　每个系统按相同顺序提交 50 页，每页一份预测，350 份 JSON 均可解析。评分器另行检查位号、引脚、网络引用等结构约束。结构无效页按零命中计入。
- **权重与区间**　Refs、Values、Pins 各占 15%，Networks、Pairs 各占 17.5%，Names 占 10%，CoordEp、CoordPairs 各占 5%。去几何分移除后两项再归一化。置信区间按页有放回抽样 5,000 次，随机种子 42，比较两个系统时每轮使用相同的页面索引。
- **适用范围**　CircuitRead 在 Mini 50 推理前已冻结，训练报告记录本轮选模未用 Mini 50。早期训练数据仍有仓库所有者或项目别名交集记录，尚不能据此排除所有历史同源风险。榜单只比较列出的系统与运行设置。

## 运行示例

使用 Python 3.10 或更高版本，在仓库根目录运行以下命令。

```bash
python -m pip install -r requirements.txt
python eval/score.py --references examples/references --predictions examples/predictions
python -m unittest discover -s tests
```

[分压电路](examples/divider.svg)的[示例预测](examples/predictions/divider.json)与[参考答案](examples/references/divider.json)完全匹配，预期得分为 100。替换两个目录即可为自有标注集评分。示例分数仅用于验证安装。

通用模型逐页看图，每页只提交一次，禁止使用外部 OCR、EDA 软件、联网检索、其他模型或事后修正。专用系统使用冻结的推理管线。
