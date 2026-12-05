# EbayBench · Sealed checkpoint

With five decisions from the real seller, **Qwen/Qwen3.8-2.4T-A95B matched 73.4% of actions**. The real seller’s examples changed accuracy by **+11.2 pp (+8.8 to +13.6)** against a similar seller and by **+51.4 pp (+48.7 to +54.1)** against no history.

The comparison uses 2,934 distinct offers from 978 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | none | 647/2934 | 22.1% | 77.9 pp | 11/2133 | 13/140 | 623/661 | 4.5% (623) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 1825/2934 | 62.2% | 37.8 pp | 1566/2133 | 22/140 | 237/661 | 5.7% (237) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 2155/2934 | 73.4% | 26.6 pp | 1724/2133 | 34/140 | 397/661 | 3.9% (397) |
| Qwen/Qwen3.8-2.4T-A95B | matched20 | 148/201 | 73.6% | 26.4 pp | 140/151 | 1/7 | 7/43 | 7.2% (7) |
| Qwen/Qwen3.8-2.4T-A95B | own20 | 168/201 | 83.6% | 16.4 pp | 139/151 | 2/7 | 27/43 | 4.4% (27) |

The sellers accepted 2133 offers, declined 140 and countered 661. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +11.2 pp (+8.8 to +13.6) | 686 | 356 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +51.4 pp (+48.7 to +54.1) | 1757 | 249 |
| Qwen/Qwen3.8-2.4T-A95B | own20 − matched20 | +10.0 pp (+2.5 to +16.9) | 33 | 13 |
| Qwen/Qwen3.8-2.4T-A95B | own20 − none | +62.2 pp (+52.2 to +71.6) | 142 | 17 |
| Qwen/Qwen3.8-2.4T-A95B | own20 − own5 | +5.5 pp (-1.0 to +11.9) | 22 | 11 |
| Qwen/Qwen3.8-2.4T-A95B | matched20 − matched5 | +6.0 pp (+0.5 to +11.9) | 19 | 7 |
| Qwen/Qwen3.8-2.4T-A95B | change in seller specific gain 20 − 5 | -0.5 pp (-10.9 to +9.0) | — | — |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | 5 | 154 | 4.6% | 5.3% | 4.7% |
| Qwen/Qwen3.8-2.4T-A95B | 20 | 4 | 12.7% | 12.0% | 3.6% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 0013e5c0ca4d255cbe.** A buyer offered $30.00 on a $65.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $45.00 on $95.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $20.00 on $35.00. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted accept with the real history, decline with the similar history and counter at $50.00 with none. The actual reply was accept.

**History misled · 00a10dd0f199f14a12.** A buyer offered $113.00 on a $148.00 listing in Clothing, Shoes & Accessories.
In the real seller’s history, the nearest offer as a share of ask was $140.00 on $170.00. The seller chose counter at $155.00. In the similar seller’s history, the nearest offer as a share of ask was $119.99 on $159.99. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted counter at $130.00 with the real history, accept with the similar history and counter at $130.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 596 comparison sellers. The most reused donor supplies 33 targets.
Removing all test sellers exposed to one donor at a time gave Qwen/Qwen3.8-2.4T-A95B real-minus-similar gains from +11.0 to +11.5 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 2934/2934 | stop 2934 | None |
| Qwen/Qwen3.8-2.4T-A95B | none | 2934/2934 | stop 2934 | None |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 2934/2934 | stop 2934 | None |
| Qwen/Qwen3.8-2.4T-A95B | own20 | 201/201 | stop 201 | None |
| Qwen/Qwen3.8-2.4T-A95B | matched20 | 201/201 | stop 201 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 2934 | 978 | 2155 | 1825 | +11.2 pp | +8.9 to +13.6 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 2934 | 978 | 2155 | 647 | +51.4 pp | +48.7 to +54.1 |
| Qwen/Qwen3.8-2.4T-A95B | own20_minus_matched20 | 201 | 67 | 168 | 148 | +10.0 pp | +2.5 to +16.9 |
| Qwen/Qwen3.8-2.4T-A95B | own20_minus_none | 201 | 67 | 168 | 43 | +62.2 pp | +52.2 to +71.6 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
