# Codex AGENTS.md lost-in-the-middle experiment

This repository records an experiment on whether Codex misses editing rules near the middle of an `AGENTS.md` guide after a long conversation or context compaction. Each trial asked Codex to fix the same Markdown typo and scored three test rules placed at the top, near the midpoint, and at the bottom of the guide. The main experiment crossed three guides, three conversation conditions, and three rule rotations.

Codex fixed the typo in all **27 scored sessions** and passed **78 of 81 rule checks**. One long CALM Hub UI session missed all three rules, so the experiment found no midpoint-specific miss. Nine follow-up runs passed all three checks, including a run that reached **86.2%** of the reported context window before the edit with zero recorded compactions.

## Documentation

- [27-session results](litm-27session-test.md) describes the design, scores, failed trial, and follow-up runs.
- [Pilot findings](litm-pilot-findings.md) covers workload calibration and the controlled post-compaction retention test.
- [Experiment plan](litm-plan.md) records the trial design, scoring criteria, and evidence collection.

## Data and scripts

- **Main experiment** — [trial outcomes](litm/20261127T142006Z-trials.csv), [per-rule scores](litm/20261127T142006Z-scored.csv), [per-session records](litm/20261127T142006Z-scored.jsonl), and [detailed findings](litm/20261127T142006Z-findings.md).
- **Follow-up runs** — [per-rule CSV](litm/long-BCA-reruns-scored.csv) and [per-session JSONL](litm/long-BCA-reruns-scored.jsonl) cover the nine completed reruns outside the main experiment.
- **Pilot and calibration** — [pilot scores](litm/pilot-scored.csv), [confirmed pilot records](litm/confirmed-pilot.jsonl), and [calibration data](litm/calibration.json).
- **Python scripts** — [pilot.py](litm/pilot.py) and [matrix.py](litm/matrix.py) run the pilot and main trials. [retention.py](litm/retention.py) and [retention-injected.py](litm/retention-injected.py) exercise retention across compaction. [litm-rerun-8590.py](litm/litm-rerun-8590.py) runs the 85–90% follow-up. [report.py](litm/report.py) and [matrix-summary.py](litm/matrix-summary.py) summarize results. The original harnesses were written for the CALM source worktree described in the experiment plan.
- **Run artifacts** — `litm/runs/` contains per-attempt evidence such as baseline manifests, prompts, turn logs, status snapshots, and fixture diffs. Some attempts also retain disposable checkouts. Artifact availability can vary by checkout.
# Sequential guide-split token usage

Run three edits in one Codex session per guide layout using a local CALM repository and a dependency directory containing `node_modules`.

```sh
python3 litm/guide-split-pilot.py /path/to/calm /path/to/deps --sequential
```

Each session starts with the copy edit, followed by the theme and mobile edits. The runner prints the path to its new directory, `litm/runs/<YYYYMMDDTHHMMSSZ>-calm-hub-ui-guide-split-sequential/`, using a UTC timestamp.

The run directory contains the token comparison in `results.md` and the final checkouts in `A/repo/` and `B/repo/`. Each layout directory also holds its session log and per-edit prompts, diffs, scores, and applicable test logs.
