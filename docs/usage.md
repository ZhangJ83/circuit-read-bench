# Mini 50 · 用量明细与计费依据

按全部 50 页均摊，DeepSeek 每页 ¥0.1054，WorkBuddy 每页 0.3038 平台代币。Qwen 和 GLM 估算每页分别为 ¥0.7062 和 ¥1.5187。

| 模型 | 未缓存输入 | 缓存读取 | 输出 | 界面缓存命中率 | 配置起止差（秒） | 逐页累计（秒） |
|---|---:|---:|---:|---:|---:|---:|
| CircuitRead | — | — | 58,769 | — | — | — |
| Gemini Neon | — | — | — | — | 2,505.795 | 2,505.795 |
| Qwen-4.0-Max | 666,241 | 29,334,594 | 466,016 | 97.8% | 4,909.946 | 4,871.634 |
| DeepSeek-V4.1-Flash-1214 | 321,043 | 89,907,840 | 644,393 | 99.6% | 3,046.216 | 2,849.717 |
| GLM-5.4 | 972,194 | 24,938,496 | 652,826 | 96.2% | 8,535.989 | 8,435.804 |
| Tencent Hunyuan Hy4 Flash | — | — | — | — | 1,510.000 | 1,386.067 |

- **Qwen** 的 12 月 23 日界面总数与分项之和 30,466,851 相差 1,261,890。沿用评测时的[北京标准价](https://help.aliyun.com/zh/model-studio/model-pricing)和[缓存价格参考](https://news.qiniu.com/articles/qwen4-max-api-price-comparison-all-platforms)，未缓存输入、缓存读取、输出每百万 Token 分别按 ¥10、¥0.5、¥30 计算。[缓存计费](https://help.aliyun.com/zh/model-studio/context-cache)以控制台账单为准。
- **GLM** 沿用评测记录中的[智谱 API 价格](https://docs.bigmodel.cn/cn/guide/start/pricing)，三项每百万 Token 分别按 ¥8、¥2、¥28 计算。Qwen 与 GLM 的估算都假设当天分项全部归属本次评测，实际套餐扣款未知。
- **DeepSeek** 按评测者确认的 18:00–19:00 和 19:00–20:00 两个账单时段合计，¥2.26 + ¥3.01 = ¥5.27。
- **WorkBuddy** 记录的是评测者确认的实际平台代币扣款，未折算成人民币或模型 Token。Gemini 两次运行均未提供 Token 或独立费用。
