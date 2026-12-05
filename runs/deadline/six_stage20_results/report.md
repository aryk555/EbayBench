# EbayBench · Sealed checkpoint

With five decisions from the real seller, **gpt-6.2-astra matched 80.0% of actions**. The real seller’s examples changed accuracy by **+20.0 pp (+0.0 to +40.0)** against a similar seller and by **+51.7 pp (+33.3 to +68.3)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| gpt-6.2-astra | none | 17/60 | 28.3% | 71.7 pp | 10/49 | 1/3 | 6/8 | 0.0% (6) |
| gpt-6.2-astra | matched5 | 36/60 | 60.0% | 40.0 pp | 32/49 | 0/3 | 4/8 | 7.5% (4) |
| gpt-6.2-astra | own5 | 48/60 | 80.0% | 20.0 pp | 41/49 | 1/3 | 6/8 | 6.9% (6) |
| gpt-5.6-luna | none | 13/60 | 21.7% | 78.3 pp | 5/49 | 1/3 | 7/8 | 12.3% (7) |
| gpt-5.6-luna | matched5 | 36/60 | 60.0% | 40.0 pp | 32/49 | 1/3 | 3/8 | 8.7% (3) |
| gpt-5.6-luna | own5 | 50/60 | 83.3% | 16.7 pp | 44/49 | 2/3 | 4/8 | 3.1% (4) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 5/60 | 8.3% | 91.7 pp | 2/49 | 0/3 | 3/8 | 0.0% (3) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 30/60 | 50.0% | 50.0 pp | 29/49 | 0/3 | 1/8 | 6.3% (1) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 38/60 | 63.3% | 36.7 pp | 36/49 | 0/3 | 2/8 | 0.0% (2) |
| Qwen/Qwen3.8-2.4T-A95B | none | 3/60 | 5.0% | 95.0 pp | 0/49 | 1/3 | 2/8 | 3.1% (2) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 27/60 | 45.0% | 55.0 pp | 26/49 | 0/3 | 1/8 | 6.3% (1) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 36/60 | 60.0% | 40.0 pp | 34/49 | 1/3 | 1/8 | 0.0% (1) |
| moonshotai/Kimi-K3.1-Pro | none | 10/60 | 16.7% | 83.3 pp | 4/49 | 1/3 | 5/8 | 0.0% (5) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 33/60 | 55.0% | 45.0 pp | 31/49 | 1/3 | 1/8 | 6.3% (1) |
| moonshotai/Kimi-K3.1-Pro | own5 | 39/60 | 65.0% | 35.0 pp | 37/49 | 1/3 | 1/8 | 0.0% (1) |
| zai-org/GLM-5.3-Flash | none | 15/60 | 25.0% | 75.0 pp | 8/49 | 1/3 | 6/8 | 3.1% (6) |
| zai-org/GLM-5.3-Flash | matched5 | 32/60 | 53.3% | 46.7 pp | 29/49 | 0/3 | 3/8 | 8.7% (3) |
| zai-org/GLM-5.3-Flash | own5 | 43/60 | 71.7% | 28.3 pp | 40/49 | 0/3 | 3/8 | 0.0% (3) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| gpt-6.2-astra | own5 − matched5 | +20.0 pp (+0.0 to +40.0) | 18 | 6 |
| gpt-6.2-astra | own5 − none | +51.7 pp (+33.3 to +68.3) | 33 | 2 |
| gpt-5.6-luna | own5 − matched5 | +23.3 pp (+5.0 to +43.3) | 18 | 4 |
| gpt-5.6-luna | own5 − none | +61.7 pp (+40.0 to +80.0) | 41 | 4 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +13.3 pp (-5.0 to +31.7) | 15 | 7 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +55.0 pp (+36.7 to +71.7) | 35 | 2 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +15.0 pp (-3.3 to +33.3) | 16 | 7 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +55.0 pp (+40.0 to +68.3) | 35 | 2 |
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +10.0 pp (-10.0 to +30.0) | 15 | 9 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +48.3 pp (+31.7 to +63.3) | 33 | 4 |
| zai-org/GLM-5.3-Flash | own5 − matched5 | +18.3 pp (-1.7 to +38.3) | 18 | 7 |
| zai-org/GLM-5.3-Flash | own5 − none | +46.7 pp (+26.7 to +65.0) | 32 | 4 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

| First model | Second model | Advantage in real-minus-similar gain at 5 | Familywise 95% interval |
|---|---|---:|---:|
| gpt-6.2-astra | gpt-5.6-luna | -3.3 pp (-15.0 to +8.3) | -21.7 to +15.0 pp |
| gpt-6.2-astra | deepseek-ai/DeepSeek-V4.1-Flash-1017 | +6.7 pp (-3.3 to +16.7) | -8.3 to +20.0 pp |
| gpt-6.2-astra | Qwen/Qwen3.8-2.4T-A95B | +5.0 pp (-6.7 to +16.7) | -11.7 to +23.3 pp |
| gpt-6.2-astra | moonshotai/Kimi-K3.1-Pro | +10.0 pp (+3.3 to +16.7) | +1.7 to +20.0 pp |
| gpt-6.2-astra | zai-org/GLM-5.3-Flash | +1.7 pp (-8.3 to +11.7) | -13.3 to +16.7 pp |
| gpt-5.6-luna | deepseek-ai/DeepSeek-V4.1-Flash-1017 | +10.0 pp (-5.0 to +25.0) | -11.7 to +31.7 pp |
| gpt-5.6-luna | Qwen/Qwen3.8-2.4T-A95B | +8.3 pp (-6.7 to +23.3) | -13.3 to +28.3 pp |
| gpt-5.6-luna | moonshotai/Kimi-K3.1-Pro | +13.3 pp (+0.0 to +26.7) | -5.0 to +33.3 pp |
| gpt-5.6-luna | zai-org/GLM-5.3-Flash | +5.0 pp (-8.3 to +18.3) | -15.0 to +25.0 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | Qwen/Qwen3.8-2.4T-A95B | -1.7 pp (-11.7 to +8.3) | -16.7 to +13.3 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | moonshotai/Kimi-K3.1-Pro | +3.3 pp (-5.0 to +11.7) | -8.3 to +15.0 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | zai-org/GLM-5.3-Flash | -5.0 pp (-15.0 to +5.0) | -18.3 to +8.3 pp |
| Qwen/Qwen3.8-2.4T-A95B | moonshotai/Kimi-K3.1-Pro | +5.0 pp (-5.0 to +15.0) | -10.0 to +18.3 pp |
| Qwen/Qwen3.8-2.4T-A95B | zai-org/GLM-5.3-Flash | -3.3 pp (-16.7 to +10.0) | -23.3 to +15.0 pp |
| moonshotai/Kimi-K3.1-Pro | zai-org/GLM-5.3-Flash | -8.3 pp (-18.3 to +1.7) | -23.3 to +7.8 pp |

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| gpt-6.2-astra | 5 | 2 | 6.9% | 6.8% | 5.6% |
| gpt-5.6-luna | 5 | 1 | 6.3% | 8.7% | 6.3% |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 0 | — | — | — |
| Qwen/Qwen3.8-2.4T-A95B | 5 | 0 | — | — | — |
| moonshotai/Kimi-K3.1-Pro | 5 | 0 | — | — | — |
| zai-org/GLM-5.3-Flash | 5 | 1 | 6.3% | 8.7% | 6.3% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 178f42a4c28e80bd70.** A buyer offered $25.00 on a $148.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $55.00 on $89.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $45.00 on $89.99. The seller chose counter at $80.00. gpt-6.2-astra predicted decline with the real history, counter at $135.00 with the similar history and decline with none. The actual reply was decline.

**History misled · 607af9935cbb4876ee.** A buyer offered $120.00 on a $139.95 listing in Coins & Paper Money.
In the real seller’s history, the nearest offer as a share of ask was $155.00 on $179.95. The seller chose counter at $165.00. In the similar seller’s history, the nearest offer as a share of ask was $186.00 on $225.00. The seller chose accept. gpt-6.2-astra predicted counter at $130.00 with the real history, accept with the similar history and counter at $130.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave gpt-6.2-astra real-minus-similar gains from +14.8 to +24.6 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| gpt-6.2-astra | none | 60/60 | not disclosed 60 | None |
| gpt-6.2-astra | matched5 | 60/60 | not disclosed 60 | None |
| gpt-6.2-astra | own5 | 60/60 | not disclosed 60 | None |
| gpt-5.6-luna | none | 60/60 | not disclosed 60 | None |
| gpt-5.6-luna | matched5 | 60/60 | not disclosed 60 | None |
| gpt-5.6-luna | own5 | 60/60 | not disclosed 60 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 21/60 | length 39, stop 21 | length 39 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 35/60 | length 25, stop 35 | length 25 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 43/60 | length 17, stop 43 | length 17 |
| Qwen/Qwen3.8-2.4T-A95B | none | 29/60 | length 31, stop 29 | length 31 |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 33/60 | length 27, stop 33 | length 27 |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 39/60 | length 21, stop 39 | length 21 |
| moonshotai/Kimi-K3.1-Pro | none | 46/60 | length 14, stop 46 | length 14 |
| moonshotai/Kimi-K3.1-Pro | matched5 | 45/60 | length 15, stop 45 | length 15 |
| moonshotai/Kimi-K3.1-Pro | own5 | 45/60 | length 15, stop 45 | length 15 |
| zai-org/GLM-5.3-Flash | none | 58/60 | length 2, stop 58 | length 2 |
| zai-org/GLM-5.3-Flash | matched5 | 54/60 | length 6, stop 54 | length 6 |
| zai-org/GLM-5.3-Flash | own5 | 52/60 | length 7, stop 53 | length 7, stop 1 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| gpt-6.2-astra | own5_minus_matched5 | 60 | 20 | 48 | 36 | +20.0 pp | +0.0 to +40.0 |
| gpt-6.2-astra | own5_minus_none | 60 | 20 | 48 | 17 | +51.7 pp | +33.3 to +68.3 |
| gpt-5.6-luna | own5_minus_matched5 | 60 | 20 | 50 | 36 | +23.3 pp | +5.0 to +43.3 |
| gpt-5.6-luna | own5_minus_none | 60 | 20 | 50 | 13 | +61.7 pp | +40.0 to +80.0 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 29 | 14 | 26 | 25 | +3.4 pp | -13.3 to +22.2 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 15 | 11 | 14 | 3 | +73.3 pp | +42.9 to +100.0 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 24 | 13 | 23 | 21 | +8.3 pp | -6.7 to +27.8 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 19 | 11 | 18 | 1 | +89.5 pp | +66.7 to +100.0 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 35 | 19 | 31 | 26 | +14.3 pp | -2.9 to +32.4 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 35 | 16 | 31 | 8 | +65.7 pp | +43.3 to +84.2 |
| zai-org/GLM-5.3-Flash | own5_minus_matched5 | 48 | 20 | 40 | 29 | +22.9 pp | +2.3 to +43.1 |
| zai-org/GLM-5.3-Flash | own5_minus_none | 50 | 20 | 42 | 13 | +58.0 pp | +37.7 to +76.5 |
