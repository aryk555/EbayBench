# Qwen/Qwen3.8-2.4T-A95B output-budget sensitivity

Both token limits used the same 60 offers from 20 sellers. The higher cap was fixed after observing truncation during the original 1,024-token run. All terminal invalid outputs count as wrong. The repeat used the same model, endpoint, price information, history and temperature.

| History | Correct at 1,024 | Correct at 4,096 | Higher minus lower, 95% seller interval | Valid, low / high | Invalid length-capped, low / high |
|---|---|---|---|---|---|
| own5 | 36/60 | 44/60 | +13.3 pp (+5.0 to +23.3) | 39 / 48 | 21 / 12 |
| matched5 | 27/60 | 33/60 | +10.0 pp (+3.3 to +16.7) | 33 / 45 | 27 / 15 |
| none | 3/60 | 8/60 | +8.3 pp (+3.3 to +15.0) | 29 / 53 | 31 / 7 |

Raising the cap changed the real-minus-similar accuracy gain by **+3.3 pp (-8.3 to +15.0)**. The change in real-minus-no-history gain was +5.0 pp (-5.0 to +16.7). Intervals resample complete sellers. A repeat generation can vary even at temperature zero.

## How predictions changed

| History | Invalid to valid | Newly valid and correct | Valid to invalid | Lost valid and correct | Gain on pairs valid at both caps |
|---|---|---|---|---|---|
| own5 | 9 | 8 | 0 | 0 | +0.0 pp (+0.0 to +0.0) (n=39) |
| matched5 | 12 | 6 | 0 | 0 | +0.0 pp (+0.0 to +0.0) (n=33) |
| none | 25 | 5 | 1 | 0 | +0.0 pp (+0.0 to +0.0) (n=28) |

The valid-pair analysis selects on both outputs and is descriptive. A change in strict accuracy can come from more valid answers or different choices when both runs gave valid answers. The JSON includes the exact decomposition, paired counter-price comparisons and every observed finish reason.

[1,024-token readout](cap1024/report.md) · [4,096-token readout](cap4096/report.md) · [Paired diagnostics](budget_comparison.json) · [Source proofs](source_proof.json)
