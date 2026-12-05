# deepseek-ai/DeepSeek-V4.1-Flash-1017 output-budget sensitivity

Both token limits used the same 60 offers from 20 sellers. The higher cap was fixed after observing truncation during the original 1,024-token run. All terminal invalid outputs count as wrong. The repeat used the same model, endpoint, price information, history and temperature.

| History | Correct at 1,024 | Correct at 4,096 | Higher minus lower, 95% seller interval | Valid, low / high | Invalid length-capped, low / high |
|---|---|---|---|---|---|
| own5 | 38/60 | 44/60 | +10.0 pp (+1.7 to +18.3) | 43 / 50 | 17 / 10 |
| matched5 | 30/60 | 33/60 | +5.0 pp (+0.0 to +10.0) | 35 / 44 | 25 / 16 |
| none | 5/60 | 10/60 | +8.3 pp (+3.3 to +15.0) | 21 / 58 | 39 / 2 |

Raising the cap changed the real-minus-similar accuracy gain by **+5.0 pp (-5.0 to +15.0)**. The change in real-minus-no-history gain was +1.7 pp (-8.3 to +11.7). Intervals resample complete sellers. A repeat generation can vary even at temperature zero.

## How predictions changed

| History | Invalid to valid | Newly valid and correct | Valid to invalid | Lost valid and correct | Gain on pairs valid at both caps |
|---|---|---|---|---|---|
| own5 | 10 | 7 | 3 | 0 | -2.5 pp (-7.9 to +0.0) (n=40) |
| matched5 | 9 | 2 | 0 | 0 | +2.9 pp (+0.0 to +8.8) (n=35) |
| none | 37 | 5 | 0 | 0 | +0.0 pp (+0.0 to +0.0) (n=21) |

The valid-pair analysis selects on both outputs and is descriptive. A change in strict accuracy can come from more valid answers or different choices when both runs gave valid answers. The JSON includes the exact decomposition, paired counter-price comparisons and every observed finish reason.

[1,024-token readout](cap1024/report.md) · [4,096-token readout](cap4096/report.md) · [Paired diagnostics](budget_comparison.json) · [Source proofs](source_proof.json)
