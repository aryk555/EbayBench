# Claude on the original seller benchmark

Same 60 offers and three prompts per offer. The last two columns compare Claude with the named model in percentage points. Intervals use 20,000 resamples of whole sellers.

| Other model | Other correct, own | Claude correct, own | Own accuracy difference (95% CI) | Difference in own-minus-matched advantage (95% CI) |
|---|---:|---:|---:|---:|
| gpt-6.2-astra | 48/60 | 51/60 | +5.0 (+0.0 to +10.0) | +8.3 (+1.7 to +16.7) |
| gpt-5.6-luna | 50/60 | 51/60 | +1.7 (-6.7 to +11.7) | +5.0 (-3.3 to +15.0) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 47/60 | 51/60 | +6.7 (+1.7 to +13.3) | +5.0 (-1.7 to +11.7) |
| Qwen/Qwen3.8-2.4T-A95B | 47/60 | 51/60 | +6.7 (-1.7 to +16.7) | +5.0 (-3.3 to +13.3) |
| moonshotai/Kimi-K3.1-Pro | 47/60 | 51/60 | +6.7 (+1.7 to +13.3) | +8.3 (+1.7 to +16.7) |

Claude used low adaptive reasoning and Anthropic's native JSON output. Modal used its qualified direct configuration. Codex used isolated sessions. Serving differences limit interpretations of general intelligence.
