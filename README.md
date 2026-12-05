# EbayBench

Can an AI predict how a particular eBay seller will respond to a buyer’s first offer? We gave six models the same 345 real offers from 115 sellers. Each model predicted each offer three times in a fresh context. All 6,210 predictions were valid.

**[Read the two-page report](runs/original-five/hackathon/report.pdf)** · [Complete scores and seller-level intervals](runs/original-five/checkpoints/deadline-6-models/results.json) · [Download the study](https://github.com/aryk555/EbayBench/releases)

## What we found

Five decisions from the actual seller improved accuracy by **13.3–19.1 percentage points** over five decisions from a similar seller. “Similar” means a different person who previously negotiated over comparable items at similar prices and discounts. All models saw the same asking price, offer and listing information for each comparison.

| Model | Real seller | Similar seller | No history | Real minus similar |
|---|---:|---:|---:|---:|
| Claude Opus 5.5 | 267/345 (77.4%) | 207/345 | 112/345 | +17.4 points |
| GPT-6.2 Astra | 265/345 (76.8%) | 211/345 | 131/345 | +15.7 points |
| GPT-5.6 Luna | 265/345 (76.8%) | 209/345 | 85/345 | +16.2 points |
| Qwen 3.8 | 259/345 (75.1%) | 193/345 | 66/345 | +19.1 points |
| Kimi K3.1 Pro | 252/345 (73.0%) | 206/345 | 90/345 | +13.3 points |
| DeepSeek Flash | 245/345 (71.0%) | 191/345 | 71/345 | +15.7 points |

The human sellers accepted 264 offers, declined 20 and countered 61. Always predicting accept would have scored 264/345. Claude, Astra and Luna were within three decisions of that reference, and none clearly beat it. Seller history carried useful information, while overall accuracy alone gave little reason to delegate a seller’s next decision.

## Does ten-example history help?

On a separate set of **201 identical offers from 67 sellers**, each model received the same five examples and then five additional older examples. Both columns below use those same offers.

| Model | 5 real examples | 10 real examples | Change |
|---|---:|---:|---:|
| Claude Opus 5.5 | 160/201 (79.6%) | 174/201 (86.6%) | +7.0 points |
| Qwen 3.8 | 157/201 (78.1%) | 174/201 (86.6%) | +8.5 points |
| Kimi K3.1 Pro | 155/201 (77.1%) | 173/201 (86.1%) | +9.0 points |
| DeepSeek Flash | 148/201 (73.6%) | 170/201 (84.6%) | +10.9 points |

The range across these four models narrowed from 12 correct predictions to four. More history also helped when it came from a similar seller. For Claude, the extra benefit attributable to selecting the actual seller grew by 1.5 points (95% seller interval −4.0 to +7.0). Astra and Luna ran on the primary five-example study. In a smaller GLM checkpoint, accuracy went from 24/30 to 26/30. [Claude history study](runs/claude/history-length/README.md) · [Open-model history study](runs/format-repair/history-length/summary/67-sellers/report.pdf) · [GLM checkpoint](runs/format-repair/standalone-glm/history-length/results/direct32768/glm/10-sellers/results.json)

## Reproduce and investigate

- **How cases were built.** We used manual seller replies to the first buyer offer, held out distinct listings, and selected historical responses completed before the target arrived. Every model was scored on the recorded human action. A counter price was scored separately. [Design and exclusions](docs/available-run.md) · [Frozen case inputs and answer key](runs/deadline/frame) · [Grading rules](docs/scoring.md)
- **How to repeat the analysis.** Install the pinned report dependencies and run the commands below from the repository root. The graders read saved model predictions. Generating fresh model responses requires access to the corresponding endpoints or isolated model sessions. [Scripts](benchmark) · [Raw Astra and Luna predictions](runs/deadline/models) · [Original five-example scoring plan](runs/deadline/scoring_plan.json)
- **Additional evidence.** DeepSeek, Qwen and Kimi each gained 11.2–11.6 points with the real seller’s history on 2,934 additional offers from 978 different sellers. The original bounded study used an accessible prefix of listings. A larger 6,000-offer design remains a proposal. [Replication results](runs/original-five/replication/README.md) · [7-model comparison on 60 offers](runs/original-five/stage20/README.md) · [Earlier pilots](pilots/README.md)

```bash
python -m pip install -r benchmark/report-requirements.txt
python benchmark/grade_hosted.py deadline --direct --require-complete
python benchmark/replay_claude_release.py deadline
python benchmark/original_report.py
```

Backus, Blake, Larsen and Tadelis published the anonymized bargaining data. [NBER dataset](https://www.nber.org/research/data/best-offer-sequential-bargaining) · [Original files and codebook](https://back.nber.org/appendix/w24306/bargaining/)
