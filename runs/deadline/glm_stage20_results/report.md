# EbayBench · Sealed checkpoint

With five decisions from the real seller, **zai-org/GLM-5.3-Flash matched 71.7% of actions**. The real seller’s examples changed accuracy by **+18.3 pp (-1.7 to +38.3)** against a similar seller and by **+46.7 pp (+26.7 to +65.0)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | none | 15/60 | 25.0% | 75.0 pp | 8/49 | 1/3 | 6/8 | 3.1% (6) |
| zai-org/GLM-5.3-Flash | matched5 | 32/60 | 53.3% | 46.7 pp | 29/49 | 0/3 | 3/8 | 8.7% (3) |
| zai-org/GLM-5.3-Flash | own5 | 43/60 | 71.7% | 28.3 pp | 40/49 | 0/3 | 3/8 | 0.0% (3) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| zai-org/GLM-5.3-Flash | own5 − matched5 | +18.3 pp (-1.7 to +38.3) | 18 | 7 |
| zai-org/GLM-5.3-Flash | own5 − none | +46.7 pp (+26.7 to +65.0) | 32 | 4 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | 5 | 1 | 6.3% | 8.7% | 6.3% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 2fb2450b6e46552fb2.** A buyer offered $15.00 on a $25.00 listing in Sporting Goods.
In the real seller’s history, the nearest offer as a share of ask was $22.00 on $35.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $25.00 on $34.22. The seller chose counter at $34.00. zai-org/GLM-5.3-Flash predicted accept with the real history, counter at $25.00 with the similar history and counter at $20.00 with none. The actual reply was accept.

**History misled · 607af9935cbb4876ee.** A buyer offered $120.00 on a $139.95 listing in Coins & Paper Money.
In the real seller’s history, the nearest offer as a share of ask was $155.00 on $179.95. The seller chose counter at $165.00. In the similar seller’s history, the nearest offer as a share of ask was $186.00 on $225.00. The seller chose accept. zai-org/GLM-5.3-Flash predicted counter at $130.00 with the real history, accept with the similar history and counter at $129.95 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave zai-org/GLM-5.3-Flash real-minus-similar gains from +14.0 to +24.1 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| zai-org/GLM-5.3-Flash | none | 58/60 | length 2, stop 58 | length 2 |
| zai-org/GLM-5.3-Flash | matched5 | 54/60 | length 6, stop 54 | length 6 |
| zai-org/GLM-5.3-Flash | own5 | 52/60 | length 7, stop 53 | length 7, stop 1 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| zai-org/GLM-5.3-Flash | own5_minus_matched5 | 48 | 20 | 40 | 29 | +22.9 pp | +2.3 to +43.1 |
| zai-org/GLM-5.3-Flash | own5_minus_none | 50 | 20 | 42 | 13 | +58.0 pp | +37.7 to +76.5 |
