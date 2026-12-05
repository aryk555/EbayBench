# EbayBench seller readout

On 345 held-out offers from 115 sellers, gpt-6.2-astra matched 265/345 decisions (76.8%) with five examples from the actual seller. Its action accuracy changed by +15.7 points compared with five examples from a similar seller (95% seller-bootstrap interval +8.7 to +22.6).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| gpt-6.2-astra | 265 / 211 / 131 (each / 345) | 345 / 345 / 345 (each / 345) | Not disclosed | +15.7 pp (n=345) |
| gpt-5.6-luna | 265 / 209 / 85 (each / 345) | 345 / 345 / 345 (each / 345) | Not disclosed | +16.2 pp (n=345) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 210 / 164 / 26 (each / 345) | 240 / 215 / 107 (each / 345) | 105 / 130 / 238 | +6.5 pp (n=170) |
| Qwen/Qwen3.8-2.4T-A95B | 199 / 155 / 21 (each / 345) | 226 / 197 / 135 (each / 345) | 119 / 148 / 210 | +6.8 pp (n=147) |
| moonshotai/Kimi-K3.1-Pro | 212 / 175 / 65 (each / 345) | 250 / 237 / 249 (each / 345) | 95 / 108 / 96 | +9.7 pp (n=186) |
| zai-org/GLM-5.3-Flash | 238 / 187 / 84 (each / 345) | 308 / 298 / 313 (each / 345) | 30 / 46 / 32 | +15.7 pp (n=268) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
