# EbayBench · Sealed checkpoint

With five decisions from the real seller, **gpt-6.2-astra matched 76.8% of actions**. The real seller’s examples changed accuracy by **+15.7 pp (+8.7 to +22.6)** against a similar seller and by **+38.8 pp (+31.3 to +46.4)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| gpt-6.2-astra | none | 131/345 | 38.0% | 62.0 pp | 74/264 | 4/20 | 53/61 | 5.7% (53) |
| gpt-6.2-astra | matched5 | 211/345 | 61.2% | 38.8 pp | 184/264 | 2/20 | 25/61 | 7.5% (25) |
| gpt-6.2-astra | own5 | 265/345 | 76.8% | 23.2 pp | 222/264 | 3/20 | 40/61 | 5.0% (40) |
| gpt-5.6-luna | none | 85/345 | 24.6% | 75.4 pp | 22/264 | 5/20 | 58/61 | 5.6% (58) |
| gpt-5.6-luna | matched5 | 209/345 | 60.6% | 39.4 pp | 181/264 | 4/20 | 24/61 | 6.9% (24) |
| gpt-5.6-luna | own5 | 265/345 | 76.8% | 23.2 pp | 223/264 | 7/20 | 35/61 | 5.9% (35) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 26/345 | 7.5% | 92.5 pp | 5/264 | 0/20 | 21/61 | 0.0% (21) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 164/345 | 47.5% | 52.5 pp | 161/264 | 1/20 | 2/61 | 6.9% (2) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 210/345 | 60.9% | 39.1 pp | 197/264 | 1/20 | 12/61 | 0.0% (12) |
| Qwen/Qwen3.8-2.4T-A95B | none | 21/345 | 6.1% | 93.9 pp | 2/264 | 2/20 | 17/61 | 2.8% (17) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 155/345 | 44.9% | 55.1 pp | 152/264 | 2/20 | 1/61 | 6.3% (1) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 199/345 | 57.7% | 42.3 pp | 189/264 | 3/20 | 7/61 | 0.0% (7) |
| moonshotai/Kimi-K3.1-Pro | none | 65/345 | 18.8% | 81.2 pp | 19/264 | 3/20 | 43/61 | 4.1% (43) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 175/345 | 50.7% | 49.3 pp | 167/264 | 4/20 | 4/61 | 3.2% (4) |
| moonshotai/Kimi-K3.1-Pro | own5 | 212/345 | 61.4% | 38.6 pp | 195/264 | 3/20 | 14/61 | 0.0% (14) |
| zai-org/GLM-5.3-Flash | none | 84/345 | 24.3% | 75.7 pp | 29/264 | 1/20 | 54/61 | 5.6% (54) |
| zai-org/GLM-5.3-Flash | matched5 | 187/345 | 54.2% | 45.8 pp | 166/264 | 2/20 | 19/61 | 6.7% (19) |
| zai-org/GLM-5.3-Flash | own5 | 238/345 | 69.0% | 31.0 pp | 206/264 | 4/20 | 28/61 | 3.2% (28) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| gpt-6.2-astra | own5 − matched5 | +15.7 pp (+8.7 to +22.6) | 81 | 27 |
| gpt-6.2-astra | own5 − none | +38.8 pp (+31.3 to +46.4) | 155 | 21 |
| gpt-5.6-luna | own5 − matched5 | +16.2 pp (+9.3 to +23.2) | 86 | 30 |
| gpt-5.6-luna | own5 − none | +52.2 pp (+43.5 to +60.3) | 208 | 28 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +13.3 pp (+6.7 to +20.0) | 75 | 29 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +53.3 pp (+45.2 to +61.2) | 202 | 18 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +12.8 pp (+5.8 to +19.7) | 80 | 36 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +51.6 pp (+44.1 to +58.8) | 193 | 15 |
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +10.7 pp (+3.5 to +18.0) | 75 | 38 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +42.6 pp (+34.2 to +50.7) | 182 | 35 |
| zai-org/GLM-5.3-Flash | own5 − matched5 | +14.8 pp (+7.2 to +22.3) | 90 | 39 |
| zai-org/GLM-5.3-Flash | own5 − none | +44.6 pp (+36.2 to +53.0) | 184 | 30 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

| First model | Second model | Advantage in real-minus-similar gain at 5 | Familywise 95% interval |
|---|---|---:|---:|
| gpt-6.2-astra | gpt-5.6-luna | -0.6 pp (-5.2 to +4.1) | -7.5 to +6.4 pp |
| gpt-6.2-astra | deepseek-ai/DeepSeek-V4.1-Flash-1017 | +2.3 pp (-2.6 to +7.2) | -4.9 to +9.9 pp |
| gpt-6.2-astra | Qwen/Qwen3.8-2.4T-A95B | +2.9 pp (-2.0 to +8.1) | -4.6 to +10.7 pp |
| gpt-6.2-astra | moonshotai/Kimi-K3.1-Pro | +4.9 pp (+0.3 to +9.6) | -1.7 to +12.2 pp |
| gpt-6.2-astra | zai-org/GLM-5.3-Flash | +0.9 pp (-3.8 to +5.5) | -6.1 to +7.7 pp |
| gpt-5.6-luna | deepseek-ai/DeepSeek-V4.1-Flash-1017 | +2.9 pp (-2.6 to +8.4) | -5.2 to +11.3 pp |
| gpt-5.6-luna | Qwen/Qwen3.8-2.4T-A95B | +3.5 pp (-2.0 to +9.0) | -4.6 to +11.9 pp |
| gpt-5.6-luna | moonshotai/Kimi-K3.1-Pro | +5.5 pp (+0.3 to +10.7) | -2.0 to +13.3 pp |
| gpt-5.6-luna | zai-org/GLM-5.3-Flash | +1.4 pp (-3.5 to +6.4) | -6.1 to +9.0 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | Qwen/Qwen3.8-2.4T-A95B | +0.6 pp (-2.9 to +4.1) | -4.6 to +5.8 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | moonshotai/Kimi-K3.1-Pro | +2.6 pp (-1.2 to +6.7) | -2.9 to +8.7 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | zai-org/GLM-5.3-Flash | -1.4 pp (-7.0 to +3.8) | -9.6 to +6.7 pp |
| Qwen/Qwen3.8-2.4T-A95B | moonshotai/Kimi-K3.1-Pro | +2.0 pp (-1.7 to +5.8) | -3.8 to +7.5 pp |
| Qwen/Qwen3.8-2.4T-A95B | zai-org/GLM-5.3-Flash | -2.0 pp (-7.0 to +3.2) | -9.9 to +5.5 pp |
| moonshotai/Kimi-K3.1-Pro | zai-org/GLM-5.3-Flash | -4.1 pp (-9.3 to +0.9) | -11.6 to +3.2 pp |

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| gpt-6.2-astra | 5 | 18 | 5.0% | 8.2% | 5.4% |
| gpt-5.6-luna | 5 | 15 | 6.9% | 7.5% | 5.8% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 0 | — | — | — |
| Qwen/Qwen3.8-2.4T-A95B | 5 | 0 | — | — | — |
| moonshotai/Kimi-K3.1-Pro | 5 | 1 | 0.0% | 0.0% | 0.0% |
| zai-org/GLM-5.3-Flash | 5 | 7 | 6.7% | 8.7% | 6.1% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. gpt-6.2-astra predicted accept with the real history, counter at $15.00 with the similar history and counter at $15.00 with none. The actual reply was accept.

**History misled · 0a8a94ac4a0412d946.** A buyer offered $9.00 on a $12.00 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $8.00 on $10.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $19.99. The seller chose accept. gpt-6.2-astra predicted counter at $10.00 with the real history, accept with the similar history and counter at $10.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave gpt-6.2-astra real-minus-similar gains from +13.6 to +17.4 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| gpt-6.2-astra | none | 345/345 | not disclosed 345 | None |
| gpt-6.2-astra | matched5 | 345/345 | not disclosed 345 | None |
| gpt-6.2-astra | own5 | 345/345 | not disclosed 345 | None |
| gpt-5.6-luna | none | 345/345 | not disclosed 345 | None |
| gpt-5.6-luna | matched5 | 345/345 | not disclosed 345 | None |
| gpt-5.6-luna | own5 | 345/345 | not disclosed 345 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 215/345 | length 130, stop 215 | length 130 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 107/345 | length 238, stop 107 | length 238 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 240/345 | length 106, stop 239 | length 105 |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 197/345 | length 148, stop 197 | length 148 |
| Qwen/Qwen3.8-2.4T-A95B | none | 135/345 | length 210, stop 135 | length 210 |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 226/345 | length 120, stop 225 | length 119 |
| moonshotai/Kimi-K3.1-Pro | matched5 | 237/345 | length 110, stop 235 | length 108 |
| moonshotai/Kimi-K3.1-Pro | none | 249/345 | length 97, stop 248 | length 96 |
| moonshotai/Kimi-K3.1-Pro | own5 | 250/345 | length 95, stop 250 | length 95 |
| zai-org/GLM-5.3-Flash | matched5 | 298/345 | length 46, stop 299 | length 46, stop 1 |
| zai-org/GLM-5.3-Flash | none | 313/345 | length 32, stop 313 | length 32 |
| zai-org/GLM-5.3-Flash | own5 | 308/345 | length 30, stop 315 | length 30, stop 7 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra | own5_minus_matched5 | 345 | 115 | 265 | 211 | +15.7 pp | +8.7 to +22.6 |
| gpt-6.2-astra | own5_minus_none | 345 | 115 | 265 | 131 | +38.8 pp | +31.3 to +46.4 |
| gpt-5.6-luna | own5_minus_matched5 | 345 | 115 | 265 | 209 | +16.2 pp | +9.3 to +23.2 |
| gpt-5.6-luna | own5_minus_none | 345 | 115 | 265 | 85 | +52.2 pp | +43.5 to +60.3 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 170 | 90 | 150 | 139 | +6.5 pp | +0.6 to +12.6 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 77 | 56 | 67 | 15 | +67.5 pp | +50.7 to +83.1 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 147 | 84 | 132 | 122 | +6.8 pp | +0.7 to +13.2 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 100 | 67 | 88 | 12 | +76.0 pp | +63.6 to +86.9 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 186 | 94 | 162 | 144 | +9.7 pp | +3.6 to +16.0 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 185 | 94 | 156 | 43 | +61.1 pp | +50.6 to +70.8 |
| zai-org/GLM-5.3-Flash | own5_minus_matched5 | 268 | 111 | 209 | 167 | +15.7 pp | +8.4 to +23.0 |
| zai-org/GLM-5.3-Flash | own5_minus_none | 278 | 113 | 214 | 71 | +51.4 pp | +42.5 to +60.1 |
