# EbayBench · Sealed checkpoint

With five decisions from the real seller, **Qwen/Qwen3.8-2.4T-A95B matched 75.1% of actions**. The real seller’s examples changed accuracy by **+19.1 pp (+12.2 to +26.1)** against a similar seller and by **+55.9 pp (+47.2 to +64.3)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | none | 66/345 | 19.1% | 80.9 pp | 3/264 | 4/20 | 59/61 | 6.6% (59) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 193/345 | 55.9% | 44.1 pp | 165/264 | 2/20 | 26/61 | 5.2% (26) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 259/345 | 75.1% | 24.9 pp | 220/264 | 5/20 | 34/61 | 5.2% (34) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +19.1 pp (+12.2 to +26.1) | 98 | 32 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +55.9 pp (+47.2 to +64.3) | 219 | 26 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | 5 | 14 | 6.3% | 3.6% | 6.7% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. Qwen/Qwen3.8-2.4T-A95B predicted accept with the real history, counter at $15.00 with the similar history and counter at $15.00 with none. The actual reply was accept.

**History misled · 0a8a94ac4a0412d946.** A buyer offered $9.00 on a $12.00 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $8.00 on $10.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $19.99. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted counter at $11.00 with the real history, accept with the similar history and counter at $10.50 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave Qwen/Qwen3.8-2.4T-A95B real-minus-similar gains from +17.3 to +20.7 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 345/345 | stop 345 | None |
| Qwen/Qwen3.8-2.4T-A95B | none | 345/345 | stop 345 | None |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 345/345 | stop 345 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 345 | 115 | 259 | 193 | +19.1 pp | +12.2 to +26.1 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 345 | 115 | 259 | 66 | +55.9 pp | +47.2 to +64.3 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
