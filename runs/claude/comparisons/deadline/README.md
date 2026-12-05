# Claude on the original seller benchmark

Same 345 offers and three prompts per offer. The last two columns compare Claude with the named model in percentage points. Intervals use 20,000 resamples of whole sellers.

| Other model | Other correct, own | Claude correct, own | Own accuracy difference (95% CI) | Difference in own-minus-matched advantage (95% CI) |
|---|---:|---:|---:|---:|
| gpt-6.2-astra | 265/345 | 267/345 | +0.6 (-2.3 to +3.5) | +1.7 (-2.0 to +5.5) |
| gpt-5.6-luna | 265/345 | 267/345 | +0.6 (-3.2 to +4.3) | +1.2 (-2.9 to +5.2) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 245/345 | 267/345 | +6.4 (+2.6 to +10.1) | +1.7 (-3.5 to +7.0) |
| Qwen/Qwen3.8-2.4T-A95B | 259/345 | 267/345 | +2.3 (-1.4 to +6.1) | -1.7 (-6.7 to +2.9) |
| moonshotai/Kimi-K3.1-Pro | 252/345 | 267/345 | +4.3 (+1.2 to +7.5) | +4.1 (+0.3 to +8.1) |

Claude used low adaptive reasoning and Anthropic's native JSON output. Modal used its qualified direct configuration. Codex used isolated sessions. Serving differences limit interpretations of general intelligence.
