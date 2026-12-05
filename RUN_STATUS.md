# EbayBench | December 5 checkpoint, 3:54 p.m. Eastern

**The primary comparison uses five prior decisions.** On 345 identical offers from 115 sellers, the real seller's history improved action accuracy by 13.3–19.1 percentage points for the three completed direct-answer models. All 3,105 responses were valid.

| Model | Real seller | Similar seller | No history | Gain over similar seller, 95% seller interval |
|---|---:|---:|---:|---:|
| DeepSeek V4.1 Flash | 245/345 (71.0%) | 191/345 | 71/345 | +15.7 pp (+8.7 to +22.9) |
| Qwen 3.8 | 259/345 (75.1%) | 193/345 | 66/345 | +19.1 pp (+12.2 to +26.1) |
| Kimi K3.1 Pro | 252/345 (73.0%) | 206/345 | 90/345 | +13.3 pp (+6.1 to +20.6) |

The real sellers accepted 264 offers, declined 20 and countered 61. Each prompt contains either five decisions by the seller, five by one similar seller, or no history. Each target was the first buyer offer, and the actual manual decision is the answer key. The interval resamples whole sellers.

[Two-page report](runs/format-repair/results/direct/modal_only_deadline_results/report.pdf) · [Graph](runs/format-repair/results/direct/modal_only_deadline_results/accuracy.png) · [Per-action accuracy, counter-price errors and two real examples](runs/format-repair/results/direct/modal_only_deadline_results/report.md) · [Raw source proof](runs/format-repair/results/direct/modal_only_deadline_results/source_proof.json)

## Benchmarks still in progress

- **Astra and Luna:** 645/1,035 and 617/1,035 recorded predictions at 3:53:51 p.m. A coordination slot now runs an additional isolated respondent, for five in parallel. Original model IDs, prompts and five-example histories are preserved. [Live counts](runs/deadline/collection_status.json) · [Handoff record](runs/deadline/dispatch-handoff.json)
- **Claude Opus 5.5:** 90/90 development replies were valid. On the first 60 test offers (20 sellers), it got 51/60 correct with real history, 34/60 with similar history and 16/60 without history. All 180 test replies were valid. At least 410 of the full 1,035 test predictions were logged. [Report](runs/claude/results/stage20/report.pdf) · [Raw replies](runs/claude/results/stage20/predictions.jsonl) · [Usage ledger](runs/claude/usage.json)
- **GLM 5.3 Flash:** 89/90 valid development replies qualified its separately reported 32,768-token setting. Its result uses a different serving configuration from the direct-answer trio. [Qualification and native sources](runs/format-repair/standalone-glm/qualification.json)
- **Large replication:** 2,934 different offers from 978 sellers. The direct-answer workers have logged at least 4,500/9,204 requests for DeepSeek, 4,500/9,204 for Qwen and 3,300/9,204 for Kimi. Each model has 8,802 required five-example or no-history requests and 402 additional twenty-example requests. [Frozen frame](runs/expanded/frame/manifest.json)

On the same first 60 offers, Astra got 48/60 right with real history, 36/60 with similar history and 17/60 without it. Luna got 50/60, 36/60 and 13/60. These 60 are included in the original 345. [Five-model checkpoint](runs/format-repair/results/direct/five_direct_stage20_results/README.md)

## Separate history-length check

All three Modal models finished all eight conditions on the same 201 offers and 67 sellers, with 4,824 valid decisions. Each length uses the same real seller and the same comparison seller for an offer. Counts below are correct predictions with the real seller's history.

| Model | 5 examples | 10 | 15 | 20 | Extra correct from 5 to 10 | Change in real-minus-similar gain, 95% seller interval |
|---|---:|---:|---:|---:|---:|---:|
| DeepSeek | 148 | 170 | 168 | 169 | +22 | +8.0 pp (+0.5 to +15.4) |
| Qwen | 157 | 174 | 168 | 169 | +17 | +4.5 pp (−3.0 to +11.9) |
| Kimi | 155 | 173 | 170 | 172 | +18 | +3.5 pp (−4.0 to +11.4) |

Ten had the highest observed own-history accuracy for all three models on this group. The similar-seller histories also improved predictions. Intervals in the table are pointwise; each model's JSON also reports intervals adjusted for three length contrasts. Only 67 of the 978 sellers supported twenty examples for every target, so the primary evaluation retains five.

[DeepSeek](runs/format-repair/history-length/results/direct/deepseek/67-sellers/results.json) · [Qwen](runs/format-repair/history-length/results/direct/qwen/67-sellers/results.json) · [Kimi](runs/format-repair/history-length/results/direct/kimi/67-sellers/results.json) · [Eligibility counts](runs/expanded/history_availability.json) · [Frozen length protocol](runs/format-repair/history-length/plan.json)

[All verified panels and later updates](RESULTS.md) · [Reproducible releases](https://github.com/aryk555/EbayBench/releases) · [Research assessment and track fit](docs/research-brief.md)
