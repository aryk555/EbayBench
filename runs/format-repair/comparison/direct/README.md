# Original versus direct responses

The original 1,024-token run and the corrected 8,192-token direct run used the same offers and historical examples. The correction enforces a response schema and increases the output allowance. This configuration also requests disabled thinking. The separate 4,096-token experiment estimates the effect of changing only the allowance. The 60 offers are nested inside the 345. The 2,934-offer cohort is independent.

| Offers | Model | History | Valid, before → after | Correct, before → after | Change, pp (95% seller interval) |
|---:|---|---|---:|---:|---:|
| 60 | deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 43/60 → 60/60 | 38/60 → 47/60 | +15.0 (+6.7 to +23.3) |
| 60 | deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 35/60 → 60/60 | 30/60 → 33/60 | +5.0 (-3.3 to +13.3) |
| 60 | deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 21/60 → 60/60 | 5/60 → 10/60 | +8.3 (+0.0 to +16.7) |
| 60 | Qwen/Qwen3.8-2.4T-A95B | own5 | 39/60 → 60/60 | 36/60 → 47/60 | +18.3 (+10.0 to +26.7) |
| 60 | Qwen/Qwen3.8-2.4T-A95B | matched5 | 33/60 → 60/60 | 27/60 → 33/60 | +10.0 (+1.7 to +18.3) |
| 60 | Qwen/Qwen3.8-2.4T-A95B | none | 29/60 → 60/60 | 3/60 → 9/60 | +10.0 (+3.3 to +18.3) |
| 60 | moonshotai/Kimi-K3.1-Pro | own5 | 45/60 → 60/60 | 39/60 → 47/60 | +13.3 (+6.7 to +20.0) |
| 60 | moonshotai/Kimi-K3.1-Pro | matched5 | 45/60 → 60/60 | 33/60 → 35/60 | +3.3 (-3.3 to +10.0) |
| 60 | moonshotai/Kimi-K3.1-Pro | none | 46/60 → 60/60 | 10/60 → 15/60 | +8.3 (+1.7 to +16.7) |
| 345 | deepseek-ai/DeepSeek-V4.1-Flash-1017 | own5 | 240/345 → 345/345 | 210/345 → 245/345 | +10.1 (+5.5 to +15.1) |
| 345 | deepseek-ai/DeepSeek-V4.1-Flash-1017 | matched5 | 215/345 → 345/345 | 164/345 → 191/345 | +7.8 (+2.9 to +12.5) |
| 345 | deepseek-ai/DeepSeek-V4.1-Flash-1017 | none | 107/345 → 345/345 | 26/345 → 71/345 | +13.0 (+9.3 to +17.4) |
| 345 | Qwen/Qwen3.8-2.4T-A95B | own5 | 226/345 → 345/345 | 199/345 → 259/345 | +17.4 (+13.0 to +22.0) |
| 345 | Qwen/Qwen3.8-2.4T-A95B | matched5 | 197/345 → 345/345 | 155/345 → 193/345 | +11.0 (+7.0 to +15.4) |
| 345 | Qwen/Qwen3.8-2.4T-A95B | none | 135/345 → 345/345 | 21/345 → 66/345 | +13.0 (+8.7 to +17.7) |
| 345 | moonshotai/Kimi-K3.1-Pro | own5 | 250/345 → 345/345 | 212/345 → 252/345 | +11.6 (+7.5 to +15.9) |
| 345 | moonshotai/Kimi-K3.1-Pro | matched5 | 237/345 → 345/345 | 175/345 → 206/345 | +9.0 (+5.5 to +12.8) |
| 345 | moonshotai/Kimi-K3.1-Pro | none | 249/345 → 345/345 | 65/345 → 90/345 | +7.2 (+3.8 to +11.0) |
| 2,934 | Qwen/Qwen3.8-2.4T-A95B | own5 | 1852/2934 → 2934/2934 | 1567/2934 → 2155/2934 | +20.0 (+18.3 to +21.8) |
| 2,934 | Qwen/Qwen3.8-2.4T-A95B | matched5 | 1818/2934 → 2934/2934 | 1373/2934 → 1825/2934 | +15.4 (+13.8 to +17.0) |
| 2,934 | Qwen/Qwen3.8-2.4T-A95B | none | 1099/2934 → 2934/2934 | 218/2934 → 647/2934 | +14.6 (+13.2 to +16.1) |
| 2,934 | moonshotai/Kimi-K3.1-Pro | own5 | 2115/2934 → 2934/2934 | 1710/2934 → 2143/2934 | +14.8 (+13.1 to +16.4) |
| 2,934 | moonshotai/Kimi-K3.1-Pro | matched5 | 2083/2934 → 2934/2934 | 1472/2934 → 1813/2934 | +11.6 (+10.2 to +13.1) |
| 2,934 | moonshotai/Kimi-K3.1-Pro | none | 1951/2934 → 2934/2934 | 609/2934 → 912/2934 | +10.3 (+9.0 to +11.7) |

The JSON includes the change in the real-minus-similar advantage and the number of previously invalid answers that became correct. Invalid first responses count as incorrect in both configurations.
