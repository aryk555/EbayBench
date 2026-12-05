# EbayBench · Sealed checkpoint

With five decisions from the real seller, **zai-org/GLM-5.3-Flash matched 74.5% of actions**. The real seller’s examples changed accuracy by **+17.4 pp (+10.7 to +24.1)** against a similar seller and by **+50.4 pp (+42.6 to +58.0)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | none | 83/345 | 24.1% | 75.9 pp | 25/264 | 4/20 | 54/61 | 5.7% (54) |
| zai-org/GLM-5.3-Flash | matched5 | 197/345 | 57.1% | 42.9 pp | 170/264 | 3/20 | 24/61 | 6.9% (24) |
| zai-org/GLM-5.3-Flash | own5 | 257/345 | 74.5% | 25.5 pp | 212/264 | 5/20 | 40/61 | 4.1% (40) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| zai-org/GLM-5.3-Flash | own5 − matched5 | +17.4 pp (+10.7 to +24.1) | 91 | 31 |
| zai-org/GLM-5.3-Flash | own5 − none | +50.4 pp (+42.6 to +58.0) | 193 | 19 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| zai-org/GLM-5.3-Flash | 5 | 17 | 4.0% | 6.1% | 5.0% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. zai-org/GLM-5.3-Flash predicted accept with the real history, counter at $15.00 with the similar history and counter at $15.00 with none. The actual reply was accept.

**History misled · 01a9b6e92ae8e797dd.** A buyer offered $15.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $16.00 on $32.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $18.50 on $30.00. The seller chose accept. zai-org/GLM-5.3-Flash predicted accept with the real history, decline with the similar history and counter at $24.00 with none. The actual reply was decline.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave zai-org/GLM-5.3-Flash real-minus-similar gains from +15.8 to +18.9 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| zai-org/GLM-5.3-Flash | matched5 | 340/345 | length 5, stop 340 | length 5 |
| zai-org/GLM-5.3-Flash | none | 335/345 | length 10, stop 335 | length 10 |
| zai-org/GLM-5.3-Flash | own5 | 342/345 | length 2, stop 343 | length 2, stop 1 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| zai-org/GLM-5.3-Flash | own5_minus_matched5 | 337 | 115 | 254 | 195 | +17.5 pp | +10.8 to +24.3 |
| zai-org/GLM-5.3-Flash | own5_minus_none | 332 | 115 | 251 | 83 | +50.6 pp | +42.9 to +58.3 |

## Corrected serving configuration

Development-qualified Modal setting: direct32768, 32,768 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
