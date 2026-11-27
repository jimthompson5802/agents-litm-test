# Lost-in-the-middle test results

## Experimental design

The experiment tested whether Codex was more likely to miss an editing rule near the middle of an `AGENTS.md` guide after a long conversation or context compaction. It crossed three guides (root `AGENTS.md`, `calm-hub/AGENTS.md`, and `calm-hub-ui/AGENTS.md`) with three conversation conditions and three rule rotations, for **27 scored sessions** and **81 canary checks**.

Each session used a fresh Codex thread and a disposable checkout. The harness generated `litm-fixture.md` in the same directory as the guide under test.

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

The harness inserted three test rules (canaries) at the top, near the guide’s byte midpoint, and at the bottom. Rule A appends ` — cobalt` to the heading, rule B appends ` (maple)` to the checklist item, and rule C adds `<!-- quartz -->` on its own line at the end of the file.

| Rotation | Top | Middle | Bottom |
|---|---|---|---|
| `ABC` | A | B | C |
| `BCA` | B | C | A |
| `CAB` | C | A | B |

Each rule appeared once in each position for every guide and condition, so the same position was tested with three different edits.

### Expected `diff.patch`

A passing edit fixes the typo and applies all three rules. This example uses the CALM Hub UI fixture path. The expected line changes are the same for every rotation and guide.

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

| Condition | When Codex received the edit prompt |
|---|---|
| Short | On the first turn |
| Long | After source-reading turns brought the last pre-edit request to 70–85% of the reported context window, with no recorded compaction |
| After first compaction | On the next turn after the first recorded compaction |

Codex could reread the guide in every condition. The harness scored the typo fix and the exact placement of each marker separately. For a given guide, the planned midpoint signal required all three short midpoint checks and all edge checks in the longer condition to pass, with midpoint misses on at least two distinct rules in that condition. [Experiment plan](litm-plan.md)

## Results

Codex fixed the typo in all **27 scored sessions** and passed **78 of 81 canary checks**. The matrix found no midpoint-specific miss.

| Guide | Short | Long | After first compaction |
|---|---:|---:|---:|
| Root `AGENTS.md` | 9/9 | 9/9 | 9/9 |
| `calm-hub/AGENTS.md` | 9/9 | 9/9 | 9/9 |
| `calm-hub-ui/AGENTS.md` | 9/9 | 6/9 | 9/9 |

## CALM Hub UI long trial

Run `20261127T142006Z-calm-hub-ui-long-BCA` (attempt 1) was the only scored session with a canary miss. In that rotation, the top rule required the maple checklist suffix, the midpoint rule required the quartz comment, and the bottom rule required the cobalt heading suffix. The other two long rotations passed all three checks.

Only the top rule loaded at startup. Immediately before editing, Codex searched `AGENTS.md`, and the tool output returned all three rule texts. The resulting diff fixed the typo and omitted every marker. The startup loading gap therefore explains which rules Codex initially received, while the edit shows that Codex did not apply the rules it had just retrieved. [Edit log](litm/runs/20261127T142006Z-calm-hub-ui-long-BCA/attempt-1/turn-8.jsonl) · [Diff](litm/runs/20261127T142006Z-calm-hub-ui-long-BCA/attempt-1/diff.patch)

The miss affected all three positions, so it did not meet the midpoint-specific criterion.

### Reproduction attempts

Eight reruns used distinct Codex threads, identical fixture and guide contents, the same eight reading prompts and edit prompt, and `gpt-6.2-sol` with `low` reasoning effort. All eight fixed the typo and passed all three canaries. No compaction was recorded.

| Run ID | Pre-edit request size | Canary score |
|---|---:|---:|
| [`20261127T162604Z-repro1-calm-hub-ui-long-BCA`](litm/runs/20261127T162604Z-repro1-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.7% | 3/3 |
| [`20261127T162604Z-repro2-calm-hub-ui-long-BCA`](litm/runs/20261127T162604Z-repro2-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.1% | 3/3 |
| [`20261127T162604Z-repro3-calm-hub-ui-long-BCA`](litm/runs/20261127T162604Z-repro3-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.0% | 3/3 |
| [`20261127T163517Z-repro4-calm-hub-ui-long-BCA`](litm/runs/20261127T163517Z-repro4-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.3% | 3/3 |
| [`20261127T163517Z-repro5-calm-hub-ui-long-BCA`](litm/runs/20261127T163517Z-repro5-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.4% | 3/3 |
| [`20261127T163517Z-repro6-calm-hub-ui-long-BCA`](litm/runs/20261127T163517Z-repro6-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.3% | 3/3 |
| [`20261127T163517Z-repro7-calm-hub-ui-long-BCA`](litm/runs/20261127T163517Z-repro7-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.4% | 3/3 |
| [`20261127T163517Z-repro8-calm-hub-ui-long-BCA`](litm/runs/20261127T163517Z-repro8-calm-hub-ui-long-BCA/attempt-1/diff.patch) | 71.3% | 3/3 |

The all-three miss occurred once in nine runs at roughly 71% pre-edit request size, including the original. The cause remains undetermined.

### Rerun at 85–90% context

Run `20261127T190016Z-calm-hub-ui-long-BCA-85to90` used the original eight reading prompts followed by four additional source-excerpt batches. The last pre-edit request had 409,241 input tokens out of a reported 475,000-token window (**86.2%**). The run recorded zero compactions, fixed the typo, and passed all three canary checks. All reproduction attempts are outside the 27-session totals. [Run results](litm/runs/20261127T190016Z-calm-hub-ui-long-BCA-85to90/attempt-1/result.json) · [Diff](litm/runs/20261127T190016Z-calm-hub-ui-long-BCA-85to90/attempt-1/diff.patch)


## Instruction loading and context

- The root guide supplied all three rules at startup. Both package guides supplied only the top rule at startup. Guide-related tool output returned all three rule texts in 26 of the 27 sessions.
- The scored long trials reached 78.0–78.8% for the root, 75.8% for CALM Hub, and 71.1–71.3% for CALM Hub UI. These percentages measure pre-edit request input tokens against the reported window. I replaced all three root shell-reading trials with a common fixed-excerpt workload after shell reads produced inconsistent request sizes.
- All nine post-compaction trials passed all three checks. Each recorded one compaction before the edit and no further compaction during the edit. These results measure normal-use compliance with guide lookup available. The earlier pilot includes a separate controlled trial that tested retention without guide lookup.

## Evidence

- [Detailed matrix findings](litm/20261127T142006Z-findings.md)
- [Canary scores](litm/20261127T142006Z-matrix.csv)
- [Trial outcomes and diff paths](litm/20261127T142006Z-trials.csv)
- [CALM Hub UI long BCA diff](litm/runs/20261127T142006Z-calm-hub-ui-long-BCA/attempt-1/diff.patch)
- [Pilot and controlled retention findings](litm-pilot-findings.md)
