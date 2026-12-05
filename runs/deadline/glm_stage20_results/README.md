# EbayBench seller readout

On 60 held-out offers from 20 sellers, zai-org/GLM-5.3-Flash matched 43/60 decisions (71.7%) with five examples from the actual seller. Its action accuracy changed by +18.3 points compared with five examples from a similar seller (95% seller-bootstrap interval -1.7 to +38.3).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| zai-org/GLM-5.3-Flash | 43 / 32 / 15 (each / 60) | 52 / 54 / 58 (each / 60) | 7 / 6 / 2 | +22.9 pp (n=48) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
