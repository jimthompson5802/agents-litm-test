"""Archive the long-context pilot and report token and cost comparisons."""

import argparse
import json
import runpy
from pathlib import Path
from shutil import copy2

ARTIFACTS = Path(__file__).resolve().parent / "guide-split-pilot-artifacts"
TASKS = ("copy", "theme", "mobile")
MEASURES = ("input_tokens", "cached_input_tokens", "uncached_input_tokens", "output_tokens")


def load_run(directory, task, variant):
    for suffix in ("-retry", ""):
        run = directory / f"{task}-{variant}{suffix}"
        if (run / "result.json").is_file():
            return run, json.loads((run / "result.json").read_text())
    raise ValueError(f"No result for {task}-{variant} in {directory}")


def cost_delta(a, b):
    return f"{b - a:+.5f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint_40", type=Path)
    parser.add_argument("checkpoint_80", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    runner = runpy.run_path(str(Path(__file__).with_name("guide-split-pilot.py")))
    lines = [
        "# CALM Hub UI long-context token costs", "",
        "A uses the unmodified package guide. B uses the topic guides. "
        "Each session performs one edit after replaying archived source-excerpt prompts. "
        "The 40% warm-up uses turns 00–05, and the 80% warm-up also uses turns 07–12. "
        "The earlier experiment's midpoint edit is omitted.", "",
        "Costs are Standard API equivalents. The short-context rates per million tokens are "
        "$2 uncached, $0.10 cached, $2.50 cache writes, and $10 output. Above 272,000 "
        "input tokens in one request, input and cache rates double and output costs $15. "
        "[OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol)", "",
        "## Cost comparison", "",
        "| Target | Task | A edit | B edit | Edit B − A | Warm-up B − A | Full B − A | Score A / B |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for task in TASKS:
        fresh = [load_run(ARTIFACTS / "three-case-rerun", task, v)[1] for v in "AB"]
        a, b = ((r["uncached_input_tokens"] * 2 + r["cached_input_tokens"] * .10
                 + r["output_tokens"] * 10) / 1_000_000 for r in fresh)
        score = " / ".join("Pass" if r["full_pass"] else "Fail" for r in fresh)
        lines.append(f"| Fresh | {task} | ${a:.5f} | ${b:.5f} | {cost_delta(a, b)} | — | — | {score} |")
    detail = [
        "", "## Raw counts", "",
        "| Target | Task | Guide | Actual context | Compactions before edit | Phase | Total input | Cached input | Uncached input | Cache writes | Output | Requests | Long requests | Cost USD |",
        "|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for target, directory in ((40, args.checkpoint_40), (80, args.checkpoint_80)):
        for task in TASKS:
            pair = []
            for variant in "AB":
                run, result = load_run(directory, task, variant)
                if task == "mobile":
                    panel = runner["PANEL"]
                    original = runner["command"](run / "repo", "git", "show", f"{runner['BASE']}:{panel}")
                    desktop = runner["desktop_preserved"]((run / "repo" / panel).read_text(), original)
                    if desktop != result["checks"]["desktop_preserved"]:
                        result["desktop_preserved_before_scorer_fix"] = result["checks"]["desktop_preserved"]
                        result["checks"]["desktop_preserved"] = desktop
                        result["full_pass"] = all(result["checks"].values())
                pair.append(result)
                context = 100 * result["checkpoint_input"] / result["checkpoint_window"]
                dest = ARTIFACTS / "long-context" / str(target) / run.name
                dest.mkdir(parents=True, exist_ok=True)
                for file in run.iterdir():
                    if file.name in {"result.json", "prompt.md", "diff.patch"} or file.name.endswith("-tests.log") or file.name == "lint.log":
                        copy2(file, dest / file.name)
                (dest / "result.json").write_text(json.dumps(result, indent=2) + "\n")
                for phase in ("warmup", "edit", "full"):
                    values = result["phases"][phase]
                    metrics = (*MEASURES[:3], "cache_write_input_tokens", "output_tokens",
                               "requests", "long_requests")
                    counts = " | ".join(f"{values[key]:,}" for key in metrics)
                    detail.append(f"| {target}% | {task} | {variant} | {context:.2f}% | "
                                  f"{result['checkpoint_compactions']} | {phase} | {counts} | {values['cost_usd']:.5f} |")
            a, b = (r["phases"] for r in pair)
            deltas = " | ".join(cost_delta(a[p]["cost_usd"], b[p]["cost_usd"])
                                for p in ("edit", "warmup", "full"))
            score = " / ".join("Pass" if r["full_pass"] else "Fail" for r in pair)
            lines.append(f"| {target}% | {task} | ${a['edit']['cost_usd']:.5f} | "
                         f"${b['edit']['cost_usd']:.5f} | {deltas} | {score} |")
    detail.extend([
        "", "The desktop score compares the original render block through the end of its component. "
        "The initial scorer compared through the end of the file, which incorrectly rejected a preserved "
        "desktop block followed by a new mobile helper. Archived scores use the corrected comparison.",
        "", "[Session artifacts](litm/guide-split-pilot-artifacts/long-context/)",
    ])
    args.report.write_text("\n".join(lines + detail) + "\n")


if __name__ == "__main__":
    main()
