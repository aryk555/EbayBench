# EbayBench · Sealed checkpoint

With five decisions from the real seller, **deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 60.9% of actions**. The real seller’s examples changed accuracy by **+13.3 pp (+6.7 to +20.0)** against a similar seller and by **+53.3 pp (+45.2 to +61.2)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 26/345 | 7.5% | 92.5 pp | 5/264 | 0/20 | 21/61 | 0.0% (21) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 164/345 | 47.5% | 52.5 pp | 161/264 | 1/20 | 2/61 | 6.9% (2) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 210/345 | 60.9% | 39.1 pp | 197/264 | 1/20 | 12/61 | 0.0% (12) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +13.3 pp (+6.7 to +20.0) | 75 | 29 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +53.3 pp (+45.2 to +61.2) | 202 | 18 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted accept with the real history, counter at $15.00 with the similar history and invalid with none. The actual reply was accept.

**History misled · 087e5e5bf7faebc46f.** A buyer offered $22.00 on a $34.99 listing in Books.
In the real seller’s history, the nearest offer as a share of ask was $15.00 on $24.99. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $12.00 on $25.00. The seller chose accept. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted invalid with the real history, accept with the similar history and invalid with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave deepseek-ai/DeepSeek-V4.1-Flash-1017 real-minus-similar gains from +10.7 to +14.8 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 215/345 | length 130, stop 215 | length 130 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 107/345 | length 238, stop 107 | length 238 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 240/345 | length 106, stop 239 | length 105 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 170 | 90 | 150 | 139 | +6.5 pp | +0.6 to +12.6 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 77 | 56 | 67 | 15 | +67.5 pp | +50.7 to +83.1 |
