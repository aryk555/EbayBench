# EbayBench · Sealed checkpoint

With five decisions from the real seller, **claude-opus-5-5 matched 77.4% of actions**. The real seller’s examples changed accuracy by **+17.4 pp (+10.4 to +24.1)** against a similar seller and by **+44.9 pp (+37.1 to +52.5)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| claude-opus-5-5 | none | 112/345 | 32.5% | 67.5 pp | 53/264 | 8/20 | 51/61 | 5.8% (51) |
| claude-opus-5-5 | matched5 | 207/345 | 60.0% | 40.0 pp | 179/264 | 2/20 | 26/61 | 5.0% (26) |
| claude-opus-5-5 | own5 | 267/345 | 77.4% | 22.6 pp | 219/264 | 4/20 | 44/61 | 5.8% (44) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| claude-opus-5-5 | own5 − matched5 | +17.4 pp (+10.4 to +24.1) | 88 | 28 |
| claude-opus-5-5 | own5 − none | +44.9 pp (+37.1 to +52.5) | 178 | 23 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| claude-opus-5-5 | 5 | 19 | 3.0% | 5.9% | 5.4% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. claude-opus-5-5 predicted accept with the real history, counter at $15.00 with the similar history and counter at $16.99 with none. The actual reply was accept.

**History misled · 0a8a94ac4a0412d946.** A buyer offered $9.00 on a $12.00 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $8.00 on $10.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $15.00 on $19.99. The seller chose accept. claude-opus-5-5 predicted counter at $11.00 with the real history, accept with the similar history and accept with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave claude-opus-5-5 real-minus-similar gains from +15.8 to +18.6 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| claude-opus-5-5 | none | 345/345 | end_turn 345 | None |
| claude-opus-5-5 | matched5 | 345/345 | end_turn 345 | None |
| claude-opus-5-5 | own5 | 345/345 | end_turn 345 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| claude-opus-5-5 | own5_minus_matched5 | 345 | 115 | 267 | 207 | +17.4 pp | +10.4 to +24.1 |
| claude-opus-5-5 | own5_minus_none | 345 | 115 | 267 | 112 | +44.9 pp | +37.1 to +52.5 |
