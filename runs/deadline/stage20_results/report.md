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

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| gpt-6.2-astra | own5 − matched5 | +20.0 pp (+0.0 to +40.0) | 18 | 6 |
| gpt-6.2-astra | own5 − none | +51.7 pp (+33.3 to +68.3) | 33 | 2 |
| gpt-5.6-luna | own5 − matched5 | +23.3 pp (+5.0 to +43.3) | 18 | 4 |
| gpt-5.6-luna | own5 − none | +61.7 pp (+40.0 to +80.0) | 41 | 4 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

| First model | Second model | Advantage in real-minus-similar gain at 5 | Familywise 95% interval |
|---|---|---:|---:|
| gpt-6.2-astra | gpt-5.6-luna | -3.3 pp (-15.0 to +8.3) | -15.0 to +8.3 pp |

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| gpt-6.2-astra | 5 | 2 | 6.9% | 6.8% | 5.6% |
| gpt-5.6-luna | 5 | 1 | 6.3% | 8.7% | 6.3% |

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
