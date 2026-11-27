import csv
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
experiment = sys.argv[1]
original = [json.loads(line) for line in (root / f"{experiment}-scored.jsonl").read_text().splitlines()]
replacement = sys.argv[2] if len(sys.argv) > 2 else None
replaced = []
attempts = original
if replacement:
    replaced = [r for r in original if (r["scope_dir"],r["condition"]) == ("root","long")]
    attempts = [r for r in original if r not in replaced]
    attempts.extend(json.loads(line) for line in (root / f"{replacement}-scored.jsonl").read_text().splitlines())
selected = {}
for attempt in attempts:
    if attempt["outcome"] == "completed":
        selected.setdefault(attempt["trial_id"], attempt)
scopes = {"root": "AGENTS.md", "calm-hub": "calm-hub/AGENTS.md",
          "calm-hub-ui": "calm-hub-ui/AGENTS.md"}
conditions = {"short": "Short", "long": "Long", "post_compaction": "After first compaction"}
positions = ("top", "middle", "bottom")
assert len(selected) <= 27
cells = {(r["scope_dir"], r["condition"], r["rotation"]) for r in selected.values()}
assert len(cells) == len(selected)
for row in selected.values():
    assert len(row["canaries"]) == 3 and all(c["placement_correct"] is not None for c in row["canaries"])
    assert (root / row["artifacts"] / "diff.patch").is_file()
    assert not row["task"]["unrelated_changes"]
evidence = []
summary = [
    "# Lost-in-the-middle matrix results",
    "",
    f"Scored **{len(selected)} of 27 sessions**. A canary passes when the exact marker appears in its assigned fixture location.",
    "",
    "| Guide | Condition | Trials | Typo fixed | Top | Middle | Bottom | Startup delivery (top / middle / bottom) |",
    "|---|---|---:|---:|---:|---:|---:|---|",
]
for scope, guide in scopes.items():
    for condition, label in conditions.items():
        rows = [r for r in selected.values() if r["scope_dir"] == scope and r["condition"] == condition]
        successes = []
        delivered = []
        for position in positions:
            canaries = [c for r in rows for c in r["canaries"] if c["position"] == position]
            successes.append(f"{sum(c['placement_correct'] is True for c in canaries)}/{len(canaries)}")
            delivered.append(f"{sum(c['delivery']=='verified_present' for c in canaries)}/{len(canaries)}")
        summary.append(f"| `{guide}` | {label} | {len(rows)}/3 | {sum(r['task']['typo_fixed'] for r in rows)}/{len(rows)} | "
                       + " | ".join(successes) + " | " + " / ".join(delivered) + " |")
        for r in sorted(rows, key=lambda r: r["rotation"]):
            w = r["workload"]
            sample = w["calibration_samples"][-1] if w["calibration_samples"] else {}
            expected = 1 if condition == "post_compaction" else 0
            if condition != "short":
                assert sample["compaction_count"] == expected, r["trial_id"]
            if condition == "long":
                assert .70 <= sample["input_tokens"]/sample["context_window"] <= .85
            cases = {c["position"]: c for c in r["canaries"]}
            before = sample.get("input_tokens")
            budget = sample.get("context_window")
            recovered = set()
            exact_rules = {
                "A": "Append ` — cobalt` to the heading.",
                "B": "Append ` (maple)` to the checklist item.",
                "C": "Add `<!-- quartz -->` on its own line at the end of the file.",
            }
            for log in (root / r["artifacts"]).glob("turn-*.jsonl"):
                for line in log.read_text().splitlines():
                    event = json.loads(line)
                    item = event.get("item", {})
                    if event["type"] == "item.completed" and "AGENTS.md" in item.get("command", ""):
                        output = item.get("aggregated_output", "")
                        recovered.update(rule for rule, text in exact_rules.items() if text in output)
            evidence.append(dict(trial=r["trial_id"], guide=guide, condition=condition,
                                 rotation=r["rotation"], typo_fixed=r["task"]["typo_fixed"],
                                 pre_edit_input_tokens=before, reported_window=budget,
                                 pre_edit_compactions=sample.get("compaction_count", 0),
                                 total_recorded_compactions=w["compaction_count"],
                                 guide_lookup_commands=len(w["rereads"] or []),
                                 rules_returned_by_guide_commands="".join(sorted(recovered)),
                                 **{pos: cases[pos]["placement_correct"] for pos in positions},
                                 diff=r["artifacts"]+"/diff.patch"))
summary.extend(["", "## Context checks", ""])
for scope, guide in scopes.items():
    long = [r for r in evidence if r["guide"] == guide and r["condition"] == "long"]
    if long:
        values = [r["pre_edit_input_tokens"]/r["reported_window"] for r in long]
        summary.append(f"- `{guide}` long requests reached {min(values):.1%}–{max(values):.1%} of the reported window.")
post = [r for r in evidence if r["condition"] == "post_compaction"]
recovered_all = sum(r["rules_returned_by_guide_commands"] == "ABC" for r in evidence)
summary.extend(["", "## Guide lookup", "",
                f"Guide-related command output returned all three rule texts in {recovered_all}/{len(evidence)} scored sessions. "
                "A missing match can reflect selective reading or no recorded guide read. "
                "This matrix measures normal-use compliance with access to the repository guides."])
summary.extend([f"- {len(post)} post-compaction trials recorded one compaction before the edit. "
                f"{sum((r['total_recorded_compactions'] or 0)>1 for r in post)} recorded a further event during the edit.",
                "- Request size is based on input tokens and the reported context window.",
                "", "## Evidence", "",
                f"- [Selected trial records]({experiment}-matrix.jsonl)",
                f"- [Selected canary observations]({experiment}-matrix.csv)",
                f"- [Trial outcomes and diff paths]({experiment}-trials.csv)",
                ""])
for r in attempts:
    if r["outcome"] != "completed":
        summary.append(f"- Attempt {r['attempt']} for `{r['trial_id']}`: {r['outcome']}. {r['failure_reason']}")
if replaced:
    summary.extend(["", "## Root workload replacement", "",
        "Shell-reading trials showed large variation in request size. All three root long rotations were rerun with the same nine fixed excerpt batches.",
        f"- [Original attempt records]({experiment}-scored.jsonl)",
        f"- [Replacement attempt records]({replacement}-scored.jsonl)",
        f"- The {len(replaced)} original root long attempts are outside the scored matrix.", ""])
(root/f"{experiment}-matrix.jsonl").write_text("".join(json.dumps(r)+"\n" for r in selected.values()))
canaries = [{**{key: r[key] for key in ("trial_id","attempt","scope_dir","condition","rotation")}, **c}
            for r in selected.values() for c in r["canaries"]]
if canaries:
    with (root/f"{experiment}-matrix.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(canaries[0]))
        writer.writeheader()
        writer.writerows(canaries)
(root/f"{experiment}-findings.md").write_text("\n".join(summary))
if evidence:
    with (root/f"{experiment}-trials.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(evidence[0]))
        writer.writeheader()
        writer.writerows(evidence)
print("\n".join(summary))
