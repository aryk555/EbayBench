# EbayBench · Sealed checkpoint

With five decisions from the real seller, **moonshotai/Kimi-K3.1-Pro matched 73.0% of actions**. The real seller’s examples changed accuracy by **+11.2 pp (+8.8 to +13.7)** against a similar seller and by **+42.0 pp (+39.3 to +44.7)** against no history.

The comparison uses 2,934 distinct offers from 978 sellers. The accuracy calculation uses observed checkpoint offers, equal weights. Human actions are the answer key. The gap to 100% equals the share of recorded decisions the model missed.

The entire primary interval is above the preregistered three-point practical threshold.

Every selected offer-condition pair has a terminal response from each listed model. These estimates describe only this checkpoint.

## Action and price accuracy

| Model | History | Correct / tested | Accuracy | Gap to 100% | Accept | Decline | Counter | Median price error / ask (n) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | none | 912/2934 | 31.1% | 68.9 pp | 275/2133 | 7/140 | 630/661 | 5.0% (630) |
| moonshotai/Kimi-K3.1-Pro | matched5 | 1813/2934 | 61.8% | 38.2 pp | 1520/2133 | 17/140 | 276/661 | 5.7% (276) |
| moonshotai/Kimi-K3.1-Pro | own5 | 2143/2934 | 73.0% | 27.0 pp | 1687/2133 | 33/140 | 423/661 | 4.0% (423) |
| moonshotai/Kimi-K3.1-Pro | matched20 | 147/201 | 73.1% | 26.9 pp | 134/151 | 1/7 | 12/43 | 5.9% (12) |
| moonshotai/Kimi-K3.1-Pro | own20 | 172/201 | 85.6% | 14.4 pp | 136/151 | 2/7 | 34/43 | 3.8% (34) |

The sellers accepted 2133 offers, declined 140 and countered 661. The three action columns show the unweighted number right divided by the number of real examples of each action. A zero denominator leaves recall undefined. Counter prices are evaluated only when both the model and seller countered.

## Within-model comparisons

| Model | Comparison | Difference and 95% seller interval | Fixed | Spoiled |
|---|---|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | own5 − matched5 | +11.2 pp (+8.8 to +13.7) | 671 | 341 |
| moonshotai/Kimi-K3.1-Pro | own5 − none | +42.0 pp (+39.3 to +44.7) | 1474 | 243 |
| moonshotai/Kimi-K3.1-Pro | own20 − matched20 | +12.4 pp (+4.5 to +20.4) | 39 | 14 |
| moonshotai/Kimi-K3.1-Pro | own20 − none | +50.7 pp (+41.3 to +60.2) | 111 | 9 |
| moonshotai/Kimi-K3.1-Pro | own20 − own5 | +7.5 pp (+1.0 to +13.4) | 24 | 9 |
| moonshotai/Kimi-K3.1-Pro | matched20 − matched5 | +6.5 pp (+0.5 to +12.4) | 21 | 8 |
| moonshotai/Kimi-K3.1-Pro | change in seller specific gain 20 − 5 | +1.0 pp (-9.5 to +10.4) | — | — |

Fixed and spoiled are unweighted counts. The 20-versus-5 comparisons use the same deep-history targets. The change in seller-specific gain compares real minus similar at 20 with real minus similar at five.

## Comparing models on the same offers

One model was scored in this sealed cohort.

## Counter prices on identical offers

| Model | Examples | Shared true counters | Real seller error | Similar seller error | No history error |
|---|---:|---:|---:|---:|---:|
| moonshotai/Kimi-K3.1-Pro | 5 | 187 | 5.0% | 6.2% | 5.9% |
| moonshotai/Kimi-K3.1-Pro | 20 | 8 | 9.5% | 5.9% | 6.3% |

Errors above are unweighted median absolute price errors as a percentage of asking price. Each row uses only the true counters identified by all three named conditions. Small denominators make the medians unstable.

## Two real offers selected after scoring

**History helped · 0013e5c0ca4d255cbe.** A buyer offered $30.00 on a $65.00 listing in Collectibles.
In the real seller’s history, the nearest offer as a share of ask was $45.00 on $95.00. The seller chose accept. In the similar seller’s history, the nearest offer as a share of ask was $20.00 on $35.00. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted accept with the real history, decline with the similar history and counter at $50.00 with none. The actual reply was accept.

**History misled · 00a10dd0f199f14a12.** A buyer offered $113.00 on a $148.00 listing in Clothing, Shoes & Accessories.
In the real seller’s history, the nearest offer as a share of ask was $140.00 on $170.00. The seller chose counter at $155.00. In the similar seller’s history, the nearest offer as a share of ask was $119.99 on $159.99. The seller chose accept. moonshotai/Kimi-K3.1-Pro predicted counter at $128.00 with the real history, accept with the similar history and counter at $130.00 with none. The actual reply was accept.

## Comparison-seller reuse

The cohort draws on 596 comparison sellers. The most reused donor supplies 33 targets.
Removing all test sellers exposed to one donor at a time gave moonshotai/Kimi-K3.1-Pro real-minus-similar gains from +11.0 to +11.5 points. This is a sensitivity range, with the original stratum shares held fixed.

## Interpretation

A positive real-minus-similar difference means the seller’s own historical decisions helped on average. The paired percentile intervals resample sellers within each stratum and preserve all of each seller’s offers and model responses. They do not cover another round of model randomness, alternative donors or public-data contamination. Archival manual replies may differ from current seller instructions. Revenue effects require a separate study.

## Output completion and conditional comparisons

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

| Model | History | Valid / all | Finish reasons among all terminal returns | Finish reasons among invalid returns |
|---|---|---:|---|---|
| moonshotai/Kimi-K3.1-Pro | matched5 | 2934/2934 | stop 2934 | None |
| moonshotai/Kimi-K3.1-Pro | none | 2934/2934 | stop 2934 | None |
| moonshotai/Kimi-K3.1-Pro | own5 | 2934/2934 | stop 2934 | None |
| moonshotai/Kimi-K3.1-Pro | own20 | 201/201 | stop 201 | None |
| moonshotai/Kimi-K3.1-Pro | matched20 | 201/201 | stop 201 | None |

| Model | Comparison | Valid paired offers | Sellers | Left correct | Right correct | Difference | 95% seller interval |
|---|---|---:|---:|---:|---:|---:|---|
| moonshotai/Kimi-K3.1-Pro | own5_minus_matched5 | 2934 | 978 | 2143 | 1813 | +11.2 pp | +8.9 to +13.7 |
| moonshotai/Kimi-K3.1-Pro | own5_minus_none | 2934 | 978 | 2143 | 912 | +42.0 pp | +39.2 to +44.6 |
| moonshotai/Kimi-K3.1-Pro | own20_minus_matched20 | 201 | 67 | 172 | 147 | +12.4 pp | +4.5 to +20.4 |
| moonshotai/Kimi-K3.1-Pro | own20_minus_none | 201 | 67 | 172 | 70 | +50.7 pp | +41.3 to +60.2 |

## Corrected serving configuration

Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.
