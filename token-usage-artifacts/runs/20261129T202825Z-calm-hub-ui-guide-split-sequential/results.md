# CALM Hub UI sequential token usage

Each edit row shows usage for that turn. Total input includes cached input.

| Task | Layout | Total input | Cached input | Uncached input | Output | Requests | Score |
|---|---|---:|---:|---:|---:|---:|---|
| copy | A | 106,959 | 77,056 | 29,903 | 261 | 4 | Pass |
| copy | B | 99,772 | 88,064 | 11,708 | 217 | 4 | Pass |
| copy | B − A | -7,187 | +11,008 | -18,195 | -44 | +0 | |
| theme | A | 136,014 | 126,976 | 9,038 | 546 | 4 | Pass |
| theme | B | 283,908 | 269,312 | 14,596 | 783 | 8 | Pass |
| theme | B − A | +147,894 | +142,336 | +5,558 | +237 | +4 | |
| mobile | A | 376,012 | 355,584 | 20,428 | 2,885 | 8 | Pass |
| mobile | B | 325,924 | 313,984 | 11,940 | 2,285 | 7 | Fail |
| mobile | B − A | -50,088 | -41,600 | -8,488 | -600 | -1 | |
| full | A | 618,985 | 559,616 | 59,369 | 3,692 | 16 | Pass |
| full | B | 709,604 | 671,360 | 38,244 | 3,285 | 19 | Fail |
| full | B − A | +90,619 | +111,744 | -21,125 | -407 | +3 | |
