# EbayBench · Sealed checkpoint

With five decisions from the real seller, **deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 69.8% of actions**. The real seller’s examples changed accuracy by **+11.6 pp (+9.2 to +14.0)** against a similar seller and by **+43.1 pp (+40.5 to +45.8)** against no history.

The comparison uses 2,934 distinct offers from 978 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 782/2934 | 26.7% | 73.3 pp | 163/2133 | 14/140 | 605/661 | 6.7% (605) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 1707/2934 | 58.2% | 41.8 pp | 1409/2133 | 25/140 | 273/661 | 5.9% (273) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 2047/2934 | 69.8% | 30.2 pp | 1567/2133 | 34/140 | 446/661 | 4.3% (446) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched20 | 151/201 | 75.1% | 24.9 pp | 138/151 | 1/7 | 12/43 | 7.6% (12) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20 | 168/201 | 83.6% | 16.4 pp | 135/151 | 2/7 | 31/43 | 4.4% (31) |

The sellers accepted 2133 offers, declined 140 and countered 661. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +11.6 pp (+9.2 to +14.0) | 711 | 371 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +43.1 pp (+40.5 to +45.8) | 1470 | 205 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20 − matched20 | +8.5 pp (+2.0 to +15.4) | 34 | 17 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20 − none | +56.2 pp (+45.3 to +66.2) | 127 | 14 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20 − own5 | +10.0 pp (+4.0 to +16.4) | 30 | 10 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched20 − matched5 | +9.5 pp (+4.5 to +14.9) | 22 | 3 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | change in seller specific gain 20 − 5 | +0.5 pp (-8.0 to +9.0) | — | — |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 192 | 4.6% | 5.6% | 6.1% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 20 | 6 | 11.4% | 7.8% | 6.7% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 0013e5c0ca4d255cbe.** A buyer offered $30.00 on a $65.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $45.00 on $95.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $20.00 on $35.00. The seller chose accept. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted accept with the real history, decline with the similar history and counter at $55.00 with none. The actual reply was accept.

**History misled · 00a10dd0f199f14a12.** A buyer offered $113.00 on a $148.00 listing in Clothing, Shoes & Accessories.
In the real seller’s history, the nearest offer as a share of ask was $140.00 on $170.00. The seller chose counter at $155.00. In the similar seller’s history, the nearest offer as a share of ask was $119.99 on $159.99. The seller chose accept. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted counter at $138.00 with the real history, accept with the similar history and counter at $135.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 596 comparison sellers. The most reused donor supplies 33 targets.
Removing all test sellers exposed to one donor at a time gave deepseek-ai/DeepSeek-V4.1-Flash-1017 real-minus-similar gains from +11.3 to +11.9 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 2934/2934 | stop 2934 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 2934/2934 | stop 2934 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 2934/2934 | stop 2934 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20 | 201/201 | stop 201 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched20 | 201/201 | stop 201 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 2934 | 978 | 2047 | 1707 | +11.6 pp | +9.2 to +14.0 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 2934 | 978 | 2047 | 782 | +43.1 pp | +40.5 to +45.8 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20_minus_matched20 | 201 | 67 | 168 | 151 | +8.5 pp | +2.0 to +15.4 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own20_minus_none | 201 | 67 | 168 | 55 | +56.2 pp | +45.3 to +66.2 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
