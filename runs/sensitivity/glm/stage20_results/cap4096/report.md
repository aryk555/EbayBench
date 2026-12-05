# EbayBench · Sealed checkpoint

With five decisions from the real seller, **zai-org/GLM-5.3-Flash matched 73.3% of actions**. The real seller’s examples changed accuracy by **+16.7 pp (+0.0 to +33.3)** against a similar seller and by **+51.7 pp (+38.3 to +65.0)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | none | 13/60 | 21.7% | 78.3 pp | 7/49 | 1/3 | 5/8 | 0.1% (5) |
| zai-org/GLM-5.3-Flash | matched5 | 34/60 | 56.7% | 43.3 pp | 30/49 | 0/3 | 4/8 | 7.5% (4) |
| zai-org/GLM-5.3-Flash | own5 | 44/60 | 73.3% | 26.7 pp | 37/49 | 0/3 | 7/8 | 0.0% (7) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| zai-org/GLM-5.3-Flash | own5 − matched5 | +16.7 pp (+0.0 to +33.3) | 15 | 5 |
| zai-org/GLM-5.3-Flash | own5 − none | +51.7 pp (+38.3 to +65.0) | 33 | 2 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | 5 | 1 | 6.3% | 8.7% | 6.3% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 2fbf3543c5360521e7.** A buyer offered $15.00 on a $19.99 listing in Entertainment Memorabilia.
In the real seller’s history, the nearest offer as a share of ask was $22.00 on $29.99. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $20.00. The seller chose counter at $18.50. zai-org/GLM-5.3-Flash predicted accept with the real history, counter at $18.50 with the similar history and counter at $17.99 with none. The actual reply was accept.

**History misled · 1b64e324e846963987.** A buyer offered $80.00 on a $99.95 listing in Coins & Paper Money.
In the real seller’s history, the nearest offer as a share of ask was $72.00 on $89.95. The seller chose decline. In the similar seller’s history, the nearest offer as a share of ask was $75.00 on $89.99. The seller chose counter at $86.00. zai-org/GLM-5.3-Flash predicted decline with the real history, counter at $92.00 with the similar history and counter at $89.95 with none. The actual reply was counter at $90.00.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave zai-org/GLM-5.3-Flash real-minus-similar gains from +13.0 to +21.1 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.
