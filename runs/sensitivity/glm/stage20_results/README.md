# zai-org/GLM-5.3-Flash output-budget sensitivity

Both token limits used the same 60 offers from 20 sellers. The higher cap was fixed after observing truncation during the original 1,024-token run. All terminal invalid outputs count as wrong. The repeat used the same model, endpoint, price information, history and temperature.

| History | Correct at 1,024 | Correct at 4,096 | Higher minus lower, 95% seller interval | Valid, low / high | Invalid length-capped, low / high |
|---|---|---|---|---|---|
| own5 | 43/60 | 44/60 | +1.7 pp (-10.0 to +13.3) | 52 / 56 | 7 / 2 |
| matched5 | 32/60 | 34/60 | +3.3 pp (-3.3 to +10.0) | 54 / 58 | 6 / 1 |
| none | 15/60 | 13/60 | -3.3 pp (-10.0 to +3.3) | 58 / 55 | 2 / 5 |

Raising the cap changed the real-minus-similar accuracy gain by **-1.7 pp (-16.7 to +11.7)**. The change in real-minus-no-history gain was +5.0 pp (-10.0 to +20.0). Intervals resample complete sellers. A repeat generation can vary even at temperature zero.

## How predictions changed

| History | Invalid to valid | Newly valid and correct | Valid to invalid | Lost valid and correct | Gain on pairs valid at both caps |
|---|---|---|---|---|---|
| own5 | 6 | 3 | 2 | 2 | +0.0 pp (-7.7 to +8.3) (n=50) |
| matched5 | 6 | 3 | 2 | 0 | -1.9 pp (-6.1 to +0.0) (n=52) |
| none | 2 | 0 | 5 | 0 | -3.8 pp (-11.8 to +3.6) (n=53) |

The valid-pair analysis selects on both outputs and is descriptive. A change in strict accuracy can come from more valid answers or different choices when both runs gave valid answers. The JSON includes the exact decomposition, paired counter-price comparisons and every observed finish reason.

[1,024-token readout](cap1024/report.md) · [4,096-token readout](cap4096/report.md) · [Paired diagnostics](budget_comparison.json) · [Source proofs](source_proof.json)
