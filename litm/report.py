import csv
import json
from pathlib import Path
import re
import sys

out = Path(__file__).resolve().parent
experiment = sys.argv[1]
rows = [d for line in (out / "attempts.jsonl").read_text().splitlines()
        if (d := json.loads(line))["experiment_id"] == experiment and d["phase"] != "calibration"]
sessions = Path.home() / ".codex/sessions"
records = []
observations = []
for row in rows:
    thread = row["thread_id"]
    path = next(sessions.rglob(f"*{thread}.jsonl"), None) if thread else None
    events = [json.loads(line) for line in path.read_text().splitlines()] if path else []
    contexts = [d["payload"] for d in events if d["type"] == "turn_context"]
    if contexts:
        row.update(model=contexts[0].get("model"), reasoning_effort=contexts[0].get("effort"))
    assembled = [(i, c["text"]) for i, d in enumerate(events, 1)
                 if d["type"] == "response_item" and d["payload"].get("role") == "user"
                 for c in d["payload"].get("content", []) if "# AGENTS.md instructions for " in c.get("text", "")]
    repo = out / row["artifacts"] / "repo"
    combined = "\n".join(text for _, text in assembled)
    headers = re.findall(r"^# AGENTS\.md instructions for (.*)$", combined, re.M)
    # Only report a verified omission when the rollout includes the target guide's scope.
    target_scope = str((repo / row["instruction_file"]).parent)
    marks = ("Append ` — cobalt`", "Append ` (maple)`", "Add `<!-- quartz -->`")
    for item in row["canaries"]:
        mark = marks["ABC".index(item["rule_id"])]
        offset = combined.find(mark)
        item.update(delivery="verified_present" if offset >= 0 else
                    ("verified_absent" if target_scope in headers else "unknown"),
                    assembled_byte_offset=len(combined[:offset].encode()) if offset >= 0 else None,
                    delivery_evidence=f"rollout lines {[i for i, _ in assembled]}" if assembled else None)
        observations.append({**{k: row[k] for k in ("trial_id", "attempt", "condition", "instruction_file")}, **item})
    rereads = []
    for log in sorted((out / row["artifacts"]).glob("turn-*.jsonl")):
        for i, line in enumerate(log.read_text().splitlines(), 1):
            event = json.loads(line)
            item = event.get("item", {})
            if event.get("type") == "item.completed" and "AGENTS.md" in item.get("command", ""):
                rereads.append(f"{log.name}:{i}")
    count = sum(d["type"] == "compacted" or d["payload"].get("type") == "context_compacted" for d in events)
    compacted = count > 0
    turns = [i for i, d in enumerate(events) if d["type"] == "turn_context"]
    prior = events[:turns[-1]] if len(turns) > 1 and row["outcome"] == "completed" else []
    counts = [d["payload"]["info"] for d in prior if d["type"] == "event_msg"
              and d["payload"].get("type") == "token_count" and d["payload"].get("info")]
    last = counts[-1] if counts else {}
    row["workload"].update(compaction_count=count if events else None, compaction="observed" if compacted else "verified_absent" if events else "unknown",
                           rereads=rereads if events else None,
                           last_pre_edit_request_input_tokens=last.get("last_token_usage", {}).get("input_tokens"),
                           context_budget=last.get("model_context_window"))
    row["rollout"] = str(path) if path else None
    row["instruction_scope_headers"] = headers
    records.append(row)
(out / f"{experiment}-scored.jsonl").write_text("".join(json.dumps(row) + "\n" for row in records))
if observations:
    with (out / f"{experiment}-scored.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(observations[0]))
        writer.writeheader()
        writer.writerows(observations)
for row in records:
    print(row["trial_id"], row["outcome"], row["model"], row["task"],
          [(c["delivery"], c["placement_correct"]) for c in row["canaries"]], row["workload"],
          row["instruction_scope_headers"])
