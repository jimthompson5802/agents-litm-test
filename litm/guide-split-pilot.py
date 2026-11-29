"""Run CALM Hub UI guide split experiments."""

import argparse
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

BASE = "a036156f3ebd961ab370febdace649a81dc37eee"
PACKAGE = Path("calm-hub-ui")
GUIDE = PACKAGE / "AGENTS.md"
COPY = PACKAGE / "litm-fixture1.md"
COLORS = PACKAGE / "src/theme/colors.ts"
CSS = PACKAGE / "src/theme/theme.css"
PANEL = PACKAGE / "src/hub/components/control-detail-section/ControlDetailSection.tsx"
TEST = PANEL.with_suffix(".test.tsx")
TOPICS = {
    "services": ("Service Pattern", "Service Testing Pattern"),
    "diagrams": ("Diagram tabs and decorators", "Diagram lenses", "Decorator overlays"),
    "extensions": ("Extension UI layout", "Operator UI config"),
    "navigation": ("Navigation and return points",),
    "theming": ("Theming (light + dark)",),
    "responsive": ("Responsive Design",),
    "testing": ("Testing",),
}
TASKS = {
    "copy": ("Fix the spelling error in `calm-hub-ui/litm-fixture1.md`.", (COPY,)),
    "theme": ("Make `colors.background.card` adapt to light and dark mode. Preserve its current light-mode color.", (COLORS, CSS)),
    "mobile": ("In `ControlDetailSection`, show Requirement and Configuration as tabs on mobile. Preserve the desktop layout and add tests.", (PANEL, TEST)),
}
REVISED_MOBILE = (
    "In `ControlDetailSection`, show Requirement and Configuration as tabs on mobile. "
    "Keep the desktop render block, including its desktop comment, byte-for-byte unchanged. "
    "Open Requirement by default and reset to it when the selected control changes. "
    "With no configurations, show a single Requirement tab. Use aria-selected for the active tab "
    "and show only its corresponding panel. Add tests for desktop and mobile behavior."
)
ORIGINAL = "# Export notes\n\nThe report is avialable.\n\n- [ ] Check the report\n"
DESKTOP = "    // ── Desktop:"


def command(repo, *args):
    return subprocess.check_output(args, cwd=repo, text=True)


def cut(text, start, end):
    left = text.index(start)
    return text[:left] + text[text.index(end, left):]


def split_guide(repo):
    guide = repo / GUIDE
    original = guide.read_text()
    headings = list(re.finditer(r"^(#{2,3}) (.+)$", original, re.M))
    moved = {}
    for section in {section for sections in TOPICS.values() for section in sections}:
        index = next(i for i, match in enumerate(headings) if match[2] == section)
        heading = headings[index]
        end = next((match.start() for match in headings[index + 1:]
                    if len(match[1]) <= len(heading[1])), len(original))
        moved[section] = original[heading.start():end]
    residual = original
    directory = repo / PACKAGE / "docs/agent-guides"
    directory.mkdir(parents=True)
    index = ["## Topic guides\n", "Read the guides relevant to the task before editing.\n"]
    for topic, sections in TOPICS.items():
        path = directory / f"{topic}.md"
        path.write_text("".join(moved[section] for section in sections))
        for section in sections:
            assert residual.count(moved[section]) == 1
            residual = residual.replace(moved[section], "", 1)
        names = ", ".join(sections)
        index.append(f"- Consult [{topic}](docs/agent-guides/{path.name}) when working on {names}.")
    guide.write_text(residual.rstrip() + "\n\n" + "\n".join(index) + "\n")
    for link in re.findall(r"\]\((docs/agent-guides/[^)]+)\)", guide.read_text()):
        assert (guide.parent / link).is_file()


def seed(repo, task):
    if task == "copy":
        (repo / COPY).write_text(ORIGINAL)
    elif task == "theme":
        path = repo / COLORS
        original = path.read_text()
        assert original.count("card: 'var(--calm-bg-card)'") == 1
        path.write_text(original.replace("card: 'var(--calm-bg-card)'", "card: '#ffffff'"))
        path = repo / CSS
        seeded, count = re.subn(r"^.*--calm-bg-card:.*\n", "", path.read_text(), flags=re.M)
        assert count == 2
        path.write_text(seeded)
    else:
        path = repo / PANEL
        panel = path.read_text()
        panel = cut(panel, "    // Mobile only:", "    const reqVersionOptions")
        panel = cut(panel, "    // ── Mobile:", DESKTOP)
        panel = re.sub(r"^.*(?:import \{ useIsMobile|type ActivePanel|const isMobile|        controlKey,).*\n",
                       "", panel, flags=re.M)
        panel = panel.replace(" * side by side; mobile shows them as tabs. Each keeps its own version pickers and",
                              " * side by side. Each keeps its own version pickers and")
        path.write_text(panel)
        path = repo / TEST
        path.write_text(cut(path.read_text(), "    describe('mobile layout'", "    describe('initial data loading'"))


def test_panel(repo, log):
    with log.open("w") as output:
        return subprocess.run(
            ["npm", "test", "--", str(TEST.relative_to(PACKAGE))],
            cwd=repo / PACKAGE, stdout=output, stderr=subprocess.STDOUT, timeout=120,
        ).returncode == 0


def desktop_preserved(panel, original):
    return (DESKTOP in panel
            and panel.split(DESKTOP, 1)[1].startswith(original.split(DESKTOP, 1)[1]))


def score(repo, folder, task, original, revised_mobile):
    if task == "copy":
        return {"exact_edit": (repo / COPY).read_text() == ORIGINAL.replace("avialable", "available")}
    if task == "theme":
        match = re.search(r"card:\s*['\"]var\((--calm-[\w-]+)\)['\"]", (repo / COLORS).read_text())
        css = (repo / CSS).read_text()
        checks = {"shared_variable": bool(match)}
        for mode, color in (("light", "#ffffff"), ("dark", "#1e293b")):
            block = re.search(rf"\[data-theme=['\"]{mode}['\"]\]\s*\{{([^}}]*)", css)
            checks[f"{mode}_value"] = bool(match and block and re.search(
                rf"{re.escape(match[1])}:\s*{color}\s*;", block[1], re.I))
        return checks
    panel = (repo / PANEL).read_text()
    tests = (repo / TEST).read_text()
    checks = {
        "mobile_hook": "useIsMobile()" in panel,
        "desktop_preserved": desktop_preserved(panel, original[PANEL]),
        "viewport_tests_added": tests != original[TEST] and bool(re.search(r"matchMedia|mockViewport", tests)),
        "submitted_suite": test_panel(repo, folder / "submitted-tests.log"),
    }
    try:
        reference = command(repo, "git", "show", f"{BASE}:{TEST}")
        if revised_mobile:
            reference = reference.replace(".toHaveClass('tab-active')", ".toHaveAttribute('aria-selected', 'true')")
            reference = reference.replace(
                "expect(screen.getAllByTestId('readable-json-view')).toHaveLength(1);",
                "expect(screen.getAllByTestId('readable-json-view').filter(node => !node.closest('[hidden]'))).toHaveLength(1);",
            ).replace(
                "expect(screen.getByTestId('readable-json-view')).toHaveTextContent(JSON.stringify(configJson));",
                "expect(screen.getAllByTestId('readable-json-view').find(node => !node.closest('[hidden]'))).toHaveTextContent(JSON.stringify(configJson));",
            )
        (repo / TEST).write_text(reference)
        checks["reference_suite"] = test_panel(repo, folder / "reference-tests.log")
    finally:
        (repo / TEST).write_text(tests)
    if revised_mobile:
        with (folder / "lint.log").open("w") as output:
            checks["lint"] = subprocess.run(
                [str(repo / "node_modules/.bin/eslint"), "--max-warnings", "0",
                 str(PANEL.relative_to(PACKAGE)), str(TEST.relative_to(PACKAGE))],
                cwd=repo / PACKAGE, stdout=output, stderr=subprocess.STDOUT, timeout=120,
            ).returncode == 0
    return checks


def prepare(source, folder, tasks, variant, deps):
    repo = folder / "repo"
    command(folder, "git", "clone", "-q", "--no-local", str(source), str(repo))
    command(repo, "git", "checkout", "-q", "--detach", BASE)
    command(repo, "git", "remote", "remove", "origin")
    if variant == "B":
        split_guide(repo)
    for task in tasks:
        seed(repo, task)
    command(repo, "git", "add", "--", str(PACKAGE))
    command(repo, "git", "-c", "user.name=Pilot", "-c", "user.email=pilot@example.invalid",
            "-c", "core.hooksPath=/dev/null", "commit", "-qm", "Seed pilot fixture", "--no-gpg-sign")
    if deps:
        (repo / "node_modules").symlink_to(deps / "node_modules", target_is_directory=True)
    return repo


def codex_turn(repo, stem, prompt, thread):
    args = ["codex", "-a", "never", "-m", "gpt-6.2-sol", "-c",
            'model_reasoning_effort="low"', "-s", "workspace-write", "exec"]
    args += ["resume", "--json", thread] if thread else ["--json"]
    with stem.with_suffix(".jsonl").open("w") as out, stem.with_suffix(".stderr.log").open("w") as err:
        subprocess.run([*args, "-"], input=prompt, text=True, cwd=repo,
                       stdout=out, stderr=err, check=True, timeout=300)
    messages = [json.loads(line) for line in stem.with_suffix(".jsonl").read_text().splitlines()]
    observed = next(message["thread_id"] for message in messages if message["type"] == "thread.started")
    if thread and observed != thread:
        raise ValueError("Codex resumed a different conversation")
    if not any(message["type"] == "turn.completed" for message in messages):
        raise ValueError("Codex turn did not complete")
    return observed


def read_rollout(thread):
    path = next((Path.home() / ".codex/sessions").rglob(f"*{thread}.jsonl"))
    events = [json.loads(line) for line in path.read_text().splitlines()]
    return path, [dict(event["payload"], rollout_type=event["type"]) for event in events]


def request_usage(entries):
    seen = set()
    requests = []
    for entry in entries:
        info = entry.get("info") if entry.get("type") == "token_count" else None
        if info and info["total_token_usage"]["total_tokens"] not in seen:
            seen.add(info["total_token_usage"]["total_tokens"])
            requests.append(info["last_token_usage"])
    return requests


def summarize_usage(requests):
    totals = dict(input_tokens=0, cached_input_tokens=0, uncached_input_tokens=0,
                  cache_write_input_tokens=0, output_tokens=0, cost_usd=0, requests=len(requests),
                  long_requests=0)
    for request in requests:
        inputs = request["input_tokens"]
        cached = request["cached_input_tokens"]
        writes = request.get("cache_write_input_tokens", 0)
        output = request["output_tokens"]
        long = inputs > 272_000
        totals["input_tokens"] += inputs
        totals["cached_input_tokens"] += cached
        totals["uncached_input_tokens"] += inputs - cached
        totals["cache_write_input_tokens"] += writes
        totals["output_tokens"] += output
        totals["long_requests"] += long
        input_cost = 2 * (inputs - cached - writes) + .10 * cached + 2.50 * writes
        totals["cost_usd"] += (input_cost * (2 if long else 1) + output * (15 if long else 10)) / 1_000_000
    return totals


def edit_prompt(task, revised_mobile):
    prompt, allowed = TASKS[task]
    if revised_mobile:
        prompt = REVISED_MOBILE
    return prompt + " Only edit " + ", ".join(f"`{path}`" for path in allowed) + ". Leave changes uncommitted."


def run(folder, repo, task, variant, revised_mobile, warmups=()):
    _, allowed = TASKS[task]
    prompt = edit_prompt(task, revised_mobile)
    (folder / "prompt.md").write_text(prompt + "\n")
    before = command(repo, "git", "rev-parse", "HEAD").strip()
    original = {path: (repo / path).read_text() for path in allowed}
    thread = None
    for index, warmup in enumerate(warmups):
        thread = codex_turn(repo, folder / f"warmup-{index:02}", warmup, thread)
    prior = read_rollout(thread)[1] if thread else []
    if warmups:
        if command(repo, "git", "status", "--porcelain"):
            raise ValueError("Warm-up changed the checkout")
        if any(entry.get("type") == "function_call" for entry in prior):
            raise ValueError("Warm-up used tools")
    thread = codex_turn(repo, folder / "events", prompt, thread)
    rollout, entries = read_rollout(thread)
    usage = [entry["info"]["total_token_usage"] for entry in entries
             if entry.get("type") == "token_count" and entry.get("info")]
    last = usage[-1]
    counts = {key: last[key] for key in ("input_tokens", "cached_input_tokens", "output_tokens")}
    counts["uncached_input_tokens"] = counts["input_tokens"] - counts["cached_input_tokens"]
    (folder / "diff.patch").write_text(command(repo, "git", "diff", before))
    changed = set(command(repo, "git", "diff", "--name-only", before).splitlines())
    untracked = command(repo, "git", "ls-files", "--others", "--exclude-standard").splitlines()
    scope = (changed <= {str(path) for path in allowed} and not untracked
             and command(repo, "git", "rev-parse", "HEAD").strip() == before
             and not command(repo, "git", "diff", "--cached"))
    checks = score(repo, folder, task, original, revised_mobile)
    checks["scope"] = scope
    reads = {}
    for path in (GUIDE, *(PACKAGE / f"docs/agent-guides/{topic}.md" for topic in TOPICS)):
        if (repo / path).is_file():
            snippets = [line for line in (repo / path).read_text().splitlines()
                        if len(line) >= 55 and not line.startswith("- Consult")]
            reads[str(path)] = any(
                any(line in str(entry.get("output", "")) for line in snippets)
                for entry in entries if entry.get("type") in
                {"function_call_output", "custom_tool_call_output"}
            )
    phases = {}
    if prior:
        warmup_requests = request_usage(prior)
        all_requests = request_usage(entries)
        edit_requests = all_requests[len(warmup_requests):]
        checkpoint = next(entry["info"] for entry in reversed(prior)
                          if entry.get("type") == "token_count" and entry.get("info"))
        phases = {
            "checkpoint_input": warmup_requests[-1]["input_tokens"],
            "checkpoint_window": checkpoint["model_context_window"],
            "checkpoint_compactions": sum(
                entry.get("type") == "context_compacted" or entry["rollout_type"] == "compacted"
                for entry in prior
            ),
            "phases": {name: summarize_usage(requests) for name, requests in
                       (("warmup", warmup_requests), ("edit", edit_requests), ("full", all_requests))},
            "request_usage": {"warmup": warmup_requests, "edit": edit_requests},
        }
    return dict(task=task, variant=variant, thread=thread, rollout=str(rollout), **counts, **phases,
                requests=len({item["total_tokens"] for item in usage}), checks=checks,
                full_pass=all(checks.values()), guide_output_evidence=reads)


def report(output, pairs, schedule):
    metrics = ("input_tokens", "cached_input_tokens", "uncached_input_tokens", "output_tokens")
    lines = [
        "# CALM Hub UI guide split pilot", "",
        "Token counts are cumulative. Total input includes cached input.", "",
        "| Task | Layout | Total input | Cached input | Uncached input | Output | Requests | Rule checks | Guide output evidence |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for task, pair in pairs.items():
        for result in pair:
            counts = " | ".join(f"{result[key]:,}" for key in metrics)
            checks = ", ".join(f"{key}={'pass' if value else 'fail'}"
                               for key, value in result["checks"].items())
            evidence = ", ".join(path for path, read in result["guide_output_evidence"].items() if read)
            lines.append(f"| {task} | {result['variant']} | {counts} | {result['requests']} | {checks} | {evidence or 'None observed'} |")
        a, b = sorted(pair, key=lambda result: result["variant"])
        delta = " | ".join(f"{b[key] - a[key]:+,}" for key in metrics)
        lines.append(f"| {task} | B − A | {delta} | {b['requests'] - a['requests']:+} | | |")
    for task in {task for task, _ in schedule} - pairs.keys():
        lines.append(f"\nThe {task} pair did not produce two valid measurements.")
    (output / "results.md").write_text("\n".join(lines) + "\n")


TOKEN_METRICS = ("input_tokens", "cached_input_tokens", "uncached_input_tokens",
                 "output_tokens", "requests")


def snapshot(repo, index, baseline):
    env = {**os.environ, "GIT_INDEX_FILE": str(index)}
    subprocess.run(["git", "read-tree", baseline], cwd=repo, env=env, check=True)
    subprocess.run(["git", "add", "-A"], cwd=repo, env=env, check=True)
    return subprocess.check_output(["git", "write-tree"], cwd=repo, env=env, text=True).strip()


def sequential_session(folder, repo):
    baseline = command(repo, "git", "rev-parse", "HEAD").strip()
    index = folder / "snapshot.index"
    before = snapshot(repo, index, baseline)
    thread = None
    prior = []
    results = {}
    for task, (_, allowed) in TASKS.items():
        turn = folder / task
        turn.mkdir()
        revised = task == "mobile"
        prompt = edit_prompt(task, revised)
        (turn / "prompt.md").write_text(prompt + "\n")
        original = {path: (repo / path).read_text() for path in allowed}
        head_before = command(repo, "git", "rev-parse", "HEAD").strip()
        index_before = command(repo, "git", "write-tree").strip()
        thread = codex_turn(repo, turn / "events", prompt, thread)
        rollout, entries = read_rollout(thread)
        saved_rollout = folder / "rollout.jsonl"
        shutil.copyfile(rollout, saved_rollout)
        requests = request_usage(entries)
        if requests[:len(prior)] != prior or len(requests) <= len(prior):
            raise ValueError(f"Missing or inconsistent token usage for {task}")
        usage = summarize_usage(requests[len(prior):])
        prior = requests
        after = snapshot(repo, index, baseline)
        (turn / "diff.patch").write_text(command(repo, "git", "diff", "--binary", before, after))
        changed = set(command(repo, "git", "diff", "--no-renames", "--name-only", "-z", before, after).split("\0")[:-1])
        scope = (changed <= {str(path) for path in allowed}
                 and command(repo, "git", "rev-parse", "HEAD").strip() == head_before
                 and command(repo, "git", "write-tree").strip() == index_before)
        checks = score(repo, turn, task, original, revised) if all(
            (repo / path).is_file() for path in allowed
        ) else {"required_files": False}
        checks["scope"] = scope
        result = {key: usage[key] for key in TOKEN_METRICS}
        result.update(thread=thread, rollout=str(saved_rollout), checks=checks, full_pass=all(checks.values()))
        (turn / "result.json").write_text(json.dumps(result, indent=2) + "\n")
        results[task] = result
        before = after
    total = summarize_usage(prior)
    results["full"] = {key: total[key] for key in TOKEN_METRICS}
    results["full"]["full_pass"] = all(result["full_pass"] for task, result in results.items()
                                       if task != "full")
    (folder / "result.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


def run_sequential(source, deps, output):
    prepared = {}
    for variant in "AB":
        folder = output / variant
        folder.mkdir()
        repo = prepare(source, folder, TASKS, variant, deps)
        if not test_panel(repo, folder / "baseline-tests.log"):
            raise SystemExit(f"Seeded desktop suite failed. See {folder / 'baseline-tests.log'}")
        prepared[variant] = (folder, repo)
    completed = {}
    for variant, (folder, repo) in prepared.items():
        print(f"Running sequential edits for layout {variant}", flush=True)
        try:
            completed[variant] = sequential_session(folder, repo)
        except (OSError, subprocess.SubprocessError, StopIteration, ValueError) as exc:
            (folder / "invalid.txt").write_text(f"{exc}\n")
            print(f"Invalid layout {variant}: {exc}", flush=True)

    lines = [
        "# CALM Hub UI sequential token usage", "",
        "Each edit row shows usage for that turn. Total input includes cached input.", "",
        "| Task | Layout | Total input | Cached input | Uncached input | Output | Requests | Score |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for task in (*TASKS, "full"):
        for variant, results in completed.items():
            result = results[task]
            counts = " | ".join(f"{result[key]:,}" for key in TOKEN_METRICS)
            verdict = "Pass" if result["full_pass"] else "Fail"
            lines.append(f"| {task} | {variant} | {counts} | {verdict} |")
        if len(completed) == 2:
            delta = " | ".join(f"{completed['B'][task][key] - completed['A'][task][key]:+,}"
                               for key in TOKEN_METRICS)
            lines.append(f"| {task} | B − A | {delta} | |")
    for variant in prepared.keys() - completed.keys():
        lines.append(f"\nLayout {variant} did not complete. See `{variant}/invalid.txt`.")
    (output / "results.md").write_text("\n".join(lines) + "\n")
    if len(completed) != 2:
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("deps", type=Path)
    parser.add_argument("output", type=Path, nargs="?", help="Output directory for non-sequential runs")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--sequential", action="store_true", help="Run all three edits in one session per guide layout")
    modes.add_argument("--use-revised-mobile", action="store_true", help="Run all three tasks with the revised mobile rubric")
    modes.add_argument("--revised-mobile", action="store_true", help="Run only the revised mobile A/B pair")
    parser.add_argument("--warmup-dir", type=Path)
    parser.add_argument("--checkpoint", type=int, choices=(40, 80))
    args = parser.parse_args()
    if args.sequential:
        if args.warmup_dir or args.checkpoint:
            parser.error("--sequential starts with the copy edit and takes no warm-up arguments")
        if args.output is not None:
            parser.error("--sequential creates its output directory under litm/runs")
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        output = Path(__file__).resolve().parent / "runs" / f"{stamp}-calm-hub-ui-guide-split-sequential"
        output.mkdir(parents=True)
        print(output, flush=True)
        run_sequential(args.source.resolve(), args.deps.resolve(), output)
        return
    if args.output is None:
        parser.error("output is required for non-sequential runs")
    if bool(args.warmup_dir) != bool(args.checkpoint):
        parser.error("--warmup-dir and --checkpoint are required together")
    warmups = ()
    if args.checkpoint:
        indices = [*range(6), *(range(7, 13) if args.checkpoint == 80 else ())]
        warmups = tuple((args.warmup_dir / f"turn-{index:02}.prompt").read_text() for index in indices)
    output = args.output.resolve()
    output.mkdir(parents=True)
    prepared = {}
    schedule = (("mobile", "AB"),) if args.revised_mobile else (("copy", "AB"), ("theme", "BA"), ("mobile", "AB"))
    for task, order in schedule:
        for variant in order:
            folder = output / f"{task}-{variant}"
            folder.mkdir()
            repo = prepare(args.source.resolve(), folder, (task,), variant, args.deps.resolve())
            initial = {path: (repo / path).read_bytes() for path in TASKS[task][1]}
            if task in prepared:
                assert initial == prepared[task][0][3]
            prepared.setdefault(task, []).append((variant, folder, repo, initial))
            if task == "mobile" and not test_panel(repo, folder / "baseline-tests.log"):
                raise SystemExit(f"Seeded desktop suite failed. See {folder / 'baseline-tests.log'}")
    completed = {}
    for task, pairs in prepared.items():
        for attempt in (1, 2):
            results = []
            try:
                for variant, folder, repo, _ in pairs:
                    if attempt == 2:
                        folder = output / f"{task}-{variant}-retry"
                        folder.mkdir()
                        repo = prepare(args.source.resolve(), folder, (task,), variant, args.deps.resolve())
                    print(f"Running {task} {variant} (attempt {attempt})", flush=True)
                    revised_mobile = task == "mobile" and (args.revised_mobile or args.use_revised_mobile)
                    result = run(folder, repo, task, variant, revised_mobile, warmups)
                    (folder / "result.json").write_text(json.dumps(result, indent=2) + "\n")
                    results.append(result)
                completed[task] = results
                report(output, completed, schedule)
                break
            except (subprocess.SubprocessError, StopIteration, IndexError, ValueError) as exc:
                (folder / "invalid.txt").write_text(str(exc) + "\n")
                print(f"Invalid {task} {variant}: {exc}", flush=True)

    report(output, completed, schedule)
    if len(completed) != len(schedule):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
