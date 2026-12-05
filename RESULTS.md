# EbayBench results

Each submitted decision is compared with the historical seller's actual manual reply. Every model in a given cohort receives identical offers. Five prior decisions come either from the real seller or from a different seller in a similar category and price range. A missing entry means a registered cohort has yet to be scored.

[Design and data counts](docs/available-run.md) · [Response format study](docs/output-repair.md) · [Downloadable releases](https://github.com/aryk555/EbayBench/releases)

**[7 models on the same 345 offers](runs/original-five/deadline/README.md)** · [Two-page report](runs/original-five/deadline/report.pdf) · [Graph](runs/original-five/deadline/accuracy.png)

**[7 models on the same 60 offers](runs/original-five/stage20/README.md)** · [Two-page report](runs/original-five/stage20/report.pdf) · [Graph](runs/original-five/stage20/accuracy.png)

## Direct answers with an 8,192-token allowance

DeepSeek, Qwen and Kimi qualified for direct answers on separate development offers. The Astra and Luna rows reuse the original isolated Codex predictions for those offers.

[Five-model brief](runs/format-repair/final/report.pdf) · [Change from the original format](runs/format-repair/comparison/direct/README.md)

| Real offers | Model | Correct, real / similar / none | Valid, real / similar / none | Real minus similar (95% seller interval) |
|---:|---|---:|---:|---:|
| 2,934 | [DeepSeek Flash](runs/format-repair/results/direct/three_direct_expanded_results/README.md) | 2047 / 1707 / 782 | 2934 / 2934 / 2934 | +11.6 pp (+9.2 to +14.0) |
| 2,934 | [Qwen 3.8](runs/format-repair/results/direct/three_direct_expanded_results/README.md) | 2155 / 1825 / 647 | 2934 / 2934 / 2934 | +11.2 pp (+8.8 to +13.6) |
| 2,934 | [Kimi K3.1 Pro](runs/format-repair/results/direct/three_direct_expanded_results/README.md) | 2143 / 1813 / 912 | 2934 / 2934 / 2934 | +11.2 pp (+8.8 to +13.7) |
| 345 | [Astra](runs/format-repair/results/direct/five_direct_deadline_results/README.md) | 265 / 211 / 131 | 345 / 345 / 345 | +15.7 pp (+8.7 to +22.6) |
| 345 | [Luna](runs/format-repair/results/direct/five_direct_deadline_results/README.md) | 265 / 209 / 85 | 345 / 345 / 345 | +16.2 pp (+9.3 to +23.2) |
| 345 | [DeepSeek Flash](runs/format-repair/results/direct/five_direct_deadline_results/README.md) | 245 / 191 / 71 | 345 / 345 / 345 | +15.7 pp (+8.7 to +22.9) |
| 345 | [Qwen 3.8](runs/format-repair/results/direct/five_direct_deadline_results/README.md) | 259 / 193 / 66 | 345 / 345 / 345 | +19.1 pp (+12.2 to +26.1) |
| 345 | [Kimi K3.1 Pro](runs/format-repair/results/direct/five_direct_deadline_results/README.md) | 252 / 206 / 90 | 345 / 345 / 345 | +13.3 pp (+6.1 to +20.6) |
| 60 | [Astra](runs/format-repair/results/direct/five_direct_stage20_results/README.md) | 48 / 36 / 17 | 60 / 60 / 60 | +20.0 pp (+0.0 to +40.0) |
| 60 | [Luna](runs/format-repair/results/direct/five_direct_stage20_results/README.md) | 50 / 36 / 13 | 60 / 60 / 60 | +23.3 pp (+5.0 to +43.3) |
| 60 | [DeepSeek Flash](runs/format-repair/results/direct/five_direct_stage20_results/README.md) | 47 / 33 / 10 | 60 / 60 / 60 | +23.3 pp (+8.3 to +38.3) |
| 60 | [Qwen 3.8](runs/format-repair/results/direct/five_direct_stage20_results/README.md) | 47 / 33 / 9 | 60 / 60 / 60 | +23.3 pp (+6.7 to +41.7) |
| 60 | [Kimi K3.1 Pro](runs/format-repair/results/direct/five_direct_stage20_results/README.md) | 47 / 35 / 15 | 60 / 60 / 60 | +20.0 pp (+0.0 to +40.0) |

## Fallback with default reasoning and a 16,384-token allowance

This panel requires all four Modal models to qualify on the same fallback setting. Any Codex rows reuse the original isolated calls.

Awaiting completed, verified predictions.

## Original serving configuration

The Modal endpoints shared a 1,024-token generation budget. Invalid final replies score zero. Some models used the allowance on reasoning before returning a decision.

| Real offers | Model | Correct, real / similar / none | Valid, real / similar / none | Real minus similar (95% seller interval) |
|---:|---|---:|---:|---:|
| 2,934 | [Qwen 3.8](runs/expanded/qwen_expanded_results/README.md) | 1567 / 1373 / 218 | 1852 / 1818 / 1099 | +6.6 pp (+4.2 to +9.1) |
| 2,934 | [Kimi K3.1 Pro](runs/expanded/kimi_expanded_results/README.md) | 1710 / 1472 / 609 | 2115 / 2083 / 1951 | +8.1 pp (+5.8 to +10.5) |
| 345 | [Astra](runs/deadline/six_deadline_results/README.md) | 265 / 211 / 131 | 345 / 345 / 345 | +15.7 pp (+8.7 to +22.6) |
| 345 | [Luna](runs/deadline/six_deadline_results/README.md) | 265 / 209 / 85 | 345 / 345 / 345 | +16.2 pp (+9.3 to +23.2) |
| 345 | [DeepSeek Flash](runs/deadline/six_deadline_results/README.md) | 210 / 164 / 26 | 240 / 215 / 107 | +13.3 pp (+6.7 to +20.0) |
| 345 | [Qwen 3.8](runs/deadline/six_deadline_results/README.md) | 199 / 155 / 21 | 226 / 197 / 135 | +12.8 pp (+5.8 to +19.7) |
| 345 | [Kimi K3.1 Pro](runs/deadline/six_deadline_results/README.md) | 212 / 175 / 65 | 250 / 237 / 249 | +10.7 pp (+3.5 to +18.0) |
| 345 | [GLM 5.3 Flash](runs/deadline/six_deadline_results/README.md) | 238 / 187 / 84 | 308 / 298 / 313 | +14.8 pp (+7.2 to +22.3) |
| 60 | [Astra](runs/deadline/six_stage20_results/README.md) | 48 / 36 / 17 | 60 / 60 / 60 | +20.0 pp (+0.0 to +40.0) |
| 60 | [Luna](runs/deadline/six_stage20_results/README.md) | 50 / 36 / 13 | 60 / 60 / 60 | +23.3 pp (+5.0 to +43.3) |
| 60 | [DeepSeek Flash](runs/deadline/six_stage20_results/README.md) | 38 / 30 / 5 | 43 / 35 / 21 | +13.3 pp (-5.0 to +31.7) |
| 60 | [Qwen 3.8](runs/deadline/six_stage20_results/README.md) | 36 / 27 / 3 | 39 / 33 / 29 | +15.0 pp (-3.3 to +33.3) |
| 60 | [Kimi K3.1 Pro](runs/deadline/six_stage20_results/README.md) | 39 / 33 / 10 | 45 / 45 / 46 | +10.0 pp (-10.0 to +30.0) |
| 60 | [GLM 5.3 Flash](runs/deadline/six_stage20_results/README.md) | 43 / 32 / 15 | 52 / 54 / 58 | +18.3 pp (-1.7 to +38.3) |

## Separately qualified GLM deployment

GLM has an independent development gate and uses its own serving configuration. [Registered addendum](runs/format-repair/standalone-glm/plan.json)

Selected setting: direct32768. [Development replay](runs/format-repair/standalone-glm/qualification.json)

| Real offers | Model | Correct, real / similar / none | Valid, real / similar / none | Real minus similar (95% seller interval) |
|---:|---|---:|---:|---:|
| 345 | [GLM 5.3 Flash](runs/format-repair/standalone-glm/results/direct32768/glm_deadline_results/README.md) | 257 / 197 / 83 | 342 / 340 / 335 | +17.4 pp (+10.7 to +24.1) |
| 60 | [GLM 5.3 Flash](runs/format-repair/standalone-glm/results/direct32768/glm_stage20_results/README.md) | 46 / 35 / 12 | 58 / 59 / 58 | +18.3 pp (-1.7 to +38.3) |

[GLM history length, 30 offers from 10 sellers](runs/format-repair/standalone-glm/history-length/results/direct32768/glm/10-sellers/README.md)

[GLM history length, 201 offers from 67 sellers](runs/format-repair/standalone-glm/history-length/results/direct32768/glm/67-sellers/README.md)

## How many examples help?

The same 201 offers from 67 sellers support 5, 10, 15 and 20 prior decisions from each of the same two sellers. A first checkpoint uses 30 of those offers. The change in the real-minus-similar advantage measures whether learning more about this particular person improves the prediction.

- [201 offers, comparison graph](runs/format-repair/history-length/summary/67-sellers/report.pdf)
- [deepseek, 201 paired offers](runs/format-repair/history-length/results/direct/deepseek/67-sellers/README.md)
- [qwen, 201 paired offers](runs/format-repair/history-length/results/direct/qwen/67-sellers/README.md)
- [kimi, 201 paired offers](runs/format-repair/history-length/results/direct/kimi/67-sellers/README.md)
- [Claude Opus 5.5, five versus ten examples on 201 paired offers](runs/claude/history-length/README.md)
- [30 offers, comparison graph](runs/format-repair/history-length/summary/10-sellers/report.pdf)
- [deepseek, 30 paired offers](runs/format-repair/history-length/results/direct/deepseek/10-sellers/README.md)
- [qwen, 30 paired offers](runs/format-repair/history-length/results/direct/qwen/10-sellers/README.md)
- [kimi, 30 paired offers](runs/format-repair/history-length/results/direct/kimi/10-sellers/README.md)

## Claude on the original 345 offers

- [Claude scored on 345 offers](runs/claude/results/deadline/report.pdf)
- [Paired cross-model comparison, deadline](runs/claude/comparisons/deadline/README.md)
- [Claude scored on 60 offers](runs/claude/results/stage20/report.pdf)
- [Paired cross-model comparison, stage20](runs/claude/comparisons/stage20/README.md)

## Same offers with a higher reasoning budget

Each linked sensitivity check reran all 180 conditions on the first 60 offers with 4,096 output tokens. Model settings, target offers and histories were otherwise fixed.

- [DeepSeek Flash](runs/sensitivity/deepseek/stage20_results/README.md)
- [Qwen 3.8](runs/sensitivity/qwen/stage20_results/README.md)
- [Kimi K3.1 Pro](runs/sensitivity/kimi/stage20_results/README.md)
- [GLM 5.3 Flash](runs/sensitivity/glm/stage20_results/README.md)

The 60 offers are included in the 345-offer sample. The 2,934-offer sample is disjoint. The tables use the number of offers in the left column as the denominator for every condition. A model's report includes cases where history helped or hurt, counter-price errors and per-action recall.
