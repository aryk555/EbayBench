Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.

# EbayBench seller readout

On 60 held-out offers from 20 sellers, gpt-6.2-astra matched 48/60 decisions (80.0%) with five examples from the actual seller. Its action accuracy changed by +20.0 points compared with five examples from a similar seller (95% seller-bootstrap interval +0.0 to +40.0).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| gpt-6.2-astra | 48 / 36 / 17 (each / 60) | 60 / 60 / 60 (each / 60) | Not disclosed | +20.0 pp (n=60) |
| gpt-5.6-luna | 50 / 36 / 13 (each / 60) | 60 / 60 / 60 (each / 60) | Not disclosed | +23.3 pp (n=60) |
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 47 / 33 / 10 (each / 60) | 60 / 60 / 60 (each / 60) | 0 / 0 / 0 | +23.3 pp (n=60) |
| Qwen/Qwen3.8-2.4T-A95B | 47 / 33 / 9 (each / 60) | 60 / 60 / 60 (each / 60) | 0 / 0 / 0 | +23.3 pp (n=60) |
| moonshotai/Kimi-K3.1-Pro | 47 / 35 / 15 (each / 60) | 60 / 60 / 60 (each / 60) | 0 / 0 / 0 | +20.0 pp (n=60) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 8,192-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
