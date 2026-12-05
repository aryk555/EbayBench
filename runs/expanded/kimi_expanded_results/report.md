# EbayBench · Sealed checkpoint

With five decisions from the real seller, **moonshotai/Kimi-K3.1-Pro matched 58.3% of actions**. The real seller’s examples changed accuracy by **+8.1 pp (+5.8 to +10.5)** against a similar seller and by **+37.5 pp (+34.5 to +40.5)** against no history.

The comparison uses 2,934 distinct offers from 978 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | none | 609/2934 | 20.8% | 79.2 pp | 173/2133 | 6/140 | 430/661 | 4.2% (430) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 1472/2934 | 50.2% | 49.8 pp | 1416/2133 | 21/140 | 35/661 | 5.0% (35) |
| moonshotai/Kimi-K3.1-Pro | own5 | 1710/2934 | 58.3% | 41.7 pp | 1576/2133 | 33/140 | 101/661 | 4.0% (101) |
| moonshotai/Kimi-K3.1-Pro | matched20 | 118/201 | 58.7% | 41.3 pp | 112/151 | 1/7 | 5/43 | 8.0% (5) |
| moonshotai/Kimi-K3.1-Pro | own20 | 134/201 | 66.7% | 33.3 pp | 120/151 | 2/7 | 12/43 | 2.6% (12) |

The sellers accepted 2133 offers, declined 140 and countered 661. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +8.1 pp (+5.8 to +10.5) | 557 | 319 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +37.5 pp (+34.5 to +40.5) | 1475 | 374 |
| moonshotai/Kimi-K3.1-Pro | own20 − matched20 | +8.0 pp (+0.0 to +16.4) | 35 | 19 |
| moonshotai/Kimi-K3.1-Pro | own20 − none | +44.8 pp (+33.8 to +55.7) | 111 | 21 |
| moonshotai/Kimi-K3.1-Pro | own20 − own5 | +3.0 pp (-3.5 to +10.0) | 20 | 14 |
| moonshotai/Kimi-K3.1-Pro | matched20 − matched5 | -2.0 pp (-8.0 to +4.0) | 12 | 16 |
| moonshotai/Kimi-K3.1-Pro | change in seller specific gain 20 − 5 | +5.0 pp (-4.5 to +13.9) | — | — |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | 5 | 9 | 5.8% | 8.0% | 8.0% |
| moonshotai/Kimi-K3.1-Pro | 20 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 0013e5c0ca4d255cbe.** A buyer offered $30.00 on a $65.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $45.00 on $95.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $20.00 on $35.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted accept with the real history, decline with the similar history and counter at $50.00 with none. The actual reply was accept.

**History misled · 00a10dd0f199f14a12.** A buyer offered $113.00 on a $148.00 listing in Clothing, Shoes & Accessories.
In the real seller’s history, the nearest offer as a share of ask was $140.00 on $170.00. The seller chose counter at $155.00. In the similar seller’s history, the nearest offer as a share of ask was $119.99 on $159.99. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted invalid with the real history, accept with the similar history and invalid with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 596 comparison sellers. The most reused donor supplies 33 targets.
Removing all test sellers exposed to one donor at a time gave moonshotai/Kimi-K3.1-Pro real-minus-similar gains from +7.7 to +8.4 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| moonshotai/Kimi-K3.1-Pro | matched5 | 2083/2934 | length 857, stop 2077 | length 851 |
| moonshotai/Kimi-K3.1-Pro | none | 1951/2934 | length 998, stop 1936 | length 983 |
| moonshotai/Kimi-K3.1-Pro | own5 | 2115/2934 | length 820, stop 2114 | length 819 |
| moonshotai/Kimi-K3.1-Pro | own20 | 147/201 | length 54, stop 147 | length 54 |
| moonshotai/Kimi-K3.1-Pro | matched20 | 150/201 | length 51, stop 150 | length 51 |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 1595 | 847 | 1322 | 1230 | +5.8 pp | +3.7 to +7.9 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 1444 | 817 | 1167 | 377 | +54.7 pp | +50.9 to +58.4 |
| moonshotai/Kimi-K3.1-Pro | own20_minus_matched20 | 119 | 57 | 110 | 103 | +5.9 pp | -0.8 to +13.5 |
| moonshotai/Kimi-K3.1-Pro | own20_minus_none | 99 | 55 | 90 | 27 | +63.6 pp | +51.7 to +75.3 |
