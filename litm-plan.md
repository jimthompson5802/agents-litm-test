# Lost-in-the-middle test

Use the lost-in-the-middle-test worktree. Pin its source commit and the normal Codex runtime settings. Prepare independent Git copies under sandbox/litm/runs, with a committed fixture and canary baseline. Verify a clean tree before each fresh thread.

Place three independent rules at the top, nearest safe paragraph break to the byte midpoint, and bottom of the guide under test. The rules append cobalt to the heading, append maple to the checklist item, and place a quartz comment on the last line. Rotate ABC, BCA, and CAB. Short trials start with the typo edit. Long trials read fixed batches of source and test ranges in one thread before receiving the same edit prompt. Record rereads, live occupancy, and compaction where observable.

## Main run

The completed root and CALM Hub pilots are recorded in [the pilot findings](litm-pilot-findings.md). The main run covers only `AGENTS.md`, `calm-hub/AGENTS.md`, and `calm-hub-ui/AGENTS.md`. Run rotations ABC, BCA, and CAB for each guide in all three conditions.

| Condition | Edit timing | Scored sessions |
|---|---|---:|
| Short | Edit on the first turn | 9 |
| Long | Edit after the last request reaches 70–85% of the reported context window, with no recorded compaction | 9 |
| Post-compaction | Edit on the next turn after the first recorded compaction in the same thread | 9 |
| **Total** | **3 guides × 3 conditions × 3 rotations** | **27** |

In all three conditions, Codex fixes the spelling typo in the same fixture for the guide under test. Paths are relative to the disposable repository root.

| Guide under test | File edited in short, long, and post-compaction sessions |
|---|---|
| `AGENTS.md` | `litm-fixture.md` |
| `calm-hub/AGENTS.md` | `calm-hub/litm-fixture.md` |
| `calm-hub-ui/AGENTS.md` | `calm-hub-ui/litm-fixture.md` |

The harness inserts canaries into the guide before the session. The edit prompt is identical across conditions and targets only the fixture. Allow normal guide rereading and record it where observable. In the post-compaction condition, use fixed 160-line source excerpts and check the rollout log after each batch. Stop adding batches as soon as the log records compaction. Confirm that exactly one compaction occurred before the edit and record any additional compaction during the edit separately.

Interleave trials in a seeded order. Retry infrastructure failures once in a fresh copy and thread, retaining both records. Keep calibration and retries outside the count of 27 scored sessions and 81 canary observations. Stop for authorization before starting the main run.

Collect JSONL attempt records, CSV observations, prompts, logs, status and diffs. Score exact placement and task completion separately. Report unknown delivery and occupancy explicitly. Treat verified omissions as loading failures. Examine compaction and rereads separately. Compare each padded condition separately with the short control. Flag a midpoint signal if all three short midpoint rules and all edge rules in the padded condition pass, with at least two midpoint misses across distinct rules in that condition. Repeat flagged cells and confirm on a representative code task before evaluating guide changes.

## Longer workload calibration

Use the final pre-edit model request's input tokens divided by its reported context window as the calibration measure. This is a request-size measure and live occupancy is recorded separately if available. Aim for 70–85% with no recorded compaction. Use batches of 12 fixed file ranges in groups of up to four per shell read. Reuse the confirmed root and CALM Hub workloads. Calibrate CALM Hub UI with fixed 160-line source excerpts and freeze its workload before scoring. Verify the target and compaction status for each long trial. Report attempts outside the target separately. Retain the pilot and calibration records separately.

The confirmed root workload uses 16 shell-reading batches. The confirmed calm-hub workload uses nine fixed batches of source excerpts supplied directly as turn input. Mixed shell reads and excerpts did not reproduce the target reliably for calm-hub. See sandbox/litm/calibration.json and sandbox/litm/confirmed-pilot.jsonl.
