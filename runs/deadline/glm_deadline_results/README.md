# EbayBench seller readout

On 345 held-out offers from 115 sellers, zai-org/GLM-5.3-Flash matched 238/345 decisions (69.0%) with five examples from the actual seller. Its action accuracy changed by +14.8 points compared with five examples from a similar seller (95% seller-bootstrap interval +7.2 to +22.3).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| zai-org/GLM-5.3-Flash | 238 / 187 / 84 (each / 345) | 308 / 298 / 313 (each / 345) | 30 / 46 / 32 | +15.7 pp (n=268) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
