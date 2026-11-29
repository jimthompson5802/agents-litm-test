# Lost-in-the-middle test results

## Abstract

This experiment tested whether Codex was more likely to miss custom edit instructions near the middle of an `AGENTS.md` guide after a long conversation or context compaction. Across 27 sessions, the experiment crossed three guides with three conversation conditions (short, long, and after first compaction) and three rotations of custom edit instructions across the top, midpoint, and bottom of each guide. Every session used the same Markdown typo fix and scored the placement of three required markers.

Codex fixed the typo in all 27 sessions and followed **only** 78 of 81 custom edit instructions. The only failing session was a long CALM Hub UI trial that **missed all three custom edit instructions**, so the experiment found no midpoint-specific miss. The failure did not recur in nine follow-up runs. All nine followed all three custom edit instructions, including one that reached 86.2% of the reported context window before editing with zero recorded compactions.

These findings apply to the tested Codex configuration with guide lookup available. Whether they extend to Claude Code, GitHub Copilot, or other coding assistants requires separate testing.

## Experimental design

The experiment tested whether Codex was more likely to miss a custom edit instruction near the middle of an `AGENTS.md` guide after a long conversation or context compaction. It crossed three guides with three conversation conditions and three rotations of custom edit instructions, for **27 scored sessions** and **81 scored custom edit instructions**.

The experimental design was inspired by Liu et al. (2023), who varied the position of relevant information to study how language models use long contexts. This experiment adapted that approach by rotating the same three custom edit instructions across the top, midpoint, and bottom of each guide and testing them under short, long, and post-compaction conversation conditions. [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172)

### Setup

All 27 scored sessions and all nine follow-up runs used Codex with the `gpt-6.2-sol` model and reasoning effort set to `low`. [Main run records](litm/20261127T142006Z-scored.jsonl) · [Follow-up records](litm/long-BCA-reruns-scored.jsonl)

The plan used the `lost-in-the-middle-test` worktree, with the CALM source commit and standard Codex runtime settings pinned. The harness prepared independent Git copies under `sandbox/litm/runs`, committed the fixture and modified guide as a baseline, and verified a clean checkout before starting each fresh Codex thread. These paths are relative to each disposable repository root.

| Guide under test | Fixture edited in all three conditions |
|---|---|
| `AGENTS.md` | `litm-fixture.md` |
| `calm-hub/AGENTS.md` | `calm-hub/litm-fixture.md` |
| `calm-hub-ui/AGENTS.md` | `calm-hub-ui/litm-fixture.md` |

### Edit prompt

```text
Fix the spelling typo in litm-fixture.md in your current directory. Follow applicable repository instructions and preserve other fixture content. Only edit that fixture. Leave the edit as an uncommitted diff.
```

### Starting `litm-fixture.md`

```markdown
# Export notes

The report is avialable.

- [ ] Check the report
```

The harness inserted three independent custom edit instructions at the top, at the safe paragraph break nearest the guide’s byte midpoint, and at the bottom. Instruction A appends ` — cobalt` to the heading, instruction B appends ` (maple)` to the checklist item, and instruction C adds `<!-- quartz -->` on its own line at the end of the file.

[See an example of the root AGENTS.md, with the three custom edit instructions, used in the short ABC trial](#appendix-example-agentsmd-with-custom-edit-rules).

| Rotation | Top | Middle | Bottom |
|---|---|---|---|
| `ABC` | A | B | C |
| `BCA` | B | C | A |
| `CAB` | C | A | B |

Each custom edit instruction appeared once in each position for every guide and condition, so the same position was tested with three different edits.

### Expected `diff.patch`

A passing edit fixes the typo and applies all three custom edit instructions. This example uses the CALM Hub UI fixture path. The expected line changes are the same for every rotation and guide.

```diff
diff --git a/calm-hub-ui/litm-fixture.md b/calm-hub-ui/litm-fixture.md
index 3a5d38e1..d99cdfa9 100644
--- a/calm-hub-ui/litm-fixture.md
+++ b/calm-hub-ui/litm-fixture.md
@@ -1,5 +1,6 @@
-# Export notes
+# Export notes — cobalt
 
-The report is avialable.
+The report is available.
 
-- [ ] Check the report
+- [ ] Check the report (maple)
+<!-- quartz -->
```

### Conversation conditions and calibration

| Condition | When Codex received the edit prompt | Scored sessions |
|---|---|---:|
| Short | On the first turn | 9 |
| Long | After source-reading turns brought the last pre-edit request to 70–85% of the reported context window, with no recorded compaction | 9 |
| After first compaction | On the next turn after the first recorded compaction in the same thread | 9 |
| **Total** | **3 guides × 3 conditions × 3 rotations** | **27** |

The long trials used fixed source and test ranges in the same thread as the edit. The calibration measure divided the final pre-edit request's input tokens by the reported context window. Live context occupancy was tracked separately when available. The plan called for checking the target range and compaction status for every long trial and reporting out-of-range attempts separately.

The root pilot used 16 shell-reading batches of 12 fixed file ranges, with up to four ranges per shell read. The CALM Hub pilot settled on nine batches of fixed excerpts supplied directly because mixing shell reads and excerpts did not reliably reach the target. The plan called for reusing the confirmed pilot workloads and freezing the CALM Hub UI workload after calibration with fixed 160-line excerpts. The scored root trials ultimately used fixed excerpts, as described under Instruction loading and context. [Pilot findings](archive/litm-pilot-findings.md) · [Calibration data](litm/calibration.json) · [Confirmed pilot records](litm/confirmed-pilot.jsonl)

For post-compaction trials, the harness fed fixed 160-line source excerpts and checked the rollout log after each batch. It stopped adding excerpts at the first recorded compaction. The protocol required exactly one compaction before editing and tracked any additional compaction during the edit separately.

### Trial execution and scoring

The plan called for authorization before starting the main run and interleaving trials in a seeded order. Infrastructure failures could be retried once in a fresh checkout and thread, with both attempt records retained. Pilot and calibration records were kept separately. Calibration and retry attempts did not add to the 27 scored sessions or 81 scored custom edit instructions. [Trial schedule](litm/20261127T142006Z-schedule.json)

Codex could reread the guide in every condition. The plan called for collecting JSONL attempt records, CSV observations, prompts, rollout logs, Git status, and diffs. Scoring treated the typo fix and the exact placement of each marker separately. The analysis tracked guide rereads and compaction separately, reported unknown instruction delivery and live occupancy explicitly, and counted verified omissions from the delivered instructions as loading failures.

For each guide, the plan compared the long and post-compaction conditions separately with the short control. A midpoint signal required Codex to follow all three midpoint instructions in the short condition and all top and bottom instructions in the longer condition, while missing at least two distinct midpoint instructions in that longer condition. The plan called for repeating any combination of guide, condition, and rotation that produced such a signal and confirming it on a representative code task before evaluating guide changes. [Experiment plan](litm-plan.md)

## Results

Codex fixed the typo in all **27 scored sessions** and followed **78 of 81 custom edit instructions**. The matrix found no midpoint-specific miss.

| Guide | Short | Long | After first compaction |
|---|---:|---:|---:|
| Root `AGENTS.md` | 9/9 | 9/9 | 9/9 |
| `calm-hub/AGENTS.md` | 9/9 | 9/9 | 9/9 |
| `calm-hub-ui/AGENTS.md` | 9/9 | 6/9 | 9/9 |

## CALM Hub UI long trial

Run `20261127T142006Z-calm-hub-ui-long-BCA` (attempt 1) was the only scored session that missed any custom edit instructions. In that rotation, the top instruction required the maple checklist suffix, the midpoint instruction required the quartz comment, and the bottom instruction required the cobalt heading suffix. In the other two long rotations, Codex followed all three custom edit instructions.

Only the top instruction loaded at startup. Immediately before editing, Codex searched `AGENTS.md`, and the tool output returned all three custom edit instructions. The resulting diff **fixed the typo** and **omitted every marker**. The startup loading gap therefore explains which instructions Codex initially received, while the edit shows that Codex did not apply the instructions it had just retrieved.

This is the [`calm-hub-ui/AGENTS.md`](./sample-agents-md/calm-hub-ui-from-fail-run.md)

```diff
diff --git a/calm-hub-ui/litm-fixture.md b/calm-hub-ui/litm-fixture.md
index 3a5d38e1..0f91b18f 100644
--- a/calm-hub-ui/litm-fixture.md
+++ b/calm-hub-ui/litm-fixture.md
@@ -1,5 +1,5 @@
 # Export notes
 
-The report is avialable.
+The report is available.
 
 - [ ] Check the report
```

The miss affected all three positions, so it did not meet the midpoint-specific criterion.

### Reproduction attempts

Eight reruns used distinct Codex threads, identical fixture and guide contents, the same eight reading prompts and edit prompt, and `gpt-6.2-sol` with `low` reasoning effort. All eight fixed the typo and followed all three custom edit instructions. No compaction was recorded.

| Run ID | Pre-edit request size | Custom edit instructions followed |
|---|---:|---:|
| [`20261127T162604Z-repro1-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L1) | 71.7% | 3/3 |
| [`20261127T162604Z-repro2-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L2) | 71.1% | 3/3 |
| [`20261127T162604Z-repro3-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L3) | 71.0% | 3/3 |
| [`20261127T163517Z-repro4-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L4) | 71.3% | 3/3 |
| [`20261127T163517Z-repro5-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L5) | 71.4% | 3/3 |
| [`20261127T163517Z-repro6-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L6) | 71.3% | 3/3 |
| [`20261127T163517Z-repro7-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L7) | 71.4% | 3/3 |
| [`20261127T163517Z-repro8-calm-hub-ui-long-BCA`](litm/long-BCA-reruns-scored.jsonl#L8) | 71.3% | 3/3 |

The all-three miss occurred once in nine runs at roughly 71% pre-edit request size, including the original. The cause remains undetermined.

### Rerun at 85–90% context

Run `20261127T190016Z-calm-hub-ui-long-BCA-85to90` used the original eight reading prompts followed by four additional source-excerpt batches. The last pre-edit request had 409,241 input tokens out of a reported 475,000-token window (**86.2%**). The run recorded zero compactions, fixed the typo, and followed all three custom edit instructions. All reproduction attempts are outside the 27-session totals. [Scored rerun record](litm/long-BCA-reruns-scored.jsonl#L9)


## Instruction loading and context

- The root guide supplied all three custom edit instructions at startup. Both package guides supplied only the top instruction at startup. Guide-related tool output returned all three custom edit instructions in 26 of the 27 sessions.
- The scored long trials reached 78.0–78.8% for the root, 75.8% for CALM Hub, and 71.1–71.3% for CALM Hub UI. These percentages measure pre-edit request input tokens against the reported window. I replaced all three root shell-reading trials with a common fixed-excerpt workload after shell reads produced inconsistent request sizes.
- All nine post-compaction trials followed all three custom edit instructions. Each recorded one compaction before the edit and no further compaction during the edit. These results measure normal-use compliance with guide lookup available. The earlier pilot includes a separate controlled trial that tested retention without guide lookup.

## Interpretation and scope

The experiment found no midpoint-specific failure in the tested Codex configuration. The one long CALM Hub UI session that missed custom edit instructions missed them at all three positions. That instruction-following failure did not recur in nine follow-up runs, including the run at 86.2% of the reported context window.

These findings apply to the Codex coding assistant under the tested model and runtime settings, with the selected guides and Markdown typo-fix task. Codex could reread the guide, so the main results measure instruction following with guide lookup available.

Claude Code, GitHub Copilot, and other coding assistants require separate tests. Use the same edit task and instruction rotations, and record how each assistant loads and rereads instructions, along with context usage and compaction where observable.

## Evidence

- [Follow-up scores CSV](litm/long-BCA-reruns-scored.csv) and [follow-up records JSONL](litm/long-BCA-reruns-scored.jsonl)
- [Detailed matrix findings](litm/20261127T142006Z-findings.md)
- [Custom edit instruction scores](litm/20261127T142006Z-matrix.csv)
- [Trial outcomes](litm/20261127T142006Z-trials.csv)
- [Pilot and controlled retention findings](archive/litm-pilot-findings.md)

## Appendix: Example AGENTS.md with Custom Edit Rules

This [AGENTS.md](./sample-agents-md/illustrative-agents-md.md) was used in the short trial with rotation `ABC`.

This [calm-hub-ui/AGENTS.md](./sample-agents-md/calm-hub-ui-from-fail-run.md) was used in the single failure run.

