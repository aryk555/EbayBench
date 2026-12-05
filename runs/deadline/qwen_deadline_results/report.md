# EbayBench · Sealed checkpoint

With five decisions from the real seller, **Qwen/Qwen3.8-2.4T-A95B matched 57.7% of actions**. The real seller’s examples changed accuracy by **+12.8 pp (+5.8 to +19.7)** against a similar seller and by **+51.6 pp (+44.1 to +58.8)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | none | 21/345 | 6.1% | 93.9 pp | 2/264 | 2/20 | 17/61 | 2.8% (17) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 155/345 | 44.9% | 55.1 pp | 152/264 | 2/20 | 1/61 | 6.3% (1) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 199/345 | 57.7% | 42.3 pp | 189/264 | 3/20 | 7/61 | 0.0% (7) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +12.8 pp (+5.8 to +19.7) | 80 | 36 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +51.6 pp (+44.1 to +58.8) | 193 | 15 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 034c34fe95807def32.** A buyer offered $75.00 on a $85.95 listing in Coins & Paper Money.
In the real seller’s history, the nearest offer as a share of ask was $140.00 on $159.95. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $71.01 on $79.95. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted accept with the real history, invalid with the similar history and counter at $80.00 with none. The actual reply was accept.

**History misled · 0a8a94ac4a0412d946.** A buyer offered $9.00 on a $12.00 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $8.00 on $10.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $19.99. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted invalid with the real history, accept with the similar history and counter at $10.50 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave Qwen/Qwen3.8-2.4T-A95B real-minus-similar gains from +10.4 to +14.1 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 197/345 | length 148, stop 197 | length 148 |
| Qwen/Qwen3.8-2.4T-A95B | none | 135/345 | length 210, stop 135 | length 210 |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 226/345 | length 120, stop 225 | length 119 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 147 | 84 | 132 | 122 | +6.8 pp | +0.7 to +13.2 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 100 | 67 | 88 | 12 | +76.0 pp | +63.6 to +86.9 |
