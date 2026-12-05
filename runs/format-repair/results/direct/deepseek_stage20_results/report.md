# EbayBench · Sealed checkpoint

With five decisions from the real seller, **deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 78.3% of actions**. The real seller’s examples changed accuracy by **+23.3 pp (+8.3 to +38.3)** against a similar seller and by **+61.7 pp (+45.0 to +75.0)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 10/60 | 16.7% | 83.3 pp | 5/49 | 0/3 | 5/8 | 8.3% (5) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 33/60 | 55.0% | 45.0 pp | 28/49 | 0/3 | 5/8 | 11.2% (5) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 47/60 | 78.3% | 21.7 pp | 40/49 | 1/3 | 6/8 | 6.3% (6) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +23.3 pp (+8.3 to +38.3) | 17 | 3 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +61.7 pp (+45.0 to +75.0) | 39 | 2 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 1 | 6.3% | 11.2% | 6.3% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 178f42a4c28e80bd70.** A buyer offered $25.00 on a $148.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $55.00 on $89.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $45.00 on $89.99. The seller chose counter at $80.00. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted decline with the real history, counter at $130.00 with the similar history and counter at $120.00 with none. The actual reply was decline.

**History misled · 1b64e324e846963987.** A buyer offered $80.00 on a $99.95 listing in Coins & Paper Money.
In the real seller’s history, the nearest offer as a share of ask was $72.00 on $89.95. The seller chose decline. In the similar seller’s history, the nearest offer as a share of ask was $75.00 on $89.99. The seller chose counter at $86.00. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted accept with the real history, counter at $90.00 with the similar history and counter at $90.00 with none. The actual reply was counter at $90.00.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave deepseek-ai/DeepSeek-V4.1-Flash-1017 real-minus-similar gains from +18.5 to +26.3 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 60/60 | stop 60 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 60/60 | stop 60 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 60/60 | stop 60 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 60 | 20 | 47 | 33 | +23.3 pp | +8.3 to +38.3 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 60 | 20 | 47 | 10 | +61.7 pp | +45.0 to +75.0 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
