# Codex AGENTS.md experiments

## 27-session lost-in-the-middle experiment

This repository records an experiment on whether Codex misses editing rules near the middle of an `AGENTS.md` guide after a long conversation or context compaction. Each trial asked Codex to fix the same Markdown typo and scored three test rules placed at the top, near the midpoint, and at the bottom of the guide. The main experiment crossed three guides, three conversation conditions, and three rule rotations.

Codex fixed the typo in all **27 scored sessions** and passed **78 of 81 rule checks**. One long CALM Hub UI session missed all three rules, so the experiment found no midpoint-specific miss. Nine follow-up runs passed all three checks, including a run that reached **86.2%** of the reported context window before the edit with zero recorded compactions.

Read the [27-session results](litm-27session-test.md) for the design, scores, failed trial, and follow-up runs.

## Guide-split token usage experiment

Five paired runs compared the original CALM Hub UI `AGENTS.md` with a shorter index and seven topic guides. Each layout received the same three edits in one Codex CLI session. The split layout reduced **estimated token cost by 20.5% overall** and passed **14 of 15** edit evaluations. The original guide passed **15 of 15**.

See the [token usage experiment results](token-usage-experiment-results.md) for the cost calculation, per-run results, and guide layout. The [example split guide](token-usage-artifacts/calm-hub-ui/AGENTS.md) and [run artifacts](token-usage-artifacts/runs/) are also available.


## Other Experiments

Write-ups for earlier experiments are in [archive/](archive/).
