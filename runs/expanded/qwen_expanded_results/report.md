# EbayBench · Sealed checkpoint

With five decisions from the real seller, **Qwen/Qwen3.8-2.4T-A95B matched 53.4% of actions**. The real seller’s examples changed accuracy by **+6.6 pp (+4.2 to +9.1)** against a similar seller and by **+46.0 pp (+43.3 to +48.7)** against no history.

The comparison uses 2,934 distinct offers from 978 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | none | 218/2934 | 7.4% | 92.6 pp | 13/2133 | 9/140 | 196/661 | 2.9% (196) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 1373/2934 | 46.8% | 53.2 pp | 1347/2133 | 10/140 | 16/661 | 3.0% (16) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 1567/2934 | 53.4% | 46.6 pp | 1485/2133 | 24/140 | 58/661 | 3.3% (58) |
| Qwen/Qwen3.8-2.4T-A95B | matched20 | 95/201 | 47.3% | 52.7 pp | 93/151 | 1/7 | 1/43 | 2.1% (1) |
| Qwen/Qwen3.8-2.4T-A95B | own20 | 116/201 | 57.7% | 42.3 pp | 109/151 | 1/7 | 6/43 | 2.6% (6) |

The sellers accepted 2133 offers, declined 140 and countered 661. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +6.6 pp (+4.2 to +9.1) | 551 | 357 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +46.0 pp (+43.3 to +48.7) | 1530 | 181 |
| Qwen/Qwen3.8-2.4T-A95B | own20 − matched20 | +10.4 pp (+1.0 to +20.4) | 42 | 21 |
| Qwen/Qwen3.8-2.4T-A95B | own20 − none | +52.7 pp (+41.8 to +63.2) | 113 | 7 |
| Qwen/Qwen3.8-2.4T-A95B | own20 − own5 | -2.0 pp (-8.0 to +4.0) | 13 | 17 |
| Qwen/Qwen3.8-2.4T-A95B | matched20 − matched5 | -10.4 pp (-17.9 to -3.0) | 11 | 32 |
| Qwen/Qwen3.8-2.4T-A95B | change in seller specific gain 20 − 5 | +8.5 pp (-0.5 to +17.9) | — | — |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | 5 | 0 | — | — | — |
| Qwen/Qwen3.8-2.4T-A95B | 20 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 0013e5c0ca4d255cbe.** A buyer offered $30.00 on a $65.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $45.00 on $95.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $20.00 on $35.00. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted accept with the real history, invalid with the similar history and invalid with none. The actual reply was accept.

**History misled · 00a10dd0f199f14a12.** A buyer offered $113.00 on a $148.00 listing in Clothing, Shoes & Accessories.
In the real seller’s history, the nearest offer as a share of ask was $140.00 on $170.00. The seller chose counter at $155.00. In the similar seller’s history, the nearest offer as a share of ask was $119.99 on $159.99. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted invalid with the real history, accept with the similar history and invalid with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 596 comparison sellers. The most reused donor supplies 33 targets.
Removing all test sellers exposed to one donor at a time gave Qwen/Qwen3.8-2.4T-A95B real-minus-similar gains from +6.3 to +6.9 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 1818/2934 | length 1116, stop 1818 | length 1116 |
| Qwen/Qwen3.8-2.4T-A95B | none | 1099/2934 | length 1836, stop 1098 | length 1835 |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 1852/2934 | length 1083, stop 1851 | length 1082 |
| Qwen/Qwen3.8-2.4T-A95B | own20 | 123/201 | length 78, stop 123 | length 78 |
| Qwen/Qwen3.8-2.4T-A95B | matched20 | 116/201 | length 85, stop 116 | length 85 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 1241 | 709 | 1093 | 1044 | +3.9 pp | +2.1 to +5.8 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 768 | 550 | 655 | 94 | +73.0 pp | +68.5 to +77.5 |
| Qwen/Qwen3.8-2.4T-A95B | own20_minus_matched20 | 80 | 45 | 76 | 75 | +1.2 pp | -2.8 to +5.9 |
| Qwen/Qwen3.8-2.4T-A95B | own20_minus_none | 65 | 44 | 63 | 3 | +92.3 pp | +83.3 to +98.6 |
