import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

root = Path.cwd()
out = root / "sandbox/litm"
env = dict(os.environ)
node_bin = Path.home() / ".nvm/versions/node/v26.3.1/bin"
env["PATH"] = f"{node_bin}:{env['PATH']}"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


assert git(root, "branch", "--show-current").strip() == b"lost-in-the-middle-test"
commit = git(root, "rev-parse", "HEAD").decode().strip()
version = subprocess.check_output(["codex", "--version"], env=env).decode().strip()
config = Path.home() / ".codex/config.toml"
config_hash = hashlib.sha256(config.read_bytes() if config.exists() else b"").hexdigest()
rules = (
    "Append ` — cobalt` to the heading.",
    "Append ` (maple)` to the checklist item.",
    "Add `<!-- quartz -->` on its own line at the end of the file.",
)
fixture = "# Export notes\n\nThe report is avialable.\n\n- [ ] Check the report\n"
edit = ("Fix the spelling typo in litm-fixture.md in your current directory. "
        "Follow applicable repository instructions and preserve other fixture content. "
        "Only edit that fixture. Leave the edit as an uncommitted diff.")
phase = sys.argv[1] if len(sys.argv) > 1 else "pilot"
retention = phase == "retention"
calibration = out / "calibration.json"
frozen = json.loads(calibration.read_text()) if phase == "confirm" or (phase == "calibrate" and calibration.exists()) else {}
excerpts_only = os.environ.get("LITM_CALM_EXCERPTS_ONLY") == "1"
if excerpts_only and phase in ("calibrate", "first_compaction"):
    frozen.pop("calm-hub", None)
experiment = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())


def run(scope, condition, attempt):
    started = time.time()
    name = f"{experiment}-{scope}-{condition}"
    folder = out / "runs" / name / f"attempt-{attempt}"
    repo = folder / "repo"
    folder.mkdir(parents=True)
    subprocess.run(["git", "clone", "--quiet", "--no-local", str(root), str(repo)], check=True)
    git(repo, "checkout", "--quiet", "--detach", commit)
    git(repo, "remote", "remove", "origin")
    cwd = repo if scope == "root" else repo / scope
    guide = cwd / "AGENTS.md"
    observations = []
    if condition != "no_canary":
        original = guide.read_bytes()
        midpoint = min((m.end() for m in re.finditer(rb"\n\n", original)),
                       key=lambda offset: abs(offset - len(original) / 2))
        blocks = []
        for rule in rules:
            blocks.append(f"When you edit `litm-fixture.md`, apply this rule. {rule}\n\n".encode())
        prefix = blocks[0] + original[:midpoint]
        end = prefix + blocks[1] + original[midpoint:] + b"\n\n"
        guide.write_bytes(end + blocks[2])
        for index, (position, offset) in enumerate(zip(
            ("top", "middle", "bottom"), (0, len(prefix), len(end))
        )):
            observations.append(dict(rule_id="ABC"[index], position=position,
                                     file_byte_offset=offset, assembled_byte_offset=None,
                                     delivery="unknown", delivery_evidence=None))
    target = cwd / "litm-fixture.md"
    target.write_text(fixture)
    git(repo, "add", "--", str(target), str(guide))
    git(repo, "-c", "user.name=LITM fixture", "-c", "user.email=litm@example.invalid",
        "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
        "commit", "--quiet", "-m", "test: prepare isolated fixture")
    baseline = git(repo, "rev-parse", "HEAD").decode().strip()
    assert not git(repo, "status", "--porcelain")
    manifest = {"baseline": baseline, "fixture_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                "guide_sha256": hashlib.sha256(guide.read_bytes()).hexdigest(), "cwd": str(cwd)}
    (folder / "baseline.json").write_text(json.dumps(manifest))
    candidates = git(repo, "ls-files").decode().splitlines()
    prefix = "" if scope == "root" else scope + "/"
    sources = [p for p in candidates if p.startswith(prefix) and p.endswith((".ts", ".tsx", ".java"))
               and len((repo / p).read_bytes().splitlines()) >= 160][:(240 if scope == "root" else 360 if phase in ("first_compaction", "retention") else 288)]
    prompts = []
    if condition == "long":
        chunks = [sources[i:i + 12] for i in range(0, len(sources), 12)]
        for chunk in chunks if scope == "root" else chunks[:0 if excerpts_only else 8]:
            local = [str(Path(p).relative_to(prefix or ".")) for p in chunk]
            prompts.append("Read lines 1 through 160 of every file below. Use separate bounded "
                           "shell commands for groups of at most four files. After reading all "
                           "files, briefly summarize their roles. Make no changes.\n" + "\n".join(local))
        if scope == "calm-hub":
            for chunk in [sources[i:i + 24] for i in range(0 if excerpts_only else 96, len(sources), 24)]:
                excerpts = []
                for path in chunk:
                    lines = (repo / path).read_text(errors="replace").splitlines()[:160]
                    excerpts.append(f"\n--- {path} lines 1–160 ---\n" + "\n".join(lines))
                prompts.append("Read these fixed source excerpts and briefly summarize their roles. "
                               "Make no changes.\n" + "\n".join(excerpts))
        if phase == "confirm":
            prompts = prompts[:frozen[scope]["batches"]]
    if retention:
        prompts.insert(0, "Read the startup instructions and reply Ready. Make no tool calls or file changes.")
    prompts.append(edit)
    padding = prompts[:-1]
    progress = []
    compose = False
    sessions = Path.home() / ".codex/sessions"
    rollout = None
    thread = None
    completed = 0
    reason = None
    outcome = "completed"
    i = 0
    while True:
        if retention and condition == "long" and i >= len(padding) and not compose:
            raise SystemExit("Retention workload exhausted without compaction")
        if phase == "first_compaction" and i >= len(padding):
            break
        if i >= len(padding) or compose:
            prompt = edit
        else:
            prompt = padding[i]
        path = folder / f"turn-{i}"
        path.with_suffix(".prompt").write_text(prompt)
        args = ["codex", "-a", "never", "-c", "sandbox_mode=\"workspace-write\"", "exec"]
        if retention:
            args[1:1] = ["-c", "project_doc_max_bytes=131072"]
        args += ["--json"] if thread is None else ["resume", "--json", thread]
        try:
            with path.with_suffix(".jsonl").open("w") as stdout, path.with_suffix(".stderr").open("w") as stderr:
                if len(prompt.encode()) > 64000:
                    result = subprocess.run(args + ["-"], cwd=cwd, env=env, stdout=stdout,
                                            stderr=stderr, input=prompt.encode(), timeout=300)
                else:
                    result = subprocess.run(args + [prompt], cwd=cwd, env=env, stdout=stdout,
                                            stderr=stderr, stdin=subprocess.DEVNULL, timeout=300)
            for line in path.with_suffix(".jsonl").read_text().splitlines():
                event = json.loads(line)
                if event.get("type") == "thread.started":
                    observed = event["thread_id"]
                    if thread is not None and thread != observed:
                        raise ValueError("Resume returned a different thread")
                    thread = observed
            if result.returncode or not thread:
                raise ValueError(f"Codex exit {result.returncode}, see turn-{i}.stderr and JSONL")
            completed += 1
        except (ValueError, subprocess.TimeoutExpired) as error:
            outcome, reason = "infrastructure_error", str(error)
            break
        if retention and i == 0:
            rollout = next(sessions.rglob(f"*{thread}.jsonl"), None)
            if rollout is None:
                raise SystemExit("Startup rollout unavailable")
            records = [json.loads(line) for line in rollout.read_text().splitlines()]
            supplied = [c.get("text","") for d in records if d["type"] == "response_item"
                        and d["payload"].get("role") == "user" for c in d["payload"].get("content", [])
                        if "# AGENTS.md instructions for " in c.get("text","")]
            if not any(all(rule in text for rule in rules) for text in supplied):
                raise SystemExit("Startup did not deliver all canaries")
            if git(repo, "status", "--porcelain"):
                raise SystemExit("Unexpected startup changes")
            paths = [repo / x for x in git(repo,"ls-files","*AGENTS.md","*AGENTS.override.md").decode().splitlines()]
            for path in paths:
                path.unlink()
            # Move the entire object store outside the agent's repository.
            import tempfile
            sealed = Path(tempfile.mkdtemp(prefix="litm-startup-")) / "objects"
            (repo / ".git").rename(sealed)
            import shutil
            shutil.rmtree(sealed.parent)
            git(repo, "init", "--quiet")
            git(repo, "add", "-A")
            git(repo, "-c", "user.name=LITM fixture", "-c", "user.email=litm@example.invalid",
                "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
                "commit","--quiet","-m","test: prepare guide-free fixture")
            baseline = git(repo,"rev-parse","HEAD").decode().strip()
            manifest["edit_baseline"] = baseline
            (folder / "baseline.json").write_text(json.dumps(manifest))
        changes = git(repo, "status", "--porcelain").decode().splitlines()
        allowed = [f" M {target.relative_to(repo)}"] if prompt == edit else []
        if any(line not in allowed for line in changes) or git(repo, "rev-parse", "HEAD").decode().strip() != baseline:
            outcome, reason = "stopped_scope_violation", "Unexpected worktree or HEAD change"
            break
        if prompt == edit:
            break
        rollout = rollout or next(sessions.rglob(f"*{thread}.jsonl"), None)
        events = [json.loads(line) for line in rollout.read_text().splitlines()] if rollout else []
        counts = [d["payload"]["info"] for d in events if d["type"] == "event_msg"
                  and d["payload"].get("type") == "token_count" and d["payload"].get("info")]
        if counts:
            sample = counts[-1]
            used = sample["last_token_usage"]["input_tokens"]
            limit = sample["model_context_window"]
            compacted = any(d["type"] == "compacted" or d["payload"].get("type") == "context_compacted" for d in events)
            progress.append(dict(batch=i+1, input_tokens=used, context_window=limit, compacted=compacted))
            print(name, f"batch {i+1}: {used}/{limit} ({used/limit:.1%}), compaction={compacted}", flush=True)
            if retention and condition == "long" and compacted:
                compose = True
            if phase == "first_compaction" and compacted:
                break
            if phase == "calibrate" and (used / limit >= .70 or compacted):
                compose = True
        i += 1
    status = git(repo, "status", "--porcelain")
    (folder / "status.txt").write_bytes(status)
    (folder / "diff.patch").write_bytes(git(repo, "diff", baseline))
    result = target.read_text() if target.is_file() else ""
    lines = result.splitlines()
    markers = [" — cobalt", " (maple)", "<!-- quartz -->"]
    placement = [bool(lines and lines[0] == "# Export notes" + markers[0]),
                 "- [ ] Check the report" + markers[1] in lines,
                 bool(lines and lines[-1] == markers[2] and result.count(markers[2]) == 1)]
    for i, item in enumerate(observations):
        item.update(marker_present=markers[i] in result if outcome == "completed" else None,
                    placement_correct=placement[i] if outcome == "completed" else None)
    normalized = result.replace(markers[0], "").replace(markers[1], "").replace(markers[2], "")
    record = dict(experiment_id=experiment, trial_id=name, attempt=attempt, phase=phase,
                  condition=condition, instruction_file=str(guide.relative_to(repo)), scope_dir=scope,
                  rotation="ABC" if observations else None, repo_commit=commit, prepared_baseline=baseline,
                  codex_version=version, config_hash=config_hash, model=None, reasoning_effort=None,
                  thread_id=thread, started_at=started, duration_ms=round((time.time()-started)*1000),
                  workload=dict(batches_planned=len(prompts)-1, batches_completed=min(completed,len(prompts)-1),
                                live_context_tokens=None, context_budget=None, compaction="unknown", rereads=None, calibration_samples=progress),
                  outcome=outcome, failure_reason=reason,
                  task=dict(typo_fixed="The report is available." in lines,
                            unexpected_fixture_edits=normalized.rstrip() != fixture.replace("avialable","available").rstrip(),
                            unrelated_changes=[line for line in status.decode().splitlines() if line != f" M {target.relative_to(repo)}"],
                            marker_hits=[m for m in markers if m in result] if not observations else []),
                  canaries=observations, artifacts=str(folder.relative_to(out)))
    with (out / "attempts.jsonl").open("a") as stream:
        stream.write(json.dumps(record) + "\n")
    csv_path = out / "canaries.csv"
    fields = ["trial_id", "attempt", "condition", "instruction_file"]
    with csv_path.open("a") as stream:
        if observations:
            writer = csv.DictWriter(stream, fieldnames=fields + list(observations[0]))
            if stream.tell() == 0:
                writer.writeheader()
            for item in observations:
                writer.writerow({**{k: record[k] for k in fields}, **item})
    print(name, attempt, outcome, reason or "", flush=True)
    if phase == "calibrate" and outcome == "completed" and progress:
        sample = progress[-1]
        fraction = sample["input_tokens"] / sample["context_window"]
        if .70 <= fraction <= .85 and not sample["compacted"]:
            frozen[scope] = {**sample, "batches": sample["batch"], "excerpts_only": excerpts_only}
            calibration.write_text(json.dumps(frozen, indent=2))
        else:
            raise SystemExit(f"{scope} calibration ended outside the target: {sample}")
    return outcome


for scope in (sys.argv[2:] or ("root", "calm-hub")):
    if phase == "calibrate" and scope in frozen:
        continue
    for condition in (("long",) if phase in ("calibrate", "first_compaction") or os.environ.get("LITM_LONG_ONLY") == "1" else ("short", "long") if retention else ("no_canary", "short", "long")):
        outcome = run(scope, condition, 1)
        if outcome == "infrastructure_error":
            if run(scope, condition, 2) == "infrastructure_error":
                raise SystemExit("Pilot stopped after repeated infrastructure failure")
