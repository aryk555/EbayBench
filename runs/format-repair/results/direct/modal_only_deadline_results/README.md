Development-qualified Modal setting: direct, 8,192 total output tokens, enforced JSON schema. Any included Codex results reuse the original isolated calls.

# EbayBench seller readout

On 345 held-out offers from 115 sellers, deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 245/345 decisions (71.0%) with five examples from the actual seller. Its action accuracy changed by +15.7 points compared with five examples from a similar seller (95% seller-bootstrap interval +8.7 to +22.9).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 245 / 191 / 71 (each / 345) | 345 / 345 / 345 (each / 345) | 0 / 0 / 0 | +15.7 pp (n=345) |
| Qwen/Qwen3.8-2.4T-A95B | 259 / 193 / 66 (each / 345) | 345 / 345 / 345 (each / 345) | 0 / 0 / 0 | +19.1 pp (n=345) |
| moonshotai/Kimi-K3.1-Pro | 252 / 206 / 90 (each / 345) | 345 / 345 / 345 (each / 345) | 0 / 0 / 0 | +13.3 pp (n=345) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 8,192-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
