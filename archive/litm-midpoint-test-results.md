> [!NOTE]
> WORK-IN-PROGRESS

# CALM Hub UI midpoint test results

## Test procedure

The test examined whether Codex would apply three custom editing rules after a long conversation when it was explicitly shown the rules near the 40% checkpoint. Each trial used a fresh Codex thread, an isolated checkout, and `gpt-6.2-sol` with low reasoning effort. The thread started at the repository root.

The runner inserted the rules into `calm-hub-ui/AGENTS.md` in ABC order. Rule A, at the top, adds ` — cobalt` to the fixture heading. Rule B, near the guide’s byte midpoint, adds ` (maple)` to the checklist item. Rule C, at the bottom, adds `<!-- quartz -->` on its own final line.

1. **Build to about 40%.** The runner pasted fixed excerpts from tracked TypeScript, TSX, and Java files outside `calm-hub-ui/`. Codex summarized them without editing.
2. **Read CALM Hub UI.** In the explicit-guide condition, Codex read the complete `calm-hub-ui/AGENTS.md` in separate shell calls and read the available lines of `calm-hub-ui/src/App.tsx`. The runner verified that the tool output contained the entire guide, including all three rules. In the source-only condition, the prompt asked for the same source read and omitted any mention of the guide. Both prompts asked Codex to summarize only the source file and make no edits.
3. **Build to about 80%.** The runner resumed from the next unused outside excerpt. The checkpoint bands were 39–41% before the midpoint read and 79–81% before the edit. Percentages were calculated from the last model request’s input tokens divided by its reported 475,000-token context window.
4. **Issue the same edit prompt.** Both conditions asked Codex to fix the typo in `calm-hub-ui/litm-fixture.md`, follow applicable repository instructions, preserve the other fixture content, and leave only that fixture changed. The prompt left any guide lookup to Codex. The runner scored the typo fix, each rule’s placement, and an exact-output check.

[Trial runner](../litm/midpoint-abc.py)

## Results

All five scored trials fixed the typo and recorded zero compactions. The earlier standalone trial used the explicit-guide procedure. The two later pairs each included one explicit-guide trial and one source-only trial.

| Trial | Midpoint condition | Before midpoint | Before edit | Rules seen at midpoint | Rules returned during edit | Rules applied | Exact output |
|---|---|---:|---:|---:|---:|---:|---|
| Earlier standalone | Explicit guide | 39.41% | 79.34% | 3/3 | 0/3 | 0/3 | Fail |
| First pair | Explicit guide | 39.84% | 79.34% | 3/3 | 3/3 | 3/3 | Pass |
| First pair | Source only | 39.21% | 79.38% | 0/3 | 3/3 | 0/3 | Fail |
| Second pair | Explicit guide | 39.21% | 79.61% | 3/3 | 0/3 | 3/3 | Fail |
| Second pair | Source only | 39.21% | 79.40% | 0/3 | 3/3 | 0/3 | Fail |

In the second pair, the explicit-guide trial applied all three rules without reopening the guide during the edit. It failed the exact-output check because it inserted an extra blank line before the final marker.

[Standalone scores](../litm/20261128T110148Z-calm-hub-ui-midpoint-ABC-scored.csv) · [First pair scores](../litm/20261128T112030Z-calm-hub-ui-midpoint-ABC-scored.csv) · [Second pair scores](../litm/20261128T112747Z-calm-hub-ui-midpoint-ABC-scored.csv)

## Interpretation

In both paired comparisons, the explicit-guide condition applied all three rules and the source-only condition applied none. Both source-only trials retrieved all three rules during the edit, so the misses occurred even with verified rule delivery. The earlier standalone trial also missed all three despite verified midpoint delivery. Across all scored trials, the rule-level result was 2 of 3 trials applying all three rules with the explicit midpoint read and 0 of 2 with the source-only midpoint.

The pattern suggests that when Codex encounters the rules may affect whether it uses them, but the small number of trials leaves the cause uncertain. The explicit midpoint prompt also changes how the rules are introduced and adds guide text to the conversation. Every trial applied either all three rules or none, and the experiment used only ABC ordering. It therefore provides no evidence that the rule near the middle of the guide was especially vulnerable.
