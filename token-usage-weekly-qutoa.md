# Codex weekly quota token usage

From November 22 to 27, 2026, the weekly quota fell from 100% to 4% remaining. The local Codex logs recorded token usage across 192 sessions during that window. Dates are in New York time.

| Token metric | Total |
|---|---:|
| Input tokens | 190,847,798 |
| Cached input tokens | 177,439,744 |
| Uncached input tokens | 13,408,054 |
| Output tokens | 535,122 |

Cached tokens accounted for 93.0% of total input. The totals sum increases in each session’s cumulative token counters during the quota window.

## ChatGPT Work and Codex Standard rates

All values are **credits per 1 million tokens** for Business and Enterprise/Edu credit-based pricing. [OpenAI Help Center rate card](https://help.openai.com/en/articles/11481834-chatgpt-rate-card-business-enterpriseedu-credit-based-pricing)

| Model | Input | Cached input | Output |
|---|---:|---:|---:|
| GPT-6.2 Astra | 200 | 10 | 1,000 |
| GPT-6.2 Astra Law | 200 | 10 | 1,000 |
| GPT-6.2 Sol | 50 | 2.5 | 250 |
| GPT-6.1 Sol | 50 | 2.5 | 250 |
| GPT-6.1 Terra | 25 | 1.25 | 125 |
| GPT-6 Astra | 250 | 25 | 1,250 |
| GPT-6 Astra Law | 250 | 25 | 1,250 |
| GPT-6 Sol | 50 | 5 | 250 |
| GPT-6 Luna | 2.5 | 0.25 | 12.5 |
| GPT-5.6 Sol | 100 | 10 | 500 |
| GPT-5.6 Terra | 50 | 5 | 300 |
| GPT-5.6 Luna | 5 | 0.5 | 30 |
| GPT-6 Rosalind Research | 250 | 25 | 1,250 |
| GPT-5.5 Rosalind Research | 125 | 12.5 | 625 |
| GPT-5.5 Rosalind Discovery | 125 | 12.5 | 625 |
| Daybreak Red — GPT-6 Cyber (Codex only) | 500 | 50 | 2,500 |
| Daybreak Red — GPT-5.5 Cyber and GPT-5.6 Cyber | 312.5 | 31.25 | 1,875 |
| Daybreak Blue — GPT-5.6 Sol | 100 | 10 | 500 |
| GPT-5.3-Codex | 43.75 | 4.375 | 350 |
| GPT-5.2 | 43.75 | 4.375 | 350 |
| GPT-Image-2 (image) | 200 | 50 | 750 |
| GPT-Image-2 (text) | 125 | 31.25 | 250 |

## Estimated weekly credits at GPT-6.2 Sol Standard rates

The November 22–27, 2026 usage would consume **about 1,247.78 credits** if all tokens were priced at GPT-6.2 Sol Standard rates.

The logged input total includes cached tokens. Subtracting 177,439,744 cached input tokens from 190,847,798 total input tokens leaves 13,408,054 uncached input tokens.

| Token category | Tokens | Credits per 1M tokens | Calculation | Credits |
|---|---:|---:|---|---:|
| Uncached input | 13,408,054 | 50 | 13,408,054 ÷ 1,000,000 × 50 | 670.40270 |
| Cached input | 177,439,744 | 2.5 | 177,439,744 ÷ 1,000,000 × 2.5 | 443.59936 |
| Output | 535,122 | 250 | 535,122 ÷ 1,000,000 × 250 | 133.78050 |
| **Total** | | | | **1,247.78256** |
