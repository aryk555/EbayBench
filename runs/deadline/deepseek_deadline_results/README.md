# EbayBench seller readout

On 345 held-out offers from 115 sellers, deepseek-ai/DeepSeek-V4.1-Flash-1017 matched 210/345 decisions (60.9%) with five examples from the actual seller. Its action accuracy changed by +13.3 points compared with five examples from a similar seller (95% seller-bootstrap interval +6.7 to +20.0).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| deepseek-ai/DeepSeek-V4.1-Flash-1017 | 210 / 164 / 26 (each / 345) | 240 / 215 / 107 (each / 345) | 105 / 130 / 238 | +6.5 pp (n=170) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
