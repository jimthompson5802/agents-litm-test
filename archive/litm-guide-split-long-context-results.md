# CALM Hub UI long-context token costs

A uses the unmodified package guide. B uses the topic guides. Each session performs one edit after replaying archived source-excerpt prompts. The 40% warm-up uses turns 00–05, and the 80% warm-up also uses turns 07–12. The earlier experiment's midpoint edit is omitted.

Costs are Standard API equivalents. The short-context rates per million tokens are $2 uncached, $0.10 cached, $2.50 cache writes, and $10 output. Above 272,000 input tokens in one request, input and cache rates double and output costs $15. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol)

## Cost comparison

| Target | Task | A edit | B edit | Edit B − A | Warm-up B − A | Full B − A | Score A / B |
|---|---|---:|---:|---:|---:|---:|---|
| Fresh | copy | $0.03114 | $0.05689 | +0.02575 | — | — | Pass / Pass |
| Fresh | theme | $0.06760 | $0.06965 | +0.00205 | — | — | Pass / Pass |
| Fresh | mobile | $0.14174 | $0.13201 | -0.00973 | — | — | Fail / Pass |
| 40% | copy | $0.07900 | $0.05944 | -0.01956 | -0.00029 | -0.01985 | Pass / Pass |
| 40% | theme | $0.12860 | $0.10285 | -0.02575 | +0.00050 | -0.02525 | Pass / Pass |
| 40% | mobile | $0.31405 | $0.16510 | -0.14895 | -0.00086 | -0.14981 | Pass / Pass |
| 80% | copy | $0.22646 | $0.22584 | -0.00062 | +0.00073 | +0.00010 | Pass / Pass |
| 80% | theme | $0.36548 | $0.66704 | +0.30156 | -0.00670 | +0.29486 | Pass / Pass |
| 80% | mobile | $0.94634 | $1.00595 | +0.05961 | +0.00047 | +0.06008 | Pass / Pass |

## Raw counts

| Target | Task | Guide | Actual context | Compactions before edit | Phase | Total input | Cached input | Uncached input | Cache writes | Output | Requests | Long requests | Cost USD |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 40% | copy | A | 39.18% | 0 | warmup | 778,906 | 606,208 | 172,698 | 0 | 843 | 6 | 0 | 0.41445 |
| 40% | copy | A | 39.18% | 0 | edit | 745,841 | 744,704 | 1,137 | 0 | 226 | 4 | 0 | 0.07900 |
| 40% | copy | A | 39.18% | 0 | full | 1,524,747 | 1,350,912 | 173,835 | 0 | 1,069 | 10 | 0 | 0.49345 |
| 40% | copy | B | 39.17% | 0 | warmup | 778,743 | 605,952 | 172,791 | 0 | 798 | 6 | 0 | 0.41416 |
| 40% | copy | B | 39.17% | 0 | edit | 559,039 | 558,208 | 831 | 0 | 196 | 3 | 0 | 0.05944 |
| 40% | copy | B | 39.17% | 0 | full | 1,337,782 | 1,164,160 | 173,622 | 0 | 994 | 9 | 0 | 0.47360 |
| 40% | theme | A | 39.17% | 0 | warmup | 778,722 | 605,952 | 172,770 | 0 | 797 | 6 | 0 | 0.41411 |
| 40% | theme | A | 39.17% | 0 | edit | 979,832 | 966,272 | 13,560 | 0 | 485 | 5 | 0 | 0.12860 |
| 40% | theme | A | 39.17% | 0 | full | 1,758,554 | 1,572,224 | 186,330 | 0 | 1,282 | 11 | 0 | 0.54270 |
| 40% | theme | B | 39.17% | 0 | warmup | 778,798 | 605,952 | 172,846 | 0 | 832 | 6 | 0 | 0.41461 |
| 40% | theme | B | 39.17% | 0 | edit | 774,104 | 762,880 | 11,224 | 0 | 411 | 4 | 0 | 0.10285 |
| 40% | theme | B | 39.17% | 0 | full | 1,552,902 | 1,368,832 | 184,070 | 0 | 1,243 | 10 | 0 | 0.51745 |
| 40% | mobile | A | 39.17% | 0 | warmup | 778,816 | 606,208 | 172,608 | 0 | 827 | 6 | 0 | 0.41411 |
| 40% | mobile | A | 39.17% | 0 | edit | 2,404,489 | 2,381,312 | 23,177 | 0 | 2,956 | 12 | 0 | 0.31405 |
| 40% | mobile | A | 39.17% | 0 | full | 3,183,305 | 2,987,520 | 195,785 | 0 | 3,783 | 18 | 0 | 0.72815 |
| 40% | mobile | B | 39.16% | 0 | warmup | 778,539 | 605,952 | 172,587 | 0 | 748 | 6 | 0 | 0.41325 |
| 40% | mobile | B | 39.16% | 0 | edit | 1,164,343 | 1,151,232 | 13,111 | 0 | 2,375 | 6 | 0 | 0.16510 |
| 40% | mobile | B | 39.16% | 0 | full | 1,942,882 | 1,757,184 | 185,698 | 0 | 3,123 | 12 | 0 | 0.57834 |
| 80% | copy | A | 76.90% | 0 | warmup | 2,641,644 | 2,288,896 | 352,748 | 0 | 1,474 | 12 | 4 | 1.27689 |
| 80% | copy | A | 76.90% | 0 | edit | 1,096,771 | 1,095,808 | 963 | 0 | 230 | 3 | 3 | 0.22646 |
| 80% | copy | A | 76.90% | 0 | full | 3,738,415 | 3,384,704 | 353,711 | 0 | 1,704 | 15 | 7 | 1.50336 |
| 80% | copy | B | 76.92% | 0 | warmup | 2,642,163 | 2,289,664 | 352,499 | 0 | 1,565 | 12 | 4 | 1.27762 |
| 80% | copy | B | 76.92% | 0 | edit | 1,097,001 | 1,096,064 | 937 | 0 | 192 | 3 | 3 | 0.22584 |
| 80% | copy | B | 76.92% | 0 | full | 3,739,164 | 3,385,728 | 353,436 | 0 | 1,757 | 15 | 7 | 1.50346 |
| 80% | theme | A | 77.33% | 0 | warmup | 2,644,331 | 2,289,920 | 354,411 | 0 | 1,597 | 12 | 4 | 1.28539 |
| 80% | theme | A | 77.33% | 0 | edit | 1,513,705 | 1,498,880 | 14,825 | 0 | 427 | 4 | 4 | 0.36548 |
| 80% | theme | A | 77.33% | 0 | full | 4,158,036 | 3,788,800 | 369,236 | 0 | 2,024 | 16 | 8 | 1.65087 |
| 80% | theme | B | 76.93% | 0 | warmup | 2,642,467 | 2,289,920 | 352,547 | 0 | 1,649 | 12 | 4 | 1.27869 |
| 80% | theme | B | 76.93% | 0 | edit | 3,008,012 | 2,993,408 | 14,604 | 0 | 663 | 8 | 8 | 0.66704 |
| 80% | theme | B | 76.93% | 0 | full | 5,650,479 | 5,283,328 | 367,151 | 0 | 2,312 | 20 | 12 | 1.94573 |
| 80% | mobile | A | 76.91% | 0 | warmup | 2,641,762 | 2,288,896 | 352,866 | 0 | 1,501 | 12 | 4 | 1.27761 |
| 80% | mobile | A | 76.91% | 0 | edit | 4,163,220 | 4,144,000 | 19,220 | 0 | 2,711 | 11 | 11 | 0.94634 |
| 80% | mobile | A | 76.91% | 0 | full | 6,804,982 | 6,432,896 | 372,086 | 0 | 4,212 | 23 | 15 | 2.22395 |
| 80% | mobile | B | 76.91% | 0 | warmup | 2,642,016 | 2,289,152 | 352,864 | 0 | 1,553 | 12 | 4 | 1.27807 |
| 80% | mobile | B | 76.91% | 0 | edit | 4,508,749 | 4,492,032 | 16,717 | 0 | 2,712 | 12 | 12 | 1.00595 |
| 80% | mobile | B | 76.91% | 0 | full | 7,150,765 | 6,781,184 | 369,581 | 0 | 4,265 | 24 | 16 | 2.28403 |

The desktop score compares the original render block through the end of its component. The initial scorer compared through the end of the file, which incorrectly rejected a preserved desktop block followed by a new mobile helper. Archived scores use the corrected comparison.

[Session artifacts](../litm/guide-split-pilot-artifacts/long-context/)
