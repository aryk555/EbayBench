# moonshotai/Kimi-K3.1-Pro output-budget sensitivity

Both token limits used the same 60 offers from 20 sellers. The higher cap was fixed after observing truncation during the original 1,024-token run. All terminal invalid outputs count as wrong. The repeat used the same model, endpoint, price information, history and temperature.

| History | Correct at 1,024 | Correct at 4,096 | Higher minus lower, 95% seller interval | Valid, low / high | Invalid length-capped, low / high |
|---|---|---|---|---|---|
| own5 | 39/60 | 47/60 | +13.3 pp (+6.7 to +20.0) | 45 / 57 | 15 / 3 |
| matched5 | 33/60 | 35/60 | +3.3 pp (-3.3 to +10.0) | 45 / 53 | 15 / 7 |
| none | 10/60 | 12/60 | +3.3 pp (-3.3 to +10.0) | 46 / 60 | 14 / 0 |

Raising the cap changed the real-minus-similar accuracy gain by **+10.0 pp (+1.7 to +20.0)**. The change in real-minus-no-history gain was +10.0 pp (+0.0 to +18.3). Intervals resample complete sellers. A repeat generation can vary even at temperature zero.

## How predictions changed

| History | Invalid to valid | Newly valid and correct | Valid to invalid | Lost valid and correct | Gain on pairs valid at both caps |
|---|---|---|---|---|---|
| own5 | 12 | 8 | 0 | 0 | +0.0 pp (+0.0 to +0.0) (n=45) |
| matched5 | 9 | 3 | 1 | 0 | -2.3 pp (-7.1 to +0.0) (n=44) |
| none | 14 | 2 | 0 | 0 | +0.0 pp (-6.2 to +6.1) (n=46) |

The valid-pair analysis selects on both outputs and is descriptive. A change in strict accuracy can come from more valid answers or different choices when both runs gave valid answers. The JSON includes the exact decomposition, paired counter-price comparisons and every observed finish reason.

[1,024-token readout](cap1024/report.md) · [4,096-token readout](cap4096/report.md) · [Paired diagnostics](budget_comparison.json) · [Source proofs](source_proof.json)
