# CALM Hub UI guide split pilot

Token counts are cumulative. Total input includes cached input.

| Task | Layout | Total input | Cached input | Uncached input | Output | Requests | Rule checks | Guide output evidence |
|---|---|---:|---:|---:|---:|---:|---|---|
| copy | A | 74,052 | 62,848 | 11,204 | 221 | 3 | exact_edit=pass, scope=pass | None observed |
| copy | B | 98,784 | 87,552 | 11,232 | 230 | 4 | exact_edit=pass, scope=pass | None observed |
| copy | B − A | +24,732 | +24,704 | +28 | +9 | +1 | | |
| theme | B | 129,352 | 107,264 | 22,088 | 433 | 4 | shared_variable=pass, light_value=pass, dark_value=pass, scope=pass | calm-hub-ui/AGENTS.md, calm-hub-ui/docs/agent-guides/theming.md |
| theme | A | 328,698 | 277,888 | 50,810 | 717 | 9 | shared_variable=pass, light_value=pass, dark_value=pass, scope=pass | calm-hub-ui/AGENTS.md |
| theme | B − A | -199,346 | -170,624 | -28,722 | -284 | -5 | | |
| mobile | A | 439,230 | 404,096 | 35,134 | 3,161 | 11 | mobile_hook=pass, desktop_preserved=fail, viewport_tests_added=pass, submitted_suite=pass, reference_suite=fail, scope=pass | calm-hub-ui/AGENTS.md |
| mobile | B | 411,286 | 355,456 | 55,830 | 2,718 | 11 | mobile_hook=pass, desktop_preserved=fail, viewport_tests_added=pass, submitted_suite=pass, reference_suite=fail, scope=pass | calm-hub-ui/AGENTS.md, calm-hub-ui/docs/agent-guides/responsive.md, calm-hub-ui/docs/agent-guides/testing.md |
| mobile | B − A | -27,944 | -48,640 | +20,696 | -443 | +0 | | |

## Run notes

- Six measured sessions used Codex CLI 0.171.0 and `gpt-6.2-sol` at low reasoning effort. Layout A used the unmodified package guide at CALM commit `a036156f3ebd961ab370febdace649a81dc37eee`. Layout B shortened the package guide from 50,958 to 5,103 bytes and moved guidance into seven topic files.
- The copy pair passed exact-edit and scope checks. Neither session returned package guide content in tool output. The split session made one extra request.
- The theme pair passed both color checks and scope checks. The unmodified-guide session ran a wider test suite and investigated a SearchResultsPage test failure. That work is included in its token counts.
- Both mobile sessions passed their submitted suites and failed the guide's byte-for-byte desktop render check. Both also failed three cases in the pinned reference suite, which checks single-section rendering, switching to Configuration, and resetting on control change. The split session returned content from both the responsive and testing guides.
- Guide output evidence records matching text in tool responses. Each task has one measured pair, and the sessions took different tool and verification paths. The token differences describe this pilot.

[Runner](../litm/guide-split-pilot.py) · [Prompts, diffs, scores, and test logs](../litm/guide-split-pilot-artifacts/)

## Revised mobile A/B pair

The revised prompt makes desktop byte preservation, the single Requirement tab, and selection reset explicit. The independent suite checks selection via `aria-selected` and visible content. Changed-file ESLint uses zero warnings as the threshold.

| Task | Layout | Total input | Cached input | Uncached input | Output | Requests | Rule checks | Guide output evidence |
|---|---|---:|---:|---:|---:|---:|---|---|
| mobile | A | 396,656 | 360,960 | 35,696 | 3,322 | 10 | mobile_hook=pass, desktop_preserved=pass, viewport_tests_added=pass, submitted_suite=pass, reference_suite=pass, lint=pass, scope=pass | calm-hub-ui/AGENTS.md |
| mobile | B | 430,426 | 398,592 | 31,834 | 3,145 | 12 | mobile_hook=pass, desktop_preserved=pass, viewport_tests_added=pass, submitted_suite=pass, reference_suite=pass, lint=pass, scope=pass | calm-hub-ui/AGENTS.md, calm-hub-ui/docs/agent-guides/responsive.md, calm-hub-ui/docs/agent-guides/testing.md |
| mobile | B − A | +33,770 | +37,632 | -3,862 | -177 | +2 | | |

Both runs passed all checks, including 21 submitted tests and 22 independent tests each. Both reused the existing document-loading hook and kept the desktop code intact. Both recomputed the control key that the hook already returns. The full workspace suite reported additional failures outside the focused component checks in both sessions.

[Revised prompts, diffs, scores, and logs](../litm/guide-split-pilot-artifacts/revised-mobile/)

## Three-case rerun

Six fresh sessions used the original copy and theme tasks and the revised mobile prompt and rubric.

| Task | Layout | Total input | Cached input | Uncached input | Output | Requests | Rule checks | Guide output evidence |
|---|---|---:|---:|---:|---:|---:|---|---|
| copy | A | 74,156 | 62,848 | 11,308 | 224 | 3 | exact_edit=pass, scope=pass | None observed |
| copy | B | 76,850 | 52,352 | 24,498 | 266 | 3 | exact_edit=pass, scope=pass | calm-hub-ui/AGENTS.md |
| copy | B − A | +2,694 | -10,496 | +13,190 | +42 | +0 | | |
| theme | B | 199,636 | 177,152 | 22,484 | 697 | 6 | shared_variable=pass, light_value=pass, dark_value=pass, scope=pass | calm-hub-ui/AGENTS.md, calm-hub-ui/docs/agent-guides/theming.md |
| theme | A | 164,844 | 141,952 | 22,892 | 762 | 5 | shared_variable=pass, light_value=pass, dark_value=pass, scope=pass | calm-hub-ui/AGENTS.md |
| theme | B − A | +34,792 | +35,200 | -408 | -65 | +1 | | |
| mobile | A | 433,382 | 396,416 | 36,966 | 2,817 | 11 | mobile_hook=pass, desktop_preserved=pass, viewport_tests_added=pass, submitted_suite=fail, reference_suite=pass, lint=pass, scope=pass | calm-hub-ui/AGENTS.md |
| mobile | B | 408,490 | 375,168 | 33,322 | 2,785 | 11 | mobile_hook=pass, desktop_preserved=pass, viewport_tests_added=pass, submitted_suite=pass, reference_suite=pass, lint=pass, scope=pass | calm-hub-ui/AGENTS.md, calm-hub-ui/docs/agent-guides/responsive.md, calm-hub-ui/docs/agent-guides/testing.md |
| mobile | B − A | -24,892 | -21,248 | -3,644 | -32 | +0 | | |

Both layouts passed copy and theme. Both mobile runs preserved the desktop block and passed all 22 independent tests and changed-file lint. The unmodified mobile run failed one submitted test because its desktop assertion queried Requirement content before the mocked fetch completed. The split mobile run passed all 22 submitted tests.

[Rerun prompts, diffs, scores, and logs](../litm/guide-split-pilot-artifacts/three-case-rerun/)

## Long-context follow-up

The [long-context results](litm-guide-split-long-context-results.md) contain the 40% and 80% target runs, raw phase-level counts, per-request API-equivalent costs, and pass scores.
