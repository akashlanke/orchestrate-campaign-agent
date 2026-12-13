# Token usage and cost

Final full-dataset run that produced the submitted `output.csv`: **500 requests**, 500 completed, wall time 1344.3 s.

Provider: **Google Gemini API** (`generativelanguage.googleapis.com`). Prices are list prices per 1M tokens: `gemini-3.5-flash-lite` $0.25 in / $1.50 out; `gemma-4-26b-a4b-it` $0.00 in / $0.00 out; `gemma-4-31b-it` $0.00 in / $0.00 out; `gemini-3.5-flash` $1.50 in / $9.00 out; `gemini-3.1-flash-lite` $0.25 in / $1.50 out. Output tokens include thinking tokens.

Calls served from the local response cache are counted with their original token usage so the report reflects the full cost of producing this output from scratch. The run used Google AI Studio free-tier quotas (actual spend $0.00); the cost column shows what the same tokens would cost at paid list prices.

## Per model

| Provider | Model | Calls | Input tokens | Output tokens | Total tokens | Est. cost (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Google | `gemini-3.1-flash-lite` | 626 | 2,516,302 | 226,130 | 2,742,432 | $0.97 |
| Google | `gemini-3.5-flash` | 31 | 49,522 | 43,908 | 93,430 | $0.47 |
| Google | `gemini-3.5-flash-lite` | 225 | 648,941 | 83,812 | 732,753 | $0.29 |
| Google | `gemma-4-26b-a4b-it` | 4 | 13,231 | 1,446 | 14,677 | $0.00 |
| Google | `gemma-4-31b-it` | 1 | 3,137 | 109 | 3,246 | $0.00 |
| **All** | | **887** | **3,231,133** | **355,405** | **3,586,538** | **$1.73** |

## Per purpose

| Model | Purpose | Calls | Input tokens | Output tokens |
| --- | --- | ---: | ---: | ---: |
| `gemini-3.1-flash-lite` | creative_window_inspection | 14 | 9,403 | 6,651 |
| `gemini-3.1-flash-lite` | interpret_request | 117 | 402,532 | 48,230 |
| `gemini-3.1-flash-lite` | write_plan | 495 | 2,104,367 | 171,249 |
| `gemini-3.5-flash` | creative_inspection | 31 | 49,522 | 43,908 |
| `gemini-3.5-flash-lite` | creative_inspection | 46 | 77,978 | 19,214 |
| `gemini-3.5-flash-lite` | creative_window_inspection | 9 | 5,334 | 3,729 |
| `gemini-3.5-flash-lite` | interpret_request | 169 | 562,577 | 60,337 |
| `gemini-3.5-flash-lite` | write_plan | 1 | 3,052 | 532 |
| `gemma-4-26b-a4b-it` | interpret_request | 1 | 2,929 | 251 |
| `gemma-4-26b-a4b-it` | write_plan | 3 | 10,302 | 1,195 |
| `gemma-4-31b-it` | write_plan | 1 | 3,137 | 109 |

## Averages

- Requests in the run: **500**
- Average tokens per request: **7,173** (6,462 input, 711 output)
- Average model calls per request: **1.77**
- Estimated total cost: **$1.73**
- Estimated cost per request: **$0.0035**

Creative inspection runs once per unique media file (cached by content hash) and is shared by every request that uses the asset, so it is amortised across requests in the averages above.
