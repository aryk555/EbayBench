# EbayBench

Can a language model use a real eBay seller’s earlier manually negotiated offers to predict that seller’s next action and counter price? A correct action matches the human reply.

## Current status

**[Latest progress and completed results](RUN_STATUS.md) · [All scored comparisons](RESULTS.md)**

On the original 345 offers from 115 sellers, knowing whose history it was improved action prediction by **13.3 to 19.1 percentage points** across the first three completed models. Qwen got 259/345 correct, Kimi 252/345 and DeepSeek 245/345. Each saw the same offers and five prior decisions. All 3,105 answers were valid. [Two-page report](runs/format-repair/results/direct/modal_only_deadline_results/report.pdf) · [Exact case scores and examples](runs/format-repair/results/direct/modal_only_deadline_results/README.md).

A separate checkpoint compares seven models on 60 of these offers, including Claude Opus 5.5, Astra, Luna and GLM. Each output is graded against the human seller's actual decision. A separate history-length study tests 5, 10, 15 and 20 decisions on the same 201 offers from 67 sellers. [Scored model checkpoints](RESULTS.md) · [Length experiment](runs/format-repair/history-length/) · [Research pitch and track fit](docs/research-brief.md) · [Response-format checks](docs/output-repair.md).

The complete [99-seller Astra pilot](pilots/results.html) and [20-seller paired Astra–Luna comparison](pilots/model_comparison/checkpoint_results.json) are archived. On 99 sellers Astra scored 73/99 with the real seller’s history, 68/99 with a similar seller’s history, and 48/99 with no history. The personal-history gain over the similar seller was +5.1 percentage points (seller-bootstrap 95% interval −5.1 to +16.2). The web Qwen pilot has two isolated responses and no score. See the [pilot report](pilots/report.pdf).

Full-trial status is tracked in [runs/full/status.json](runs/full/status.json). The [protocol](docs/full-trial-plan.pdf) describes 2,000 new sellers, three distinct test listings per seller, a primary history of five examples, a 500-seller nested 20-example comparison, six model slots, and 126,000 planned predictions. Past pilot results do not count toward this total. The answer key is held apart from inference inputs. Upstream archives and credentials stay outside the repository.

## Data

Backus, Blake, Larsen & Tadelis, *Sequential Bargaining in the Field: Evidence from Millions of Online Bargaining Interactions* (2020). [NBER dataset](https://www.nber.org/research/data/best-offer-sequential-bargaining) · [Authors’ source files and codebook](https://back.nber.org/appendix/w24306/bargaining/).

[Reproduce the pilots](pilots/README.md) · [Measured data availability at 3, 5, 10, 20 and 50 examples](pilots/full_trial/available_frame.json).
