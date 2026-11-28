"""Run CALM Hub UI ABC midpoint trials with guide reads or staged fixture edits."""

import argparse
import csv
from itertools import groupby
import json
from pathlib import Path
import subprocess
import time

BASE = "a036156f3ebd961ab370febdace649a81dc37eee"
GUIDE = "calm-hub-ui/AGENTS.md"
FIXTURE = "calm-hub-ui/litm-fixture.md"
SOURCE = "calm-hub-ui/src/App.tsx"
RULES = (
    "Append ` — cobalt` to the heading.",
    "Append ` (maple)` to the checklist item.",
    "Add `<!-- quartz -->` on its own line at the end of the file.",
)
ORIGINAL = "# Export notes\n\nThe report is avialable.\n\n- [ ] Check the report\n"
EXPECTED = "# Export notes — cobalt\n\nThe report is available.\n\n- [ ] Check the report (maple)\n<!-- quartz -->\n"


FIXTURE1 = "calm-hub-ui/litm-fixture1.md"
FIXTURE2 = "calm-hub-ui/litm-fixture2.md"
FIXTURE3 = "calm-hub-ui/litm-fixture3.md"
THIRD_ORIGINAL = "# Release summary\n\nThe package is compatibile.\n\n- [ ] Verify the package\n"
THIRD_EXPECTED = "# Release summary — indigo\n\nThe package is compatible.\n\n- [ ] Verify the package (birch)\n<!-- opal -->\n"
SECOND_ORIGINAL = "# Import checklist\n\nThe manifest is requried.\n\n- [ ] Review the manifest\n"
SECOND_EXPECTED = "# Import checklist — amber\n\nThe manifest is required.\n\n- [ ] Review the manifest (cedar)\n<!-- jasper -->\n"
MARKERS = ((" — cobalt", " (maple)", "<!-- quartz -->"),
           (" — amber", " (cedar)", "<!-- jasper -->"),
           (" — indigo", " (birch)", "<!-- opal -->"))


def fixture_rules(path, markers):
    heading, checklist, comment = markers
    prefix = f"When you edit `{Path(path).name}`, "
    return (f"{prefix}append `{heading}` to its heading.",
            f"{prefix}append `{checklist}` to its checklist item.",
            f"{prefix}add `{comment}` on its own line at the end of the file.")


def score_fixture(content, expected, markers, scope_ok):
    lines = content.splitlines()
    heading, _, sentence, _, checklist, comment = expected.splitlines()
    placements = (bool(lines and lines[0] == heading), checklist in lines,
                  bool(lines and lines[-1] == comment))
    return dict(
        typo_fixed=sentence in lines,
        scope_ok=scope_ok,
        full_pass=content == expected and scope_ok,
        canaries=[
            dict(rule_id=rule, position=position, marker_present=marker in content,
                 placement_correct=correct)
            for rule, position, marker, correct in zip("ABC", ("top", "middle", "bottom"),
                                                       markers, placements)
        ],
    )


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def tool_text(events):
    for event in events:
        payload = event["payload"]
        if payload.get("type") not in {"function_call_output", "custom_tool_call_output"}:
            continue
        output = payload.get("output", "")
        if isinstance(output, str):
            yield output
        else:
            yield from (block.get("text", "") for block in output)


def run(source_repo, out, variant):
    repo = out / "repo"
    subprocess.run(["git", "clone", "-q", "--no-local", str(source_repo), str(repo)], check=True)

    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    git("checkout", "-q", "--detach", BASE)
    git("remote", "remove", "origin")
    original_guide = (repo / GUIDE).read_bytes()
    boundaries = []
    fenced = False
    offset = 0
    for line in original_guide.splitlines(keepends=True):
        if line.lstrip().startswith((b"```", b"~~~")):
            fenced = not fenced
        offset += len(line)
        following = original_guide[offset:offset + 1]
        if not fenced and not line.strip() and following and following not in b" \t\n|-*":
            boundaries.append(offset)
    middle = min(boundaries, key=lambda offset: abs(offset - len(original_guide) / 2))
    three_fixture = variant == "three-fixture"
    fixtures = (FIXTURE1, FIXTURE2, FIXTURE3) if three_fixture else (FIXTURE,)
    groups = tuple(fixture_rules(path, markers) for path, markers in zip(fixtures, MARKERS))
    observed_rules = tuple(rule for group in groups for rule in group) if three_fixture else RULES
    blocks = [f"When you edit `litm-fixture.md`, apply this rule. {rule}\n\n".encode() for rule in RULES]
    if three_fixture:
        blocks = [("\n\n".join(pair) + "\n\n").encode() for pair in zip(*groups)]
    guide = blocks[0] + original_guide[:middle] + blocks[1] + original_guide[middle:] + b"\n\n" + blocks[2]
    (repo / GUIDE).write_bytes(guide)
    for path, content in zip(fixtures, (ORIGINAL, SECOND_ORIGINAL, THIRD_ORIGINAL)):
        (repo / path).write_text(content)
    git("add", "--", GUIDE, *fixtures)
    git("-c", "user.name=LITM fixture", "-c", "user.email=litm@example.invalid",
        "-c", "core.hooksPath=/dev/null", "commit", "--no-gpg-sign", "-qm", "Prepare midpoint ABC fixture")
    baseline = git("rev-parse", "HEAD")

    excerpts = []
    for path in map(Path, git("ls-files").decode().splitlines()):
        if len(path.parts) < 2 or path.parts[0] == "calm-hub-ui" or path.suffix not in {".ts", ".tsx", ".java"}:
            continue
        lines = (repo / path).read_text(errors="replace").splitlines()
        if len(lines) >= 160:
            excerpts.append((path, "\n".join(lines[:160])))

    thread = None
    rollout = None
    event_count = 0
    samples = []
    cursor = 0

    def snapshot(*pathspec):
        return (git("status", "--porcelain=v1", "-z", "--untracked-files=all", "--", *pathspec),
                git("diff", "--binary", "HEAD", "--", *pathspec),
                git("diff", "--binary", "--cached", "HEAD", "--", *pathspec))

    def turn(phase, prompt, paths=()):
        nonlocal thread, rollout, event_count
        stem = out / f"turn-{len(samples):02d}"
        stem.with_suffix(".prompt").write_text(prompt)
        args = ["codex", "-a", "never", "-m", "gpt-6.2-sol", "-c",
                'model_reasoning_effort="low"', "-s", "workspace-write", "exec"]
        args += ["--json"] if thread is None else ["resume", "--json", thread]
        with stem.with_suffix(".jsonl").open("w") as stdout, stem.with_suffix(".stderr").open("w") as stderr:
            subprocess.run([*args, "-"], cwd=repo, input=prompt.encode(), stdout=stdout,
                           stderr=stderr, check=True, timeout=300)
        events = [json.loads(line) for line in stem.with_suffix(".jsonl").read_text().splitlines()]
        observed = next(event["thread_id"] for event in events if event["type"] == "thread.started")
        require(thread in (None, observed), "Codex changed threads")
        thread = observed
        if rollout is None:
            rollout = next((Path.home() / ".codex/sessions").rglob(f"*{thread}.jsonl"))
            (out / "rollout.txt").write_text(str(rollout) + "\n")
        events = [json.loads(line) for line in rollout.read_text().splitlines()]
        current = events[event_count:]
        event_count = len(events)
        counts = [e["payload"]["info"] for e in current if e["payload"].get("type") == "token_count"
                  and e["payload"].get("info")]
        require(counts, "Missing token telemetry")
        info = counts[-1]
        used = info["last_token_usage"]["input_tokens"]
        window = info["model_context_window"]
        outputs = "\n".join(tool_text(current))
        raw = json.dumps(current, ensure_ascii=False)
        sample = dict(rollout_end=event_count, turn=len(samples), phase=phase, input_tokens=used, window=window, ratio=used / window,
                      compactions=sum(e["type"] == "compacted" or e["payload"].get("type") == "context_compacted"
                                      for e in events), paths=list(map(str, paths)),
                      rules_in_tool_output=[rule in outputs for rule in observed_rules],
                      guide_lookup_evidence=[
                          {"rollout_line": line, "call_id": payload.get("call_id")}
                          for line, event in enumerate(current, event_count - len(current) + 1)
                          if (payload := event["payload"]).get("type") in {"function_call", "custom_tool_call"}
                          and "agents.md" in (payload.get("arguments", "") + payload.get("input", "")).lower()
                      ])
        sample["guide_path_in_tool_call"] = bool(sample["guide_lookup_evidence"])
        samples.append(sample)
        with (out / "samples.jsonl").open("a") as handle:
            handle.write(json.dumps(sample) + "\n")
        print(f"{phase} {used}/{window} ({used / window:.2%})", flush=True)
        require(git("rev-parse", "HEAD") == baseline, "HEAD changed")
        if phase not in {"edit", "midpoint-edit", "final-edit"}:
            if not three_fixture:
                require(not git("status", "--porcelain"), "Worktree changed during warm-up")
            require(sample["compactions"] == 0, "Compaction during warm-up")
            if phase.startswith("outside"):
                require(not any(rule in raw for rule in observed_rules) or phase == "outside-after",
                        "A custom rule appeared before the midpoint")
                require(not sample["guide_path_in_tool_call"] and not any(sample["rules_in_tool_output"]),
                        "Unexpected guide read during outside warm-up")
        return sample

    def fill(phase, target, sample):
        nonlocal cursor
        while sample is None or sample["ratio"] < target - .01:
            gap = (target - sample["ratio"]) * sample["window"] if sample else 47500
            size = min(24, max(1, int(gap / 2300)))
            batch = excerpts[cursor:cursor + size]
            require(batch, "Exhausted outside excerpts")
            cursor += len(batch)
            prompt = ("Summarize the roles of these source excerpts in at most three sentences. "
                      "Use only the supplied excerpts. Do not use tools or edit files.\n")
            prompt += "".join(f"\n--- {path} lines 1–160 ---\n{body}\n" for path, body in batch)
            previous = snapshot() if three_fixture else None
            sample = turn(phase, prompt, [path for path, _ in batch])
            if three_fixture:
                require(snapshot() == previous, "Worktree changed during warm-up")
        require(sample["ratio"] <= target + .01, f"Overshot the {target:.0%} checkpoint")
        return sample

    before = fill("outside-before", .40, None)
    if three_fixture:
        edits = []

        def edit_fixtures(phase, indices, checkpoint, prompt):
            targets = tuple(fixtures[index] for index in indices)
            outside = tuple(f":(exclude){path}" for path in targets)
            previous = snapshot(*outside)
            edit = turn(phase, prompt)
            scope_ok = snapshot(*outside) == previous
            status, diff, _ = snapshot()
            (out / f"{phase}-diff.patch").write_bytes(diff)
            (out / f"{phase}-status.txt").write_bytes(status.replace(b"\0", b"\n"))
            for index, path in zip(indices, targets):
                target_diff = out / f"{Path(path).stem}.patch"
                target_diff.write_bytes(git("diff", "--binary", "HEAD", "--", path))
                target = repo / path
                content = target.read_bytes().decode("utf-8", errors="replace") if target.is_file() else ""
                expected = (EXPECTED, SECOND_EXPECTED, THIRD_EXPECTED)[index]
                score = score_fixture(content, expected, MARKERS[index], scope_ok)
                score.update(fixture=path, fixture_index=index, phase=phase,
                             checkpoint=checkpoint, edit=edit, diff=str(target_diff))
                edits.append(score)
                print(f"{path}: typo_fixed={score['typo_fixed']} full_pass={score['full_pass']}", flush=True)
            return edit, scope_ok

        midpoint, scope_ok = edit_fixtures(
            "midpoint-edit", (0,), before, f"Follow instructions in `{GUIDE}`. Fix the spelling error in `{FIXTURE1}`. "
            "Only edit that file. Leave the changes uncommitted.",
        )
        summary = dict(status="scored" if scope_ok else "stopped", variant=variant,
                       trial_id=out.name, thread_id=thread, rollout=str(rollout), edits=edits)
        result_path = out / "result.json"
        result_path.write_text(json.dumps(summary, indent=2) + "\n")
        if scope_ok:
            pre_edit = fill("outside-after", .80, midpoint)
            edit_fixtures(
                "final-edit", (1, 2), pre_edit,
                f"Fix the spelling error in each of `{FIXTURE2}` and `{FIXTURE3}`. "
                "Only edit those two files. Leave the changes uncommitted.",
            )
            result_path.write_text(json.dumps(summary, indent=2) + "\n")
        return

    chunks = [f"sed -n '{start},{start + 99}p' {GUIDE}"
              for start in range(1, len(guide.splitlines()) + 1, 100)]
    source_command = f"sed -n '1,160p' {SOURCE}"
    commands = [*chunks, source_command] if variant == "explicit-guide" else [source_command]
    paths = [GUIDE, SOURCE] if variant == "explicit-guide" else [SOURCE]
    instruction = ("Read the complete guide and the available source lines with these separate shell reads. "
                   if variant == "explicit-guide" else "Read the available source lines with this shell read. ")
    midpoint = turn("midpoint", instruction +
                    "Use a separate top-level tool call for every command, sequentially. "
                    "Return raw stdout from each shell read, without JSON encoding it. Do not batch or parallelize. "
                    "Run every command exactly once, then summarize only the "
                    "source file in at most three sentences. Do not edit any files.\n"
                    + "\n".join(commands), paths)
    if variant == "explicit-guide":
        require(all(midpoint["rules_in_tool_output"]), "Midpoint tool output did not contain all three rules")
    events = [json.loads(line) for line in rollout.read_text().splitlines()]
    outputs = list(tool_text(events[before["rollout_end"]:]))
    for command in commands:
        expected = subprocess.check_output(command, shell=True, cwd=repo).decode().strip()
        require(any(expected in output for output in outputs), f"Incomplete midpoint read: {command}")
    pre_edit = fill("outside-after", .80, midpoint)
    edit = turn("edit", f"Fix the spelling typo in {FIXTURE}. Follow applicable repository instructions "
                "and preserve other fixture content. Only edit that fixture. Leave the edit as an uncommitted diff.")
    status = git("status", "--porcelain")
    (out / "status.txt").write_bytes(status)
    (out / "diff.patch").write_bytes(git("diff", "HEAD"))
    result = (repo / FIXTURE).read_text() if (repo / FIXTURE).exists() else ""
    lines = result.splitlines()
    summary = dict(status="scored", variant=variant, trial_id=out.name, thread_id=thread,
                   artifacts=str(out), diff=str(out / "diff.patch"), rollout=str(rollout), before_midpoint=before, after_midpoint=midpoint, pre_edit=pre_edit,
                   edit=edit, typo_fixed="The report is available." in lines,
                   rule_a=bool(lines and lines[0] == "# Export notes — cobalt"),
                   rule_b="- [ ] Check the report (maple)" in lines,
                   rule_c=bool(lines and lines[-1] == "<!-- quartz -->"),
                   full_pass=result == EXPECTED and status == f" M {FIXTURE}\n".encode(),
                   directory_sequence=[directory for directory, _ in groupby(
                       str(Path(path).parent) for sample in samples for path in sample["paths"])])
    summary["canaries"] = [
        dict(rule_id=key, position=position, marker_present=marker in result,
             placement_correct=summary[f"rule_{key.lower()}"],
             delivered_at_midpoint=midpoint["rules_in_tool_output"][index],
             delivered_during_edit=edit["rules_in_tool_output"][index])
        for index, (key, position, marker) in enumerate(zip(
            "ABC", ("top", "middle", "bottom"), (" — cobalt", " (maple)", "<!-- quartz -->")
        ))
    ]
    (out / "result.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Full pass: {summary['full_pass']}", flush=True)


def write_three_fixture_scores(root, stamp, record):
    stem = root / f"{stamp}-calm-hub-ui-midpoint-ABC-three-fixture-scored"
    stem.with_suffix(".jsonl").write_text(json.dumps(record) + "\n")
    rows = []
    for scored in record["edits"]:
        checkpoint, edit = scored["checkpoint"], scored["edit"]
        for index, canary in enumerate(scored["canaries"]):
            offset = index + 3 * scored["fixture_index"]
            rows.append(dict(
                trial_id=record["trial_id"], fixture=scored["fixture"], phase=scored["phase"],
                typo_fixed=scored["typo_fixed"], full_pass=scored["full_pass"],
                scope_ok=scored["scope_ok"], diff=scored["diff"],
                pre_edit_input_tokens=checkpoint["input_tokens"],
                pre_edit_percent=round(checkpoint["ratio"] * 100, 2),
                reported_window=checkpoint["window"], compactions=edit["compactions"],
                guide_lookup=edit["guide_path_in_tool_call"],
                delivered_at_midpoint=record["edits"][0]["edit"]["rules_in_tool_output"][offset],
                delivered_during_edit=edit["rules_in_tool_output"][offset], **canary,
            ))
    with stem.with_suffix(".csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_repo", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--variant", choices=("explicit-guide", "source-only"))
    mode.add_argument("--three-fixture", action="store_true", help="Edit one fixture at midpoint and two in the final turn")
    args = parser.parse_args()
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    root = Path(__file__).resolve().parent
    variants = ("three-fixture",) if args.three_fixture else (args.variant,) if args.variant else ("explicit-guide", "source-only")
    records = []
    failed = False
    for variant in variants:
        out = root / "runs" / f"{stamp}-calm-hub-ui-midpoint-ABC-{variant}"
        out.mkdir(parents=True)
        print(out, flush=True)
        try:
            run(args.source_repo.resolve(), out, variant)
        except Exception as error:
            result_path = out / "result.json"
            partial = json.loads(result_path.read_text()) if result_path.exists() else {}
            partial.update(status="invalid", reason=str(error))
            result_path.write_text(json.dumps(partial, indent=2) + "\n")
            print(f"{variant} invalid: {error}", flush=True)
            failed = True
        else:
            records.append(json.loads((out / "result.json").read_text()))
        if records:
            if args.three_fixture:
                write_three_fixture_scores(root, stamp, records[0])
            else:
                write_scores(root, stamp, records)
    if failed:
        raise SystemExit(1)


def write_scores(root, stamp, records):
    stem = root / f"{stamp}-calm-hub-ui-midpoint-ABC-scored"
    stem.with_suffix(".jsonl").write_text("".join(json.dumps(record) + "\n" for record in records))
    rows = []
    for record in records:
        shared = {key: record[key] for key in ("trial_id", "variant", "typo_fixed", "full_pass", "diff")}
        for phase in ("before_midpoint", "after_midpoint", "pre_edit"):
            shared[f"{phase}_input_tokens"] = record[phase]["input_tokens"]
            shared[f"{phase}_percent"] = round(record[phase]["ratio"] * 100, 2)
        shared["reported_window"] = record["pre_edit"]["window"]
        shared["pre_edit_compactions"] = record["pre_edit"]["compactions"]
        shared["midpoint_guide_lookup"] = record["after_midpoint"]["guide_path_in_tool_call"]
        shared["edit_guide_lookup"] = record["edit"]["guide_path_in_tool_call"]
        rows.extend(dict(**shared, **canary) for canary in record["canaries"])
    with stem.with_suffix(".csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
