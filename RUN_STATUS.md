# EbayBench progress · December 05, 05:01 PM Eastern

Can an AI learn how one particular seller responds to offers? The answer key is the actual manual reply to the first offer on a held-out listing. Each target is shown three times in isolated contexts. The two history prompts contain five earlier decisions formatted identically. A matched seller is a different seller with similar items, asking prices and discounts.

## 345 identical offers from 115 sellers

| Model | Real history | Similar history | No history | Real minus similar, 95% seller interval | Real minus none | Fixed / spoiled | Valid replies |
|---|---:|---:|---:|---:|---:|---:|---:|
| Astra | 265/345 | 211/345 | 131/345 | +15.7 pp (+8.7, +22.6) | +38.8 pp | 81 / 27 | 1035/1035 |
| Luna | 265/345 | 209/345 | 85/345 | +16.2 pp (+9.3, +23.2) | +52.2 pp | 86 / 30 | 1035/1035 |
| DeepSeek Flash | 245/345 | 191/345 | 71/345 | +15.7 pp (+8.7, +22.9) | +50.4 pp | 86 / 32 | 1035/1035 |
| Qwen 3.8 | 259/345 | 193/345 | 66/345 | +19.1 pp (+12.2, +26.1) | +55.9 pp | 98 / 32 | 1035/1035 |
| Kimi K3.1 Pro | 252/345 | 206/345 | 90/345 | +13.3 pp (+6.1, +20.6) | +47.0 pp | 83 / 37 | 1035/1035 |
| GLM 5.3 Flash | 257/345 | 197/345 | 83/345 | +17.4 pp (+10.7, +24.1) | +50.4 pp | 91 / 31 | 1017/1035 |
| Claude Opus 5.5 | 267/345 | 207/345 | 112/345 | +17.4 pp (+10.4, +24.1) | +44.9 pp | 88 / 28 | 1035/1035 |

Human decisions: 264 accepts, 20 declines, 61 counters. Counts show correct actions. Interval estimates resample whole sellers.

[Two-page report](runs/original-five/deadline/report.pdf) · [Graph](runs/original-five/deadline/accuracy.png) · [All action-specific and price results](runs/original-five/deadline/results.json)

## 60 identical offers from 20 sellers

| Model | Real history | Similar history | No history | Real minus similar, 95% seller interval | Real minus none | Fixed / spoiled | Valid replies |
|---|---:|---:|---:|---:|---:|---:|---:|
| Astra | 48/60 | 36/60 | 17/60 | +20.0 pp (+0.0, +40.0) | +51.7 pp | 18 / 6 | 180/180 |
| Luna | 50/60 | 36/60 | 13/60 | +23.3 pp (+5.0, +43.3) | +61.7 pp | 18 / 4 | 180/180 |
| DeepSeek Flash | 47/60 | 33/60 | 10/60 | +23.3 pp (+8.3, +38.3) | +61.7 pp | 17 / 3 | 180/180 |
| Qwen 3.8 | 47/60 | 33/60 | 9/60 | +23.3 pp (+6.7, +41.7) | +63.3 pp | 19 / 5 | 180/180 |
| Kimi K3.1 Pro | 47/60 | 35/60 | 15/60 | +20.0 pp (+0.0, +40.0) | +53.3 pp | 18 / 6 | 180/180 |
| GLM 5.3 Flash | 46/60 | 35/60 | 12/60 | +18.3 pp (-1.7, +38.3) | +56.7 pp | 19 / 8 | 175/180 |
| Claude Opus 5.5 | 51/60 | 34/60 | 16/60 | +28.3 pp (+10.0, +46.7) | +58.3 pp | 21 / 4 | 180/180 |

Human decisions: 49 accepts, 3 declines, 8 counters. Counts show correct actions. Interval estimates resample whole sellers.

[Two-page report](runs/original-five/stage20/report.pdf) · [Graph](runs/original-five/stage20/accuracy.png) · [All action-specific and price results](runs/original-five/stage20/results.json)

## Descriptive comparison requested after scoring

The human sellers accepted 264 of 345 offers (76.5%). Always accepting would get those 264 right. Claude with genuine history got 267 right: it correctly identified 48 declines or counters while missing 45 accepts. Its net edge is three offers, +0.9 points (95% whole-seller interval −5.2 to +7.2). Qwen got 259, Kimi 252, and DeepSeek 245. The evidence is stronger for learning this seller relative to another seller than for improving total accuracy over always accepting.

## Timed five-model checkpoint: 139 offers, 76 sellers

This secondary roster was frozen during collection using the original dispatch order. Each included offer has all three responses for each of the five models.

- Astra: 103 real / 87 similar / 46 no history; real minus similar +11.5 points.
- Luna: 102 real / 86 similar / 30 no history; real minus similar +11.5 points.
- DeepSeek Flash: 91 real / 81 similar / 24 no history; real minus similar +7.2 points.
- Qwen 3.8: 99 real / 82 similar / 21 no history; real minus similar +12.2 points.
- Kimi K3.1 Pro: 96 real / 85 similar / 31 no history; real minus similar +7.9 points.

[Full timed report, intervals and two examples](runs/deadline/timed750/results/README.md)

## Collection status

The 345-offer table above lists models with scored results across all three conditions. Each complete model contributes 1,035 predictions. The following receipts track the Codex and Claude runs.

- Astra: 1,035/1,035 recorded.
- Luna: 1,035/1,035 recorded.
- Claude Opus 5.5: 1,035/1,035 recorded. Settled Claude API use including development: USD 3.13.
- GLM uses its separately qualified 32,768-token serving configuration. [Raw development qualification](runs/format-repair/standalone-glm/qualification.json).

## Disjoint replication

The larger frozen sample adds 2,934 offers from 978 different sellers. Per model, 8,802 calls cover the three primary conditions and 402 additional calls cover a twenty-example subset.

- deepseek: all 9,204 predictions complete. Real-history accuracy 69.8%, gain +11.6 points. [Report](runs/format-repair/results/direct/deepseek_expanded_results/README.md).
- qwen: all 9,204 predictions complete. Real-history accuracy 73.4%, gain +11.2 points. [Report](runs/format-repair/results/direct/qwen_expanded_results/README.md).
- kimi: all 9,204 predictions complete. Real-history accuracy 73.0%, gain +11.2 points. [Report](runs/format-repair/results/direct/kimi_expanded_results/README.md).

## Additional history-length experiment

The table counts correct predictions using the real seller’s history on the same 201 offers from 67 sellers. Each offer kept the same comparison seller at every tested length. DeepSeek, Qwen and Kimi returned 4,824 valid predictions across four lengths and both history conditions.

| Model | 5 examples | 10 examples | 15 examples | 20 examples |
|---|---:|---:|---:|---:|
| DeepSeek Flash | 148/201 | 170/201 | 168/201 | 169/201 |
| Qwen 3.8 | 157/201 | 174/201 | 168/201 | 169/201 |
| Kimi K3.1 Pro | 155/201 | 173/201 | 170/201 | 172/201 |
| [Claude Opus 5.5](runs/claude/history-length/README.md) | 160/201 | 174/201 | — | — |

Claude tested five and ten examples. Its advantage over similar-seller history changed by +1.5 percentage points (95% seller interval -4.0 to +7.0).

Ten scored highest for DeepSeek, Qwen and Kimi on this group. The primary benchmark keeps five examples.

On a separate history-length comparison of 30 offers from 10 sellers, GLM scored 24/30, 26/30, 27/30, 27/30 at 5, 10, 15 and 20 examples, respectively. [GLM report](runs/format-repair/standalone-glm/history-length/results/direct32768/glm/10-sellers/README.md).

[Length report](runs/format-repair/history-length/summary/67-sellers/report.pdf) · [Sampling and data restrictions](docs/available-run.md) · [Research assessment and track fit](docs/research-brief.md) · [All scored cohorts](RESULTS.md) · [Reproducible releases](https://github.com/aryk555/EbayBench/releases)
