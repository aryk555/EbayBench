# EbayBench · Sealed checkpoint

With five decisions from the real seller, **zai-org/GLM-5.3-Flash matched 76.7% of actions**. The real seller’s examples changed accuracy by **+18.3 pp (-1.7 to +38.3)** against a similar seller and by **+56.7 pp (+38.3 to +71.7)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | none | 12/60 | 20.0% | 80.0 pp | 6/49 | 1/3 | 5/8 | 0.1% (5) |
| zai-org/GLM-5.3-Flash | matched5 | 35/60 | 58.3% | 41.7 pp | 31/49 | 1/3 | 3/8 | 8.8% (3) |
| zai-org/GLM-5.3-Flash | own5 | 46/60 | 76.7% | 23.3 pp | 41/49 | 1/3 | 4/8 | 2.5% (4) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| zai-org/GLM-5.3-Flash | own5 − matched5 | +18.3 pp (-1.7 to +38.3) | 19 | 8 |
| zai-org/GLM-5.3-Flash | own5 − none | +56.7 pp (+38.3 to +71.7) | 35 | 1 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | 5 | 1 | 6.3% | 8.8% | 6.3% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 178f42a4c28e80bd70.** A buyer offered $25.00 on a $148.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $55.00 on $89.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $45.00 on $89.99. The seller chose counter at $80.00. zai-org/GLM-5.3-Flash predicted decline with the real history, counter at $135.00 with the similar history and decline with none. The actual reply was decline.

**History misled · 01a9b6e92ae8e797dd.** A buyer offered $15.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $16.00 on $32.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $18.50 on $30.00. The seller chose accept. zai-org/GLM-5.3-Flash predicted accept with the real history, decline with the similar history and counter at $24.00 with none. The actual reply was decline.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave zai-org/GLM-5.3-Flash real-minus-similar gains from +11.8 to +22.8 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| zai-org/GLM-5.3-Flash | none | 58/60 | length 2, stop 58 | length 2 |
| zai-org/GLM-5.3-Flash | matched5 | 59/60 | length 1, stop 59 | length 1 |
| zai-org/GLM-5.3-Flash | own5 | 58/60 | length 1, stop 59 | length 1, stop 1 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| zai-org/GLM-5.3-Flash | own5_minus_matched5 | 57 | 20 | 46 | 34 | +21.1 pp | +1.9 to +40.0 |
| zai-org/GLM-5.3-Flash | own5_minus_none | 56 | 20 | 45 | 12 | +58.9 pp | +42.3 to +73.7 |

## Corrected serving configuration

Development-qualified Modal setting: direct32768, 32,768 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
