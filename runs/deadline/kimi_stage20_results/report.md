# EbayBench · Sealed checkpoint

With five decisions from the real seller, **moonshotai/Kimi-K3.1-Pro matched 65.0% of actions**. The real seller’s examples changed accuracy by **+10.0 pp (-10.0 to +30.0)** against a similar seller and by **+48.3 pp (+31.7 to +63.3)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The interval includes zero and a gain of at least three points. These data leave the practical benefit unresolved.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | none | 10/60 | 16.7% | 83.3 pp | 4/49 | 1/3 | 5/8 | 0.0% (5) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 33/60 | 55.0% | 45.0 pp | 31/49 | 1/3 | 1/8 | 6.3% (1) |
| moonshotai/Kimi-K3.1-Pro | own5 | 39/60 | 65.0% | 35.0 pp | 37/49 | 1/3 | 1/8 | 0.0% (1) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +10.0 pp (-10.0 to +30.0) | 15 | 9 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +48.3 pp (+31.7 to +63.3) | 33 | 4 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 178f42a4c28e80bd70.** A buyer offered $25.00 on a $148.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $55.00 on $89.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $45.00 on $89.99. The seller chose counter at $80.00. moonshotai/Kimi-K3.1-Pro predicted decline with the real history, invalid with the similar history and decline with none. The actual reply was decline.

**History misled · 01a9b6e92ae8e797dd.** A buyer offered $15.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $16.00 on $32.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $18.50 on $30.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted invalid with the real history, decline with the similar history and counter at $25.00 with none. The actual reply was decline.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave moonshotai/Kimi-K3.1-Pro real-minus-similar gains from +3.7 to +15.7 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| moonshotai/Kimi-K3.1-Pro | none | 46/60 | length 14, stop 46 | length 14 |
| moonshotai/Kimi-K3.1-Pro | matched5 | 45/60 | length 15, stop 45 | length 15 |
| moonshotai/Kimi-K3.1-Pro | own5 | 45/60 | length 15, stop 45 | length 15 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 35 | 19 | 31 | 26 | +14.3 pp | -2.9 to +32.4 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 35 | 16 | 31 | 8 | +65.7 pp | +43.3 to +84.2 |
