# Token usage and cost

Final full-dataset run that produced the submitted `output.csv`: **500 requests**, 500 completed, wall time 2.3 s.

Provider: **Google Gemini API** (`generativelanguage.googleapis.com`). Prices are list prices per 1M tokens: `gemini-3.5-flash-lite` $0.25 in / $1.50 out; `gemma-4-26b-a4b-it` $0.00 in / $0.00 out; `gemini-3.5-flash` $1.50 in / $9.00 out; `gemini-3.1-flash-lite` $0.25 in / $1.50 out. Output tokens include thinking tokens.

Calls served from the local response cache are counted with their original token usage so the report reflects the full cost of producing this output from scratch. The run used Google AI Studio free-tier quotas (actual spend $0.00); the cost column shows what the same tokens would cost at paid list prices.

## Per model

| Provider | Model | Calls | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Google | `gemini-3.1-flash-lite` | 117 | 402,532 | 48,230 | 450,762 | $0.17 |
| Google | `gemini-3.5-flash` | 31 | 49,522 | 43,908 | 93,430 | $0.47 |
| Google | `gemini-3.5-flash-lite` | 715 | 2,829,413 | 300,910 | 3,130,323 | $1.16 |
| Google | `gemma-4-26b-a4b-it` | 1 | 2,929 | 251 | 3,180 | $0.00 |
| **All** | | **864** | **3,284,396** | **393,299** | **3,677,695** | **$1.80** |

## Per purpose

| Model | Purpose | Calls | Input tokens | Output tokens |
| --- | --- | ---: | ---: | ---: |
| `gemini-3.1-flash-lite` | interpret_request | 117 | 402,532 | 48,230 |
| `gemini-3.5-flash` | creative_inspection | 31 | 49,522 | 43,908 |
| `gemini-3.5-flash-lite` | creative_inspection | 46 | 77,978 | 19,214 |
| `gemini-3.5-flash-lite` | interpret_request | 169 | 562,577 | 60,337 |
| `gemini-3.5-flash-lite` | write_plan | 500 | 2,188,858 | 221,359 |
| `gemma-4-26b-a4b-it` | interpret_request | 1 | 2,929 | 251 |

## Averages

- Requests in the run: **500**
- Average tokens per request: **7,355** (6,569 input, 787 output)
- Average model calls per request: **1.73**
- Estimated total cost: **$1.80**
- Estimated cost per request: **$0.0036**

Creative inspection runs once per unique media file (cached by content hash) and is shared by every request that uses the asset, so it is amortised across requests in the averages above.

## Evaluator (LLM judge, not part of the agent run)

| Model | Calls | Input tokens | Output tokens | Est. cost (USD) |
| --- | ---: | ---: | ---: | ---: |
| `gemini-3.1-flash-lite` | 120 | 131,990 | 8,405 | $0.05 |
