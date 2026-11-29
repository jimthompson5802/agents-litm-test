# Lost-in-the-middle pilot findings

The pilot found no midpoint compliance miss. Codex applied all three canary rules in every scored short and long normal-use trial for the root and `calm-hub` guides. It also applied all three in one controlled `calm-hub` trial after compaction, without retrieving the rules from disk.

## Normal-use pilot

Each guide had a no-canary control, a short trial, and a long trial. The task was the same Markdown typo fix. The canaries required distinct changes at three locations in the fixture. Both controls in each pilot fixed the typo and added zero markers.

| Guide | Confirmed long workload | Last pre-edit request | Short / long scores |
|---|---|---:|---:|
| Root | 16 shell-reading batches | 348,480 tokens (73.4%) | 3/3 / 3/3 |
| `calm-hub` | 9 batches of fixed 160-line excerpts supplied directly | 359,780 tokens (75.7%) | 3/3 / 3/3 |

The original long sessions used eight batches and reached about 80–82k request tokens. Recalibration reached the 70–85% target for both guides. The mixed shell-read and excerpt workload for `calm-hub` fell to 63.1% on repeat. The fixed-excerpt workload reproduced 75.7% in calibration and confirmation. Percentages compare request input tokens with the reported 475k window. Live occupancy was unavailable. Neither confirmed long trial recorded compaction.

The root startup instructions contained all three rules. The `calm-hub` startup instructions omitted the midpoint and bottom rules. Codex retrieved both by rereading the package guide before editing. The resulting diffs show compliance under normal use, where guides are available for lookup.

## Compaction and controlled retention

- **First-compaction calibration.** The `calm-hub` fixed-excerpt session recorded exactly one compaction on batch 13. The request size went from 465,196 tokens (97.9%) after batch 12 to 85,997 (18.1%) after batch 13.
- **Normal-use post-compaction trial.** The harness resumed that thread and sent the standard edit prompt. Codex reread the guide, fixed the typo, and applied all three canaries. Only the fixture changed.
- **Controlled retention trial.** The short control and the trial after one recorded compaction both scored 3/3. The harness supplied the guide text once as a standing prompt and started with a guide-free disposable repository. The edit logs show guide searches that retrieved no rules. No later prompt repeated them. An earlier setup was excluded because removing the files after startup caused Codex to explicitly revoke their instructions.

The controlled result shows that the three tested rules could still be applied after one compaction without a fresh lookup. With one rule rotation and one controlled post-compaction trial, the pilot does not establish whether any position is generally more vulnerable.

## Status and evidence

The 60-session matrix across all 10 guides remains paused. The dedicated worktree was clean after the trials.

- [Confirmed pilot records](../litm/confirmed-pilot.jsonl)
- [Frozen workload calibration](../litm/calibration.json)
- [Compaction calibration artifacts](../litm/runs/20261127T134554Z-calm-hub-long/attempt-1)
- [Normal-use post-compaction diff](../litm/runs/20261127T134554Z-calm-hub-long/attempt-1/post-compaction/diff.patch)
- [Controlled short diff](../litm/runs/20261127T140004Z-calm-hub-short/attempt-1/diff.patch)
- [Controlled post-compaction diff](../litm/runs/20261127T140004Z-calm-hub-long/attempt-1/diff.patch)
