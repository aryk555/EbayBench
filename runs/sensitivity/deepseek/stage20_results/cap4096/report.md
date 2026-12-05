# EbayBench · Sealed checkpoint

With five decisions from the real seller, **deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 73.3% of actions**. The real seller’s examples changed accuracy by **+18.3 pp (+0.0 to +36.7)** against a similar seller and by **+56.7 pp (+40.0 to +71.7)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 10/60 | 16.7% | 83.3 pp | 2/49 | 1/3 | 7/8 | 0.0% (7) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 33/60 | 55.0% | 45.0 pp | 31/49 | 1/3 | 1/8 | 6.3% (1) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 44/60 | 73.3% | 26.7 pp | 39/49 | 1/3 | 4/8 | 0.0% (4) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +18.3 pp (+0.0 to +36.7) | 18 | 7 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +56.7 pp (+40.0 to +71.7) | 37 | 3 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 178f42a4c28e80bd70.** A buyer offered $25.00 on a $148.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $55.00 on $89.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $45.00 on $89.99. The seller chose counter at $80.00. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted decline with the real history, invalid with the similar history and decline with none. The actual reply was decline.

**History misled · 01a9b6e92ae8e797dd.** A buyer offered $15.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $16.00 on $32.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $18.50 on $30.00. The seller chose accept. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted invalid with the real history, decline with the similar history and counter at $25.00 with none. The actual reply was decline.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave deepseek-ai/DeepSeek-V4.1-Flash-1017 real-minus-similar gains from +13.0 to +22.2 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.
