# EbayBench · Sealed checkpoint

With five decisions from the real seller, **zai-org/GLM-5.3-Flash matched 69.0% of actions**. The real seller’s examples changed accuracy by **+14.8 pp (+7.2 to +22.3)** against a similar seller and by **+44.6 pp (+36.2 to +53.0)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | none | 84/345 | 24.3% | 75.7 pp | 29/264 | 1/20 | 54/61 | 5.6% (54) |
| zai-org/GLM-5.3-Flash | matched5 | 187/345 | 54.2% | 45.8 pp | 166/264 | 2/20 | 19/61 | 6.7% (19) |
| zai-org/GLM-5.3-Flash | own5 | 238/345 | 69.0% | 31.0 pp | 206/264 | 4/20 | 28/61 | 3.2% (28) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| zai-org/GLM-5.3-Flash | own5 − matched5 | +14.8 pp (+7.2 to +22.3) | 90 | 39 |
| zai-org/GLM-5.3-Flash | own5 − none | +44.6 pp (+36.2 to +53.0) | 184 | 30 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | 5 | 7 | 6.7% | 8.7% | 6.1% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. zai-org/GLM-5.3-Flash predicted accept with the real history, counter at $15.00 with the similar history and counter at $15.00 with none. The actual reply was accept.

**History misled · 0a8a94ac4a0412d946.** A buyer offered $9.00 on a $12.00 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $8.00 on $10.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $19.99. The seller chose accept. zai-org/GLM-5.3-Flash predicted counter at $10.00 with the real history, accept with the similar history and invalid with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave zai-org/GLM-5.3-Flash real-minus-similar gains from +12.7 to +16.2 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| zai-org/GLM-5.3-Flash | matched5 | 298/345 | length 46, stop 299 | length 46, stop 1 |
| zai-org/GLM-5.3-Flash | none | 313/345 | length 32, stop 313 | length 32 |
| zai-org/GLM-5.3-Flash | own5 | 308/345 | length 30, stop 315 | length 30, stop 7 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| zai-org/GLM-5.3-Flash | own5_minus_matched5 | 268 | 111 | 209 | 167 | +15.7 pp | +8.4 to +23.0 |
| zai-org/GLM-5.3-Flash | own5_minus_none | 278 | 113 | 214 | 71 | +51.4 pp | +42.5 to +60.1 |
