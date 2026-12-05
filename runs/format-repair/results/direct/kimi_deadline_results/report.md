# EbayBench · Sealed checkpoint

With five decisions from the real seller, **moonshotai/Kimi-K3.1-Pro matched 73.0% of actions**. The real seller’s examples changed accuracy by **+13.3 pp (+6.1 to +20.6)** against a similar seller and by **+47.0 pp (+39.1 to +54.5)** against no history.

The comparison uses 345 distinct offers from 115 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | none | 90/345 | 26.1% | 73.9 pp | 29/264 | 2/20 | 59/61 | 5.7% (59) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 206/345 | 59.7% | 40.3 pp | 173/264 | 3/20 | 30/61 | 6.5% (30) |
| moonshotai/Kimi-K3.1-Pro | own5 | 252/345 | 73.0% | 27.0 pp | 210/264 | 4/20 | 38/61 | 4.0% (38) |

The sellers accepted 264 offers, declined 20 and countered 61. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +13.3 pp (+6.1 to +20.6) | 83 | 37 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +47.0 pp (+39.1 to +54.5) | 184 | 22 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | 5 | 19 | 3.7% | 7.5% | 5.4% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 04d47eb79e73c56422.** A buyer offered $10.00 on a $19.99 listing in Sports Memorabilia, Cards & Fan Shop.
In the real seller’s history, the nearest offer as a share of ask was $13.00 on $24.99. The seller chose counter at $18.00. In the similar seller’s history, the nearest offer as a share of ask was $10.00 on $20.00. The seller chose counter at $15.00. moonshotai/Kimi-K3.1-Pro predicted accept with the real history, counter at $15.00 with the similar history and counter at $14.99 with none. The actual reply was accept.

**History misled · 02b452a9d728a6714e.** A buyer offered $22.00 on a $34.99 listing in Books.
In the real seller’s history, the nearest offer as a share of ask was $15.00 on $24.99. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $12.00 on $25.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted counter at $28.00 with the real history, accept with the similar history and counter at $28.99 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 77 comparison sellers. The most reused donor supplies 20 targets.
Removing all test sellers exposed to one donor at a time gave moonshotai/Kimi-K3.1-Pro real-minus-similar gains from +11.2 to +14.8 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| moonshotai/Kimi-K3.1-Pro | matched5 | 345/345 | stop 345 | None |
| moonshotai/Kimi-K3.1-Pro | none | 345/345 | stop 345 | None |
| moonshotai/Kimi-K3.1-Pro | own5 | 345/345 | stop 345 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 345 | 115 | 252 | 206 | +13.3 pp | +6.1 to +20.6 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 345 | 115 | 252 | 90 | +47.0 pp | +39.1 to +54.5 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
