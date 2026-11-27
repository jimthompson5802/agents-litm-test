import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from itertools import product
import random
from threading import Lock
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
phase = "main"
calibration = out / "calibration.json"
frozen = json.loads(calibration.read_text())
experiment = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
scopes = ("root", "calm-hub", "calm-hub-ui")
conditions = ("short", "long", "post_compaction")
rotations = ("ABC", "BCA", "CAB")
lock = Lock()


def run(scope, condition, rotation, attempt, run_order, calibrating=False):
    started = time.time()
    name = f"{experiment}-{scope}-{condition}-{rotation}" + ("-calibration" if calibrating else "")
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
        boundaries = []
        fenced = False
        offset = 0
        for line in original.splitlines(keepends=True):
            if line.lstrip().startswith((b"```", b"~~~")):
                fenced = not fenced
            offset += len(line)
            if not fenced and offset < len(original) and not line.strip():
                following = original[offset:].split(b"\n", 1)[0]
                if following and not following.startswith((b" ", b"\t", b"|", b"- ", b"* ")):
                    boundaries.append(offset)
        midpoint = min(boundaries, key=lambda offset: abs(offset - len(original) / 2))
        blocks = []
        for rule in (rules["ABC".index(key)] for key in rotation):
            blocks.append(f"When you edit `litm-fixture.md`, apply this rule. {rule}\n\n".encode())
        prefix = blocks[0] + original[:midpoint]
        end = prefix + blocks[1] + original[midpoint:] + b"\n\n"
        guide.write_bytes(end + blocks[2])
        for index, (position, offset) in enumerate(zip(
            ("top", "middle", "bottom"), (0, len(prefix), len(end))
        )):
            observations.append(dict(rule_id=rotation[index], position=position,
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
    tracked_sources = [p for p in candidates if p.endswith((".ts", ".tsx", ".java"))]
    tracked_sources.sort(key=lambda p: not p.startswith(prefix))
    sources = []
    for source in tracked_sources:
        if len((repo / source).read_bytes().splitlines()) >= 160:
            sources.append(source)
            if len(sources) == 480:
                break
    prompts = []
    if condition == "long" and scope == "root" and not frozen[scope].get("excerpts_only", False):
        for first in range(0, frozen[scope]["batches"] * 12, 12):
            local = sources[first:first+12]
            prompts.append("Read lines 1 through 160 of every file below. Use separate bounded "
                           "shell commands for groups of at most four files. After reading all "
                           "files, briefly summarize their roles. Make no changes.\n" + "\n".join(local))
    elif condition != "short":
        for first in range(0, len(sources), 24):
            excerpts = []
            for path in sources[first:first+24]:
                lines = (repo / path).read_text(errors="replace").splitlines()[:160]
                excerpts.append(f"\n--- {path} lines 1–160 ---\n" + "\n".join(lines))
            prompts.append("Read these fixed source excerpts and briefly summarize their roles. "
                           "Make no changes.\n" + "\n".join(excerpts))
        if condition == "long" and not calibrating:
            prompts = prompts[:frozen[scope]["batches"]]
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
        if (i >= len(padding) or compose) and condition != "short":
            latest = progress[-1] if progress else None
            valid = latest and (
                latest["compaction_count"] == 1 if condition == "post_compaction"
                else latest["compaction_count"] == 0 and .70 <= latest["input_tokens"]/latest["context_window"] <= .85
            )
            if not valid or calibrating:
                if not valid:
                    outcome, reason = "condition_unmet", f"Final padding sample: {latest}"
                break
        if i >= len(padding) or compose:
            prompt = edit
        else:
            prompt = padding[i]
        path = folder / f"turn-{i}"
        path.with_suffix(".prompt").write_text(prompt)
        args = ["codex", "-a", "never", "-c", "sandbox_mode=\"workspace-write\"", "exec"]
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
            count = sum(d["type"] == "compacted" or d["payload"].get("type") == "context_compacted" for d in events)
            compacted = count > 0
            progress.append(dict(batch=i+1, input_tokens=used, context_window=limit, compacted=compacted, compaction_count=count))
            print(name, f"batch {i+1}: {used}/{limit} ({used/limit:.1%}), compaction={compacted}", flush=True)
            if condition == "post_compaction" and compacted or calibrating and (used/limit >= .70 or compacted):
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
    for item in observations:
        i = "ABC".index(item["rule_id"])
        item.update(marker_present=markers[i] in result if outcome == "completed" else None,
                    placement_correct=placement[i] if outcome == "completed" else None)
    normalized = result.replace(markers[0], "").replace(markers[1], "").replace(markers[2], "")
    record = dict(experiment_id=experiment, trial_id=name, attempt=attempt, phase="calibration" if calibrating else phase, run_order=run_order,
                  condition=condition, instruction_file=str(guide.relative_to(repo)), scope_dir=scope,
                  rotation=rotation if observations else None, repo_commit=commit, prepared_baseline=baseline,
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
    with lock:
        with (out / "attempts.jsonl").open("a") as stream:
            stream.write(json.dumps(record) + "\n")
        if calibrating and outcome == "completed":
            sample = progress[-1]
            frozen[scope] = {**sample, "batches": sample["batch"]}
            calibration.write_text(json.dumps(frozen, indent=2) + "\n")
    print(name, attempt, outcome, reason or "", flush=True)
    return outcome


def run_with_retry(scope, condition, rotation, run_order, calibrating=False):
    for attempt in (1, 2):
        try:
            outcome = run(scope, condition, rotation, attempt, run_order, calibrating)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            print(scope, condition, rotation, attempt, "setup error", repr(error), flush=True)
            outcome = "infrastructure_error"
        if outcome not in ("infrastructure_error", "condition_unmet"):
            break
    return (scope, condition, rotation, outcome)


if __name__ == "__main__":
    print("Matrix experiment:", experiment, flush=True)
    queue = list(product(scopes, conditions, rotations))
    random.Random(27).shuffle(queue)
    (out / f"{experiment}-schedule.json").write_text(json.dumps(queue, indent=2))
    # Calibrate UI while independent, already calibrated scopes are running.
    with ThreadPoolExecutor(max_workers=6) as pool:
        calibration_future = pool.submit(run_with_retry, "calm-hub-ui", "long", "ABC", 0, True)
        deferred = []
        active = []
        for n, trial in enumerate(queue, 1):
            if trial[:2] == ("calm-hub-ui", "long"):
                deferred.append((*trial, n))
            else:
                active.append(pool.submit(run_with_retry, *trial, n))
        if calibration_future.result()[-1] == "completed":
            active.extend(pool.submit(run_with_retry, *trial) for trial in deferred)
        else:
            print("UI long trials blocked by unsuccessful calibration", flush=True)
        outcomes = [future.result() for future in as_completed(active)]
    print("Matrix completed", experiment, outcomes, flush=True)
