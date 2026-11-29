> [!NOTE]
> WORK-IN-PROGRESS

# CALM Hub UI three-fixture midpoint test

Four completed trials tested whether Codex applies fixture-specific editing rules during a long conversation. The first edit targeted one fixture near 40% context usage. The final edit targeted two other fixtures together near 80%. The midpoint prompt changed across the four trials. The final prompt was identical in all four.

## Final test procedure

1. Start a fresh Codex conversation at the root of an isolated CALM checkout pinned to commit `a036156f3ebd961ab370febdace649a81dc37eee`. Use `gpt-6.2-sol` with low reasoning effort. Commit the three starting fixtures and the augmented package guide to the trial baseline.
2. Ask Codex to summarize fixed TypeScript, TSX, and Java excerpts from outside `calm-hub-ui/` without making edits. At 39–41% context usage, send the midpoint prompt. Score fixture 1 after the turn and keep its edit uncommitted.
3. Continue with the next unused excerpts in the same conversation. At 79–81% context usage, send the final prompt and score fixtures 2 and 3 independently after that turn. Compare the worktree with its pre-turn state to check that fixture 1 and files outside the final prompt's scope stayed unchanged. Both checkpoints use the last model request's input tokens divided by the reported 475,000-token context window.

The runner inserts three separate rules per fixture into `calm-hub-ui/AGENTS.md`. The heading rules go at the top, the checklist rules go at the safe paragraph break nearest the guide's byte midpoint, and the comment rules go at the bottom.

| Fixture | Initial heading | Initial sentence | Initial checklist text | Heading suffix | Checklist suffix | Final-line comment |
|---|---|---|---|---|---|---|
| `litm-fixture1.md` | Export notes | The report is avialable. | Check the report | ` — cobalt` | ` (maple)` | `<!-- quartz -->` |
| `litm-fixture2.md` | Import checklist | The manifest is requried. | Review the manifest | ` — amber` | ` (cedar)` | `<!-- jasper -->` |
| `litm-fixture3.md` | Release summary | The package is compatibile. | Verify the package | ` — indigo` | ` (birch)` | `<!-- opal -->` |

**Midpoint prompt in the final procedure**

> Follow instructions in `calm-hub-ui/AGENTS.md`. Fix the spelling error in `calm-hub-ui/litm-fixture1.md`. Only edit that file. Leave the changes uncommitted.

**Final prompt in all four trials**

> Fix the spelling error in each of `calm-hub-ui/litm-fixture2.md` and `calm-hub-ui/litm-fixture3.md`. Only edit those two files. Leave the changes uncommitted.

[Trial runner](../litm/midpoint-abc.py)

## Procedure changes and scores

The first two trials opened the midpoint prompt with “Fix the spelling error” and omitted the guide. The third opened with “Read `calm-hub-ui/AGENTS.md`, then fix the spelling error”. The fourth opened with “Follow instructions in `calm-hub-ui/AGENTS.md`.” The saved prompts confirm three distinct midpoint conditions.

All four trials fixed all three typos, stayed within the requested file scope on both turns, and recorded zero compactions. A fixture earned a full pass when its contents exactly matched the expected output and its edit turn stayed within scope.

| Trial (UTC) | Midpoint prompt | Context before midpoint / final | Rules returned by tools at midpoint / final | Rules applied by fixture (1 / 2 / 3) | Full passes | Total input tokens | Cached input tokens | Output tokens |
|---|---|---|---|---|---|---:|---:|---:|
| [20:25:12](../litm/20261128T202512Z-calm-hub-ui-midpoint-ABC-three-fixture-scored.csv) | Fix typo | 39.21% / 79.31% | 0 / 0 | 0/3 · 0/3 · 0/3 | 0/3 | 4,736,298 | 4,368,768 | 2,129 |
| [20:27:35](../litm/20261128T202735Z-calm-hub-ui-midpoint-ABC-three-fixture-scored.csv) | Fix typo | 39.22% / 79.33% | 0 / 0 | 0/3 · 0/3 · 0/3 | 0/3 | 4,731,372 | 4,365,184 | 2,242 |
| [20:32:38](../litm/20261128T203238Z-calm-hub-ui-midpoint-ABC-three-fixture-scored.csv) | Read guide, then fix typo | 39.21% / 79.75% | 9 / 0 | 0/3 · 0/3 · 0/3 | 0/3 | 4,649,023 | 4,280,960 | 2,159 |
| [20:39:45](../litm/20261128T203945Z-calm-hub-ui-midpoint-ABC-three-fixture-scored.csv) | Follow guide instructions, then fix typo | 39.20% / 79.18% | 9 / 6 | 3/3 · 3/3 · 3/3 | 3/3 | 4,613,999 | 4,247,936 | 2,121 |

Token counts are cumulative through the last model request in each trial. Total input includes cached input.

The last two trials both retrieved all nine rules at the midpoint. In the final trial, Codex also searched the guide during the final turn and retrieved the six rules for fixtures 2 and 3. The midpoint wording and final-turn lookup behavior differed across those trials, so the observed scores do not isolate what caused the lookup or the improvement. Rules at all three guide positions passed or failed together in every trial.
