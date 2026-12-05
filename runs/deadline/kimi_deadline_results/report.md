# EbayBench · Sealed checkpoint

With five decisions from the real seller, **moonshotai/Kimi-K3.1-Pro matched 61.4% of actions**. The real seller’s examples changed accuracy by **+10.7 pp (+3.5 to +18.0)** against a similar seller and by **+42.6 pp (+34.2 to +50.7)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | none | 65/345 | 18.8% | 81.2 pp | 19/264 | 3/20 | 43/61 | 4.1% (43) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 175/345 | 50.7% | 49.3 pp | 167/264 | 4/20 | 4/61 | 3.2% (4) |
| moonshotai/Kimi-K3.1-Pro | own5 | 212/345 | 61.4% | 38.6 pp | 195/264 | 3/20 | 14/61 | 0.0% (14) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +10.7 pp (+3.5 to +18.0) | 75 | 38 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +42.6 pp (+34.2 to +50.7) | 182 | 35 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | 5 | 1 | 0.0% | 0.0% | 0.0% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. moonshotai/Kimi-K3.1-Pro predicted accept with the real history, counter at $15.00 with the similar history and counter at $15.00 with none. The actual reply was accept.

**History misled · 01a9b6e92ae8e797dd.** A buyer offered $15.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $16.00 on $32.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $18.50 on $30.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted invalid with the real history, decline with the similar history and counter at $25.00 with none. The actual reply was decline.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave moonshotai/Kimi-K3.1-Pro real-minus-similar gains from +8.6 to +12.2 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| moonshotai/Kimi-K3.1-Pro | matched5 | 237/345 | length 110, stop 235 | length 108 |
| moonshotai/Kimi-K3.1-Pro | none | 249/345 | length 97, stop 248 | length 96 |
| moonshotai/Kimi-K3.1-Pro | own5 | 250/345 | length 95, stop 250 | length 95 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 186 | 94 | 162 | 144 | +9.7 pp | +3.6 to +16.0 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 185 | 94 | 156 | 43 | +61.1 pp | +50.6 to +70.8 |
