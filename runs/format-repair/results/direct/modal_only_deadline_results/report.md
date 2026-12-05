# EbayBench · Sealed checkpoint

With five decisions from the real seller, **deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 71.0% of actions**. The real seller’s examples changed accuracy by **+15.7 pp (+8.7 to +22.9)** against a similar seller and by **+50.4 pp (+42.6 to +58.0)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 71/345 | 20.6% | 79.4 pp | 18/264 | 0/20 | 53/61 | 7.6% (53) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 191/345 | 55.4% | 44.6 pp | 156/264 | 1/20 | 34/61 | 8.1% (34) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 245/345 | 71.0% | 29.0 pp | 201/264 | 4/20 | 40/61 | 5.9% (40) |
| Qwen/Qwen3.8-2.4T-A95B | none | 66/345 | 19.1% | 80.9 pp | 3/264 | 4/20 | 59/61 | 6.6% (59) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 193/345 | 55.9% | 44.1 pp | 165/264 | 2/20 | 26/61 | 5.2% (26) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 259/345 | 75.1% | 24.9 pp | 220/264 | 5/20 | 34/61 | 5.2% (34) |
| moonshotai/Kimi-K3.1-Pro | none | 90/345 | 26.1% | 73.9 pp | 29/264 | 2/20 | 59/61 | 5.7% (59) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 206/345 | 59.7% | 40.3 pp | 173/264 | 3/20 | 30/61 | 6.5% (30) |
| moonshotai/Kimi-K3.1-Pro | own5 | 252/345 | 73.0% | 27.0 pp | 210/264 | 4/20 | 38/61 | 4.0% (38) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − matched5 | +15.7 pp (+8.7 to +22.9) | 86 | 32 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 − none | +50.4 pp (+42.6 to +58.0) | 191 | 17 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +19.1 pp (+12.2 to +26.1) | 98 | 32 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +55.9 pp (+47.2 to +64.3) | 219 | 26 |
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +13.3 pp (+6.1 to +20.6) | 83 | 37 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +47.0 pp (+39.1 to +54.5) | 184 | 22 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

| First model | Second model | Advantage in real-minus-similar gain at 5 | Familywise 95% interval |
|---|---|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | Qwen/Qwen3.8-2.4T-A95B | -3.5 pp (-8.1 to +1.2) | -9.3 to +2.0 pp |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | moonshotai/Kimi-K3.1-Pro | +2.3 pp (-2.3 to +7.0) | -3.2 to +8.1 pp |
| Qwen/Qwen3.8-2.4T-A95B | moonshotai/Kimi-K3.1-Pro | +5.8 pp (+1.4 to +10.1) | +0.6 to +11.3 pp |

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 5 | 20 | 5.8% | 8.6% | 7.7% |
| Qwen/Qwen3.8-2.4T-A95B | 5 | 14 | 6.3% | 3.6% | 6.7% |
| moonshotai/Kimi-K3.1-Pro | 5 | 19 | 3.7% | 7.5% | 5.4% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted accept with the real history, counter at $15.00 with the similar history and counter at $17.99 with none. The actual reply was accept.

**History misled · 0dd07e63fab5adb90d.** A buyer offered $15.00 on a $19.99 listing in Clothing, Shoes & Accessories.
In the real seller’s history, the nearest offer as a share of ask was $20.00 on $24.99. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $11.00 on $16.00. The seller chose counter at $13.00. deepseek-ai/DeepSeek-V4.1-Flash-1017 predicted accept with the real history, counter at $18.99 with the similar history and counter at $18.00 with none. The actual reply was counter at $17.99.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave deepseek-ai/DeepSeek-V4.1-Flash-1017 real-minus-similar gains from +13.6 to +17.1 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 345/345 | stop 345 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 345/345 | stop 345 | None |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 345/345 | stop 345 | None |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 345/345 | stop 345 | None |
| Qwen/Qwen3.8-2.4T-A95B | none | 345/345 | stop 345 | None |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 345/345 | stop 345 | None |
| moonshotai/Kimi-K3.1-Pro | matched5 | 345/345 | stop 345 | None |
| moonshotai/Kimi-K3.1-Pro | none | 345/345 | stop 345 | None |
| moonshotai/Kimi-K3.1-Pro | own5 | 345/345 | stop 345 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_matched5 | 345 | 115 | 245 | 191 | +15.7 pp | +8.7 to +22.9 |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5_minus_none | 345 | 115 | 245 | 71 | +50.4 pp | +42.6 to +58.0 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 345 | 115 | 259 | 193 | +19.1 pp | +12.2 to +26.1 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 345 | 115 | 259 | 66 | +55.9 pp | +47.2 to +64.3 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 345 | 115 | 252 | 206 | +13.3 pp | +6.1 to +20.6 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 345 | 115 | 252 | 90 | +47.0 pp | +39.1 to +54.5 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
