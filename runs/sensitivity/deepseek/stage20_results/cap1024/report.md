# EbayBench · Sealed checkpoint

With five decisions from the real seller, **deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 63.3% of actions**. The real seller’s examples changed accuracy by **+13.3 pp (-5.0 to +31.7)** against a similar seller and by **+55.0 pp (+36.7 to +71.7)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 5/60 | 8.3% | 91.7 pp | 2/49 | 0/3 | 3/8 | 0.0% (3) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 30/60 | 50.0% | 50.0 pp | 29/49 | 0/3 | 1/8 | 6.3% (1) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 38/60 | 63.3% | 36.7 pp | 36/49 | 0/3 | 2/8 | 0.0% (2) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +13.3 pp (-5.0 to +31.7) | 15 | 7 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +55.0 pp (+36.7 to +71.7) | 35 | 2 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 2fbf3543c5360521e7.** A buyer offered $15.00 on a $19.99 listing in Entertainment Memorabilia.
In the real seller’s history, the nearest offer as a share of ask was $22.00 on $29.99. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $20.00. The seller chose counter at $18.50. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted accept with the real history, counter at $18.50 with the similar history and invalid with none. The actual reply was accept.

**History misled · 087e5e5bf7faebc46f.** A buyer offered $22.00 on a $34.99 listing in Books.
In the real seller’s history, the nearest offer as a share of ask was $15.00 on $24.99. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $12.00 on $25.00. The seller chose accept. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted invalid with the real history, accept with the similar history and invalid with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave deepseek-ai/DeepSeek-V4.1-Flash-1017 real-minus-similar gains from +9.3 to +18.5 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.
