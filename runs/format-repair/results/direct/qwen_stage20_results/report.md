# EbayBench · Sealed checkpoint

With five decisions from the real seller, **Qwen/Qwen3.8-2.4T-A95B matched 78.3% of actions**. The real seller’s examples changed accuracy by **+23.3 pp (+6.7 to +41.7)** against a similar seller and by **+63.3 pp (+40.0 to +83.3)** against no history.

The comparison uses 60 distinct offers from 20 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | none | 9/60 | 15.0% | 85.0 pp | 0/49 | 1/3 | 8/8 | 8.1% (8) |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 33/60 | 55.0% | 45.0 pp | 29/49 | 1/3 | 3/8 | 6.3% (3) |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 47/60 | 78.3% | 21.7 pp | 43/49 | 1/3 | 3/8 | 0.0% (3) |

The sellers accepted 49 offers, declined 3 and countered 8. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | own5 − matched5 | +23.3 pp (+6.7 to +41.7) | 19 | 5 |
| Qwen/Qwen3.8-2.4T-A95B | own5 − none | +63.3 pp (+40.0 to +83.3) | 43 | 5 |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| Qwen/Qwen3.8-2.4T-A95B | 5 | 0 | — | — | — |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 2fb2450b6e46552fb2.** A buyer offered $15.00 on a $25.00 listing in Sporting Goods.
In the real seller’s history, the nearest offer as a share of ask was $22.00 on $35.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $25.00 on $34.22. The seller chose counter at $34.00. Qwen/Qwen3.8-2.4T-A95B predicted accept with the real history, counter at $24.00 with the similar history and counter at $20.00 with none. The actual reply was accept.

**History misled · 429242323dc34536e0.** A buyer offered $20.00 on a $30.00 listing in Toys & Hobbies.
In the real seller’s history, the nearest offer as a share of ask was $15.00 on $24.00. The seller chose counter at $20.00. In the similar seller’s history, the nearest offer as a share of ask was $22.00 on $35.00. The seller chose accept. Qwen/Qwen3.8-2.4T-A95B predicted counter at $25.00 with the real history, accept with the similar history and counter at $25.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 30 comparison sellers. The most reused donor supplies 4 targets.
Removing all test sellers exposed to one donor at a time gave Qwen/Qwen3.8-2.4T-A95B real-minus-similar gains from +19.3 to +26.3 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| Qwen/Qwen3.8-2.4T-A95B | none | 60/60 | stop 60 | None |
| Qwen/Qwen3.8-2.4T-A95B | matched5 | 60/60 | stop 60 | None |
| Qwen/Qwen3.8-2.4T-A95B | own5 | 60/60 | stop 60 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_matched5 | 60 | 20 | 47 | 33 | +23.3 pp | +6.7 to +41.7 |
| Qwen/Qwen3.8-2.4T-A95B | own5_minus_none | 60 | 20 | 47 | 9 | +63.3 pp | +40.0 to +83.3 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
