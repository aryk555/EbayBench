# EbayBench

Can a language model use a real eBay seller’s earlier manually negotiated offers to predict that seller’s next action and counter price? A correct action matches the human reply.

## Current status

On the first 60 offers from 20 sellers, five real-seller examples gave Astra 48/60 correct, Luna 50/60, DeepSeek 38/60 and Qwen 36/60. With five examples from a similar seller, the same models scored 36, 36, 30 and 27. DeepSeek and Qwen frequently reached the 1,024-token limit. The larger audited cohorts cover 3,279 distinct offers from 1,093 sellers. [Four-model results and graph](runs/deadline/stage20_four_models_results/) · [Two-page report](runs/deadline/stage20_four_models_results/report.pdf) · [69-second video](docs/demo-stage20.mp4) · [Research pitch and limitations](docs/research-brief.md) · [Hosted inference and scoring](benchmark/hosted.md).

The complete [99-seller Astra pilot](pilots/results.html) and [20-seller paired Astra–Luna comparison](pilots/model_comparison/checkpoint_results.json) are archived. On 99 sellers Astra scored 73/99 with the real seller’s history, 68/99 with a similar seller’s history, and 48/99 with no history. The personal-history gain over the similar seller was +5.1 percentage points (seller-bootstrap 95% interval −5.1 to +16.2). The web Qwen pilot has two isolated responses and no score. See the [pilot report](pilots/report.pdf).

Full-trial status is tracked in [runs/full/status.json](runs/full/status.json). The [protocol](docs/full-trial-plan.pdf) describes 2,000 new sellers, three distinct test listings per seller, a primary history of five examples, a 500-seller nested 20-example comparison, six model slots, and 126,000 planned predictions. Past pilot results do not count toward this total. The answer key is held apart from inference inputs. Upstream archives and credentials stay outside the repository.

## Data

Backus, Blake, Larsen & Tadelis, *Sequential Bargaining in the Field: Evidence from Millions of Online Bargaining Interactions* (2020). [NBER dataset](https://www.nber.org/research/data/best-offer-sequential-bargaining) · [Authors’ source files and codebook](https://back.nber.org/appendix/w24306/bargaining/).

[Reproduce the pilots](pilots/README.md) · [Measured data availability at 3, 5, 10, 20 and 50 examples](pilots/full_trial/available_frame.json).
