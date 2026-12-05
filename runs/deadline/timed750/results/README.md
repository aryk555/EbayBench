# EbayBench · Sealed checkpoint

With five decisions from the real seller, **gpt-6.2-astra matched 74.1% of actions**. The real seller’s examples changed accuracy by **+11.5 pp (+0.7 to +22.6)** against a similar seller and by **+41.0 pp (+29.5 to +52.1)** against no history.

The comparison uses 139 distinct offers from 76 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval supports a positive seller-specific gain. Its lower bound is below or equal to the three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| gpt-6.2-astra | none | 46/139 | 33.1% | 66.9 pp | 27/112 | 1/7 | 18/20 | 3.0% (18) |
| gpt-6.2-astra | matched5 | 87/139 | 62.6% | 37.4 pp | 78/112 | 0/7 | 9/20 | 6.3% (9) |
| gpt-6.2-astra | own5 | 103/139 | 74.1% | 25.9 pp | 88/112 | 1/7 | 14/20 | 0.8% (14) |
| gpt-5.6-luna | none | 30/139 | 21.6% | 78.4 pp | 9/112 | 2/7 | 19/20 | 3.8% (19) |
| gpt-5.6-luna | matched5 | 86/139 | 61.9% | 38.1 pp | 78/112 | 1/7 | 7/20 | 6.3% (7) |
| gpt-5.6-luna | own5 | 102/139 | 73.4% | 26.6 pp | 89/112 | 2/7 | 11/20 | 2.7% (11) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 24/139 | 17.3% | 82.7 pp | 7/112 | 0/7 | 17/20 | 7.1% (17) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 81/139 | 58.3% | 41.7 pp | 69/112 | 0/7 | 12/20 | 7.8% (12) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 91/139 | 65.5% | 34.5 pp | 77/112 | 1/7 | 13/20 | 2.4% (13) |
| Qwen/Qwen3.8-2.4T-A95B | none | 21/139 | 15.1% | 84.9 pp | 0/112 | 1/7 | 20/20 | 6.3% (20) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 82/139 | 59.0% | 41.0 pp | 74/112 | 1/7 | 7/20 | 6.3% (7) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 99/139 | 71.2% | 28.8 pp | 89/112 | 1/7 | 9/20 | 0.0% (9) |
| moonshotai/Kimi-K3.1-Pro | none | 31/139 | 22.3% | 77.7 pp | 11/112 | 1/7 | 19/20 | 2.7% (19) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 85/139 | 61.2% | 38.8 pp | 76/112 | 0/7 | 9/20 | 6.3% (9) |
| moonshotai/Kimi-K3.1-Pro | own5 | 96/139 | 69.1% | 30.9 pp | 83/112 | 1/7 | 12/20 | 3.1% (12) |

The sellers accepted 112 offers, declined 7 and countered 20. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| gpt-6.2-astra | own5 − matched5 | +11.5 pp (+0.7 to +22.6) | 30 | 14 |
| gpt-6.2-astra | own5 − none | +41.0 pp (+29.5 to +52.1) | 64 | 7 |
| gpt-5.6-luna | own5 − matched5 | +11.5 pp (+0.0 to +22.8) | 31 | 15 |
| gpt-5.6-luna | own5 − none | +51.8 pp (+39.1 to +63.3) | 83 | 11 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +7.2 pp (-3.7 to +17.8) | 28 | 18 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +48.2 pp (+37.7 to +58.1) | 74 | 7 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +12.2 pp (+1.4 to +23.4) | 33 | 16 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +56.1 pp (+43.5 to +67.9) | 89 | 11 |
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +7.9 pp (-3.1 to +19.2) | 29 | 18 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +46.8 pp (+35.4 to +57.4) | 73 | 8 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

| First model | Second model | Advantage in real-minus-similar gain at 5 | Familywise 95% interval |
|---|---|---:|---:|
| gpt-6.2-astra | gpt-5.6-luna | +0.0 pp (-7.0 to +7.2) | -9.8 to +10.4 pp |
| gpt-6.2-astra | deepseek-ai/DeepSeek-V4.1-Flash-1017 | +4.3 pp (-4.1 to +13.1) | -7.8 to +17.5 pp |
| gpt-6.2-astra | Qwen/Qwen3.8-2.4T-A95B | -0.7 pp (-7.9 to +6.6) | -10.9 to +9.7 pp |
| gpt-6.2-astra | moonshotai/Kimi-K3.1-Pro | +3.6 pp (-1.4 to +8.8) | -3.2 to +11.5 pp |
| gpt-5.6-luna | deepseek-ai/DeepSeek-V4.1-Flash-1017 | +4.3 pp (-3.5 to +12.3) | -6.6 to +16.1 pp |
| gpt-5.6-luna | Qwen/Qwen3.8-2.4T-A95B | -0.7 pp (-7.1 to +5.8) | -9.7 to +8.6 pp |
| gpt-5.6-luna | moonshotai/Kimi-K3.1-Pro | +3.6 pp (-3.6 to +10.9) | -6.9 to +14.0 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | Qwen/Qwen3.8-2.4T-A95B | -5.0 pp (-12.8 to +2.2) | -16.3 to +5.1 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | moonshotai/Kimi-K3.1-Pro | -0.7 pp (-8.5 to +7.1) | -12.1 to +10.3 pp |
| Qwen/Qwen3.8-2.4T-A95B | moonshotai/Kimi-K3.1-Pro | +4.3 pp (-3.1 to +12.1) | -6.2 to +15.3 pp |

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| gpt-6.2-astra | 5 | 6 | 2.5% | 6.8% | 3.6% |
| gpt-5.6-luna | 5 | 3 | 6.3% | 8.7% | 6.3% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 4 | 2.3% | 7.7% | 6.9% |
| Qwen/Qwen3.8-2.4T-A95B | 5 | 2 | 1.9% | 2.1% | 2.1% |
| moonshotai/Kimi-K3.1-Pro | 5 | 5 | 5.0% | 8.7% | 2.2% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 178f42a4c28e80bd70.** A buyer offered $25.00 on a $148.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $55.00 on $89.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $45.00 on $89.99. The seller chose counter at $80.00. gpt-6.2-astra predicted decline with the real history, counter at $135.00 with the similar history and decline with none. The actual reply was decline.

**History misled · 0a8a94ac4a0412d946.** A buyer offered $9.00 on a $12.00 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $8.00 on $10.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $19.99. The seller chose accept. gpt-6.2-astra predicted counter at $10.00 with the real history, accept with the similar history and counter at $10.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 53 comparison sellers. The most reused donor supplies 7 targets.
Removing all test sellers exposed to one donor at a time gave gpt-6.2-astra real-minus-similar gains from +7.1 to +12.0 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| gpt-6.2-astra | none | 139/139 | not disclosed 139 | None |
| gpt-6.2-astra | matched5 | 139/139 | not disclosed 139 | None |
| gpt-6.2-astra | own5 | 139/139 | not disclosed 139 | None |
| gpt-5.6-luna | none | 139/139 | not disclosed 139 | None |
| gpt-5.6-luna | matched5 | 139/139 | not disclosed 139 | None |
| gpt-5.6-luna | own5 | 139/139 | not disclosed 139 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 139/139 | stop 139 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 139/139 | stop 139 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 139/139 | stop 139 | None |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 139/139 | stop 139 | None |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 139/139 | stop 139 | None |
| Qwen/Qwen3.8-2.4T-A95B | none | 139/139 | stop 139 | None |
| moonshotai/Kimi-K3.1-Pro | matched5 | 139/139 | stop 139 | None |
| moonshotai/Kimi-K3.1-Pro | own5 | 139/139 | stop 139 | None |
| moonshotai/Kimi-K3.1-Pro | none | 139/139 | stop 139 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra | own5_minus_matched5 | 139 | 76 | 103 | 87 | +11.5 pp | +0.7 to +22.6 |
| gpt-6.2-astra | own5_minus_none | 139 | 76 | 103 | 46 | +41.0 pp | +29.5 to +52.1 |
| gpt-5.6-luna | own5_minus_matched5 | 139 | 76 | 102 | 86 | +11.5 pp | +0.0 to +22.8 |
| gpt-5.6-luna | own5_minus_none | 139 | 76 | 102 | 30 | +51.8 pp | +39.1 to +63.3 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 139 | 76 | 91 | 81 | +7.2 pp | -3.7 to +17.8 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 139 | 76 | 91 | 24 | +48.2 pp | +37.7 to +58.1 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 139 | 76 | 99 | 82 | +12.2 pp | +1.4 to +23.4 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 139 | 76 | 99 | 21 | +56.1 pp | +43.5 to +67.9 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 139 | 76 | 96 | 85 | +7.9 pp | -3.1 to +19.2 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 139 | 76 | 96 | 31 | +46.8 pp | +35.4 to +57.4 |
