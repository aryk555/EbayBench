# EbayBench seller readout

On 60 held-out offers from 20 sellers, gpt-6.2-astra matched 48/60 decisions (80.0%) with five examples from the actual seller. Its action accuracy changed by +20.0 points compared with five examples from a similar seller (95% seller-bootstrap interval +0.0 to +40.0).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| gpt-6.2-astra | 48 / 36 / 17 (each / 60) | 60 / 60 / 60 (each / 60) | Not disclosed | +20.0 pp (n=60) |
| gpt-5.6-luna | 50 / 36 / 13 (each / 60) | 60 / 60 / 60 (each / 60) | Not disclosed | +23.3 pp (n=60) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 38 / 30 / 5 (each / 60) | 43 / 35 / 21 (each / 60) | 17 / 25 / 39 | +3.4 pp (n=29) |
| Qwen/Qwen3.8-2.4T-A95B | 36 / 27 / 3 (each / 60) | 39 / 33 / 29 (each / 60) | 21 / 27 / 31 | +8.3 pp (n=24) |
| moonshotai/Kimi-K3.1-Pro | 39 / 33 / 10 (each / 60) | 45 / 45 / 46 (each / 60) | 15 / 15 / 14 | +14.3 pp (n=35) |
| zai-org/GLM-5.3-Flash | 43 / 32 / 15 (each / 60) | 52 / 54 / 58 (each / 60) | 7 / 6 / 2 | +22.9 pp (n=48) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
