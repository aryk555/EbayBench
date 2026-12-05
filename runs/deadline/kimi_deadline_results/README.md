# EbayBench seller readout

On 345 held-out offers from 115 sellers, moonshotai/Kimi-K3.1-Pro matched 212/345 decisions (61.4%) with five examples from the actual seller. Its action accuracy changed by +10.7 points compared with five examples from a similar seller (95% seller-bootstrap interval +3.5 to +18.0).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| moonshotai/Kimi-K3.1-Pro | 212 / 175 / 65 (each / 345) | 250 / 237 / 249 (each / 345) | 95 / 108 / 96 | +9.7 pp (n=186) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
