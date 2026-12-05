# Screenshot action-choice pilot

How much of a screenshot probe's strict score can come from following the response format? This pilot uses eight archived screenshots from four games. For each screenshot, both models saw the same objective, controls, four action descriptions and two option orders. The second order reverses the first. The four options and the gold action were fixed before either run.

The replay harness used RSIGames-Play's `environment.observe()` at runtime revision `d2f41087712c637572a967fc68cccc38c58cb64b` and presented its actions as A–D. The prompt asked for exactly one capital letter. Each model completed the original order before the reversed order. RGB images were downscaled to fit within 640 × 448 using Lanczos resampling. Each backend received one warm-up request and could generate up to 12 tokens per request.

| Configuration | Exact format | Strict correct | Correct leading label | Median | P95 | Peak GPU memory |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-VL-4B-Instruct, BF16 | 7/16 | 6/16 | 14/16 | 94.8 ms | 199.6 ms | 9,160 MiB |
| Qwen4-35B-A3B, Q4_K_M with BF16 projector | 14/16 | 12/16 | 14/16 | 365.5 ms | 3,650.2 ms | 22,450 MiB |

The strict score requires the response to equal the gold label after whitespace trimming. The format column counts every single valid label, even when the selected label is wrong. The leading-label diagnostic accepts a single label or a label followed by a period, horizontal whitespace and text, such as `C. Press Space`. It measures the label at the start of the response. The accompanying text can express a different intention, so the diagnostic leaves the strict score intact.

In this pilot, eight 4B replies and two Qwen4 replies had a correct leading label plus extra text. Both models named the gold label in 14 responses, while Qwen4 returned the exact requested format more often.

| Game | Original 4B | Original Qwen4 | Reversed 4B | Reversed Qwen4 |
| --- | ---: | ---: | ---: | ---: |
| asteroid_capitalist | 1/3 | 3/3 | 1/3 | 2/3 |
| blarglike | 1/1 | 1/1 | 1/1 | 1/1 |
| cavebots | 1/1 | 1/1 | 0/1 | 1/1 |
| off_line | 1/3 | 1/3 | 0/3 | 2/3 |

The two timed configurations ran sequentially on the same RTX 4090. Qwen3-VL-4B used Transformers 5.12.1 and PyTorch 2.12.1+cu126 with greedy decoding and model revision `ebb281ec70b05090aa6165b016eac8ec08e71b17`. Qwen4 used llama.cpp b12974 at temperature zero with model and projector revision `139730111990ae9f6dee8c4660d15a3b7a127c95` and the per-layer token embeddings on the CPU.

Latency covers the request through its complete response and includes the local HTTP path for llama.cpp. P95 uses nearest rank, which is the slowest request at this sample size. Peak memory comes from per-process 100 ms GPU sampling after loading. The fixed order also means the latency groups include the effects of running first or second. The observations cover single-action text responses on eight distinct images. Full-game outcomes and native tool calls have their own evaluation protocols.

## Recompute the archived results

From the repository root, run `python benchmarks/screenshot_choices.py` with Python 3.12. It reads the [paired response fixture](data/screenshot-choice-pilot.json) and prints overall and per-game, per-order metrics. The fixture contains source-image hashes for case identity, frozen gold labels, raw replies, measured durations and the sampled peak GPU memory. This offline check recomputes the report from those records. A fresh model run would also require the source screenshots, prompts and model environment.

For future text-choice probes, record strict correctness, valid format, and the leading-label diagnostic side by side. Keep the original response and gold label so reviewers can check each denominator.
