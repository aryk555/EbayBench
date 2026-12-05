# EbayBench seller readout

On 60 held-out offers from 20 sellers, moonshotai/Kimi-K3.1-Pro matched 39/60 decisions (65.0%) with five examples from the actual seller. Its action accuracy changed by +10.0 points compared with five examples from a similar seller (95% seller-bootstrap interval -10.0 to +30.0).

## Strict accuracy and output completion

Every invalid terminal output counts as an incorrect prediction. A model can score differently across histories because it finishes a different number of valid answers or because its completed predictions differ.

| Model | Strict correct, real / similar / none | Valid outputs, real / similar / none | Invalid by token cap, real / similar / none | Real minus similar on valid pairs |
|---|---|---|---|---|
| moonshotai/Kimi-K3.1-Pro | 39 / 33 / 10 (each / 60) | 45 / 45 / 46 (each / 60) | 15 / 15 / 14 | +14.3 pp (n=35) |

Both generations must have schema-valid terminal output for a case to enter this post-hoc comparison. Dropping cases based on model output changes the population. The strict preregistered scores remain primary.

The reports list per-action recall, counter-price denominators, paired intervals, two real offers selected after scoring and source receipts. Hosted runs used a 1,024-token generation cap. Codex isolated sessions used low reasoning effort and did not expose a terminal reason.

[Two-page brief](report.pdf) · [Accuracy graph](accuracy.png) · [Full results](report.md) · [Output completion and pair sensitivity](output_diagnostics.json) · [Source proofs](source_proof.json)
