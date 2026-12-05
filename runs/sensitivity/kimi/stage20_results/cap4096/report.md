# EbayBench · Sealed checkpoint

With five decisions from the real seller, **moonshotai/Kimi-K3.1-Pro matched 78.3% of actions**. The real seller’s examples changed accuracy by **+20.0 pp (+3.3 to +38.3)** against a similar seller and by **+58.3 pp (+40.0 to +75.0)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | none | 12/60 | 20.0% | 80.0 pp | 4/49 | 1/3 | 7/8 | 0.0% (7) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 35/60 | 58.3% | 41.7 pp | 33/49 | 0/3 | 2/8 | 6.3% (2) |
| moonshotai/Kimi-K3.1-Pro | own5 | 47/60 | 78.3% | 21.7 pp | 42/49 | 2/3 | 3/8 | 0.0% (3) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +20.0 pp (+3.3 to +38.3) | 18 | 6 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +58.3 pp (+40.0 to +75.0) | 39 | 4 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 01a9b6e92ae8e797dd.** A buyer offered $15.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $16.00 on $32.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $18.50 on $30.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted decline with the real history, accept with the similar history and counter at $25.00 with none. The actual reply was decline.

**History misled · 607af9935cbb4876ee.** A buyer offered $120.00 on a $139.95 listing in Coins & Paper Money.
In the real seller’s history, the nearest offer as a share of ask was $155.00 on $179.95. The seller chose counter at $165.00. In the similar seller’s history, the nearest offer as a share of ask was $186.00 on $225.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted counter at $130.00 with the real history, accept with the similar history and counter at $130.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave moonshotai/Kimi-K3.1-Pro real-minus-similar gains from +14.8 to +24.1 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.
