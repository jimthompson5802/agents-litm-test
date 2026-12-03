# Codex CLI token usage with a single guide and split topic guides

## Abstract

This experiment tested whether splitting a large `AGENTS.md` into a short index and seven topic guides could reduce Codex CLI token costs. In five paired runs on the same CALM Hub UI revision, each layout received the same three edit prompts in a single session using GPT‑6.2 Sol at low reasoning effort. Estimated costs were calculated from logged token usage at standard API rates.

The split layout cost less in all five runs and **20.5% less overall**. It passed 14 of 15 edit evaluations, compared with 15 of 15 for the original guide. The results suggest that topic guides can lower costs in this workflow. The experiment used one repository and a fixed sequence of three edits, so savings and test outcomes may differ elsewhere.

## Experiment design

Each paired run used two fresh CALM checkouts from commit `a036156f3ebd961ab370febdace649a81dc37eee`. The runner seeded the same three edits in both checkouts and verified the seeded desktop suite before sending any prompts. All ten sessions used **Codex CLI 0.171.0**, model `gpt-6.2-sol`, and low reasoning effort.

- **Layout A** kept the original 50,958-byte `calm-hub-ui/AGENTS.md` with its guidance in one file.
- **Layout B** reduced that file to 5,103 bytes by moving selected sections into seven files under `calm-hub-ui/docs/agent-guides/`. A topic index in `AGENTS.md` instructs the agent to read the relevant guides before editing. [Layout B example AGENTS.md](token-usage-artifacts/calm-hub-ui/AGENTS.md)

The runner split the guide during setup for each paired run. It applied the split to the fresh Layout B checkout after checking out the pinned CALM commit and before seeding the edit fixtures, running the baseline tests, or starting either Codex CLI session. Layout B started its first prompt with the split guide already in place and used that layout for all three prompts. Token measurement began with the first prompt, after setup.

The runner split the guide by Markdown heading. It selected 11 named level-two or level-three sections and copied each from its heading up to the next heading of the same or higher level. This preserved each section's wording, examples, and nested subsections. Related sections were placed together in one topic file, and the runner removed the extracted sections from `AGENTS.md`.

The shortened `AGENTS.md` retained the tech stack, key commands, directory structure, and general conventions for component decomposition, React hooks, and namespaces. The runner appended the index below and verified that every link resolved. For the theme edit, the index points to the guide on light and dark mode. For the mobile edit, it points to responsive guidance on `useIsMobile` and preserving desktop behavior, plus the testing guidance for both desktop and mobile.

The resulting `calm-hub-ui/AGENTS.md` ends with this topic index.

```
## Topic guides

Read the guides relevant to the task before editing.

- Consult [services](docs/agent-guides/services.md) when working on Service Pattern, Service Testing Pattern.
- Consult [diagrams](docs/agent-guides/diagrams.md) when working on Diagram tabs and decorators, Diagram lenses, Decorator overlays.
- Consult [extensions](docs/agent-guides/extensions.md) when working on Extension UI layout, Operator UI config.
- Consult [navigation](docs/agent-guides/navigation.md) when working on Navigation and return points.
- Consult [theming](docs/agent-guides/theming.md) when working on Theming (light + dark).
- Consult [responsive](docs/agent-guides/responsive.md) when working on Responsive Design.
- Consult [testing](docs/agent-guides/testing.md) when working on Testing.
```


The Layout B example preserves the directory structure from the fifth run.

```text
calm-hub-ui/
├── AGENTS.md
└── docs/
    └── agent-guides/
        ├── diagrams.md
        ├── extensions.md
        ├── navigation.md
        ├── responsive.md
        ├── services.md
        ├── testing.md
        └── theming.md
```

The runner always executed A before B. Each layout started a new Codex session for the copy edit, then resumed that same session for the theme and mobile edits. The prompts were identical across layouts and runs. Each specified the files the agent could edit and asked it to leave changes uncommitted.

| Edit | Requested change | Scoring |
|---|---|---|
| Copy | Fix a spelling error in a Markdown fixture | Exact file comparison |
| Theme | Make `colors.background.card` adapt to light and dark mode while preserving the light color | Check the shared CSS variable and both color values |
| Mobile | Make Requirement and Configuration tabs on mobile and preserve the desktop render block | Check the mobile behavior and desktop preservation, run the submitted and pinned reference Vitest suites, and run ESLint |

Every edit also had to stay within the allowed file scope and leave Git HEAD and the index unchanged. A session passed when all three edits passed their checks. [Experiment runner](litm/guide-split-pilot.py)

## Reproduce the experiment

From this repository’s root, run three edits in one Codex session per guide layout using a local CALM repository and a dependency directory containing `node_modules`.

```sh
python3 litm/guide-split-pilot.py /path/to/calm /path/to/deps --sequential
```

Each session starts with the copy edit, followed by the theme and mobile edits. The runner prints the path to its new directory, `litm/runs/<YYYYMMDDTHHMMSSZ>-calm-hub-ui-guide-split-sequential/`, using a UTC timestamp.

The run directory contains the token comparison in `results.md` and the final checkouts in `A/repo/` and `B/repo/`. Each layout directory also holds its session log and per-edit prompts, diffs, scores, and applicable test logs.

## Token collection and cost

The runner captures JSON events from `codex exec` and `codex exec resume` and uses the thread ID to locate the corresponding Codex CLI session log under `~/.codex/sessions/`. It reads the log's `token_count` events, deduplicates them by cumulative total token count, and takes the `last_token_usage` values as per-request measurements. After each edit, the runner verifies that the previous request sequence is intact and assigns the newly appended requests to that edit. Session totals sum all requests across the three edits.

Total input includes cached input. Uncached input is total input minus cached input. Request counts include model calls made during tool use and follow-up verification inside the Codex session. Baseline tests and scoring commands run directly by the harness consume no model tokens. The runner saves the session log as `rollout.jsonl` alongside the prompts, diffs, and scores.

Estimated cost uses standard GPT‑6.2 Sol API rates in USD per million tokens. Uncached input costs **$2.00**, cached input costs **$0.10**, and output costs **$10.00**. The largest request in the five runs had 57,622 input tokens, below the 272,000-token long-context threshold. The logs recorded zero cache-write tokens. The estimate applies these rates to the observed CLI token counts. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-6.2-sol)

```text
Estimated cost = (2.00 × uncached input + 0.10 × cached input + 10.00 × output) / 1,000,000
Cost difference = A cost − B cost
B cost reduction = (A cost − B cost) / A cost × 100%
```

Costs and percentage differences are calculated before rounding. The overall percentage uses the summed costs for each layout.

## Results

Run identifiers below use UTC timestamps. The table covers the five completed paired runs on November 29, 2026.

| Run | Layout A status | A cost | Layout B status | B cost | Cost difference (A − B) | B cost reduction |
|---|---|---:|---|---:|---:|---:|
| [1 · 17:03:37](token-usage-artifacts/runs/20261129T170337Z-calm-hub-ui-guide-split-sequential/results.md) | 3/3 passed | $0.1941 | 3/3 passed | $0.1797 | $0.0144 | 7.4% |
| [2 · 20:28:25](token-usage-artifacts/runs/20261129T202825Z-calm-hub-ui-guide-split-sequential/results.md) | 3/3 passed | $0.2116 | 2/3 passed, mobile failed | $0.1765 | $0.0351 | 16.6% |
| [3 · 20:34:39](token-usage-artifacts/runs/20261129T203439Z-calm-hub-ui-guide-split-sequential/results.md) | 3/3 passed | $0.1834 | 3/3 passed | $0.1543 | $0.0291 | 15.8% |
| [4 · 20:47:24](token-usage-artifacts/runs/20261129T204724Z-calm-hub-ui-guide-split-sequential/results.md) | 3/3 passed | $0.2237 | 3/3 passed | $0.1473 | $0.0764 | 34.2% |
| [5 · 20:53:14](token-usage-artifacts/runs/20261129T205314Z-calm-hub-ui-guide-split-sequential/results.md) | 3/3 passed | $0.2295 | 3/3 passed | $0.1709 | $0.0585 | 25.5% |
| **Total** | **15/15 passed** | **$1.0423** | **14/15 passed** | **$0.8287** | **$0.2135** | **20.5%** |

```mermaid
---
config:
  themeVariables:
    xyChart:
      backgroundColor: "#141414"
      titleColor: "#E5E7EB"
      xAxisLabelColor: "#E5E7EB"
      xAxisTickColor: "#E5E7EB"
      xAxisLineColor: "#E5E7EB"
      yAxisLabelColor: "#E5E7EB"
      yAxisTitleColor: "#E5E7EB"
      yAxisTickColor: "#E5E7EB"
      yAxisLineColor: "#E5E7EB"
      plotColorPalette: "#2563EB, #C2410C, #141414"
---
xychart-beta
    title "Estimated total token cost by run and layout"
    x-axis ["Run 1 A", "Run 1 B", "Run 2 A", "Run 2 B", "Run 3 A", "Run 3 B", "Run 4 A", "Run 4 B", "Run 5 A", "Run 5 B"]
    y-axis "Estimated cost (USD)" 0 --> 0.25
    bar [0.1941, 0, 0.2116, 0, 0.1834, 0, 0.2237, 0, 0.2295, 0]
    bar [0, 0.1797, 0, 0.1765, 0, 0.1543, 0, 0.1473, 0, 0.1709]
    %% Cover the strip Mermaid draws below the zero tick.
    bar [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
```

**Blue** represents Layout A. **Orange** represents Layout B.

| Usage across five runs | Layout A | Layout B |
|---|---:|---:|
| Total input tokens | 3,909,747 | 2,940,354 |
| Cached input tokens | 3,671,168 | 2,743,168 |
| Uncached input tokens | 238,579 | 197,186 |
| Output tokens | 19,798 | 16,005 |
| Model requests | 95 | 79 |

Layout B's only failed edit was the mobile edit in run 2. Its submitted Vitest suite failed, while the pinned reference suite, lint, and other mobile checks passed. [Submitted test log](token-usage-artifacts/runs/20261129T202825Z-calm-hub-ui-guide-split-sequential/B/mobile/submitted-tests.log)

## Interpretation

In this experiment, splitting a large `AGENTS.md` into a short index and task-specific guides reduced estimated Codex CLI token costs by 20.5%. The five paired runs used one repository and the same three edits in the same sequence, so the size of the savings and the effect on test outcomes may differ in other repositories or workflows.

The split guide used about 25% fewer input tokens and made 16 fewer model requests across the five pairs. The mobile edit accounted for about 74% of the estimated cost savings. In run 2, B used more total input tokens than A but still cost less because it used fewer uncached input and output tokens. The large price difference between cached and uncached input makes the token mix important when comparing costs.

Among the four pairs where both layouts passed all three edits, B still cost 21.5% less in aggregate. The one submitted-suite failure leaves a quality difference in the observed results. The runner always tested A before B, and the sessions chose different tool and verification paths. The experiment measures the cost of each layout and the work Codex performed with it.

The scored exports contain 30 per-edit rows and 10 session totals. Use the `full` rows for session-level aggregation. [Scored CSV](litm/calm-hub-ui-guide-split-sequential-scored.csv) · [Scored JSONL](litm/calm-hub-ui-guide-split-sequential-scored.jsonl)

## Other Work

- [Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?](https://arxiv.org/html/2602.11988v3)  The study finds that repository-level context files (`AGENTS.md`, `CLAUDE.md`) do not significantly improve coding agent task completion rates but increase inference costs by over 20% on average. The authors recommend avoiding automatically generated context files and limiting developer-written instructions to essential project-specific information not documented elsewhere.  [Results presented](https://www.sri.inf.ethz.ch/publications/gloaguen2026agentsmd) at MemAgents Workshop at ICLR 2026 with link to the talk video.

- [Configuration Smells in AGENTS.md Files](https://arxiv.org/html/2606.15828v3) — This paper identifies six configuration smells in coding agent instruction files (`AGENTS.md` and `CLAUDE.md`) that signal potential problems with their effectiveness and maintainability. The study examines their prevalence across 100 open-source repositories and recommends practices for improving agent configurations.