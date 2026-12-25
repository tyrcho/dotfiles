# Output Format

The report has these sections in this order: **Linter**, **Findings**, **Details**, **Coverage**, **Files**, **Verification**. A slice reviewer returns Findings, Details, Coverage and Files. The orchestrator adds Linter and Verification (see the skill's *Verification and Aggregation*). No summary, no recommendations — facts only.

## Linter

A `## Linter` section. One `###` subsection per detected language. The subsection heading states the tool name and issue count:

    ### Go — golangci-lint: 3 issues

    | File | Line | Rule | Message |
    |------|------|------|---------|
    | pkg/aws/crawler.go | 42 | errcheck | error return value of `Close()` not checked |
    | pkg/aws/crawler.go | 55 | gofmt | file needs formatting |

    **Commands**
    - Diff: `gofmt -d ./pkg/aws/`
    - Apply: `golangci-lint run --fix ./pkg/aws/ && gofmt -w ./pkg/aws/`
    - Relaunch: `golangci-lint run ./pkg/aws/`

If a linter was skipped (binary not found or config absent), emit only the heading:

    ### TypeScript — eslint: skipped (.eslintrc not found)

If a linter ran and found 0 issues, emit only the heading with a ✅:

    ### Python — ruff: 0 issues ✅

If all linters across all languages report 0 issues, replace the entire section with:

    ## Linter: all clean ✅

The `## Linter` section is produced by the main session from the data collected in step 3 — it is never written by subagents.

## Title

A single `# Review: <target>` heading. Examples: `# Review: DataDog/dogweb#12345`, `# Review: path/to/folder`, `# Review: <doc-url>`. Multi-slice assembly is handled in *Process* step 6, not at the per-section level. Slice reviewers do not write the title.

## Findings

A `## Findings` section grouped by priority. One `#### P<n>` subsection per priority that has at least one finding (P0 first, then P1, …, P4). **Hide priorities with zero findings entirely** — do not emit empty headings. Inside each group, a numbered list ordered by confidence (`high` before `medium`), then by file path. In a multi-slice report each row names its slice before the details link: `(slice: <name>)`. Each row is a one-line summary with an internal link to the matching anchor in Details. State facts; no opinion, no judgement.

    ## Findings

    #### P0
    1. [GO] `pkg/aws/crawler.go:42` — silent error swallow in `Crawl` → [details](#f1)

    #### P1
    2. [GEN] `pkg/cache/keys.go:12` — Single Source of Truth: `cskvCacheSection` mirrors EC2 crawler constants → [details](#f2)

Numbering is **continuous across priority groups** (1, 2, 3 …) so each finding has a unique anchor target. The `[TAG]` prefix remains on every row; the `[Px]` prefix from earlier templates is dropped because the H4 group communicates priority.

A row tagged `[GEN] not reviewed` or `[GEN] subagent failed` is added by the orchestrator under P2. It has no `[details]` link.

If there are zero findings overall, write `_No violations found._` directly under `## Findings` instead of any priority subsections. Details is then omitted; Coverage still emits.

## Details

A `## Details` section grouped by priority — same structure as Findings. One `#### P<n>` subsection per priority that has at least one finding; hide empty priorities. Inside each group, one finding subsection per finding, in the same order as the matching Findings group.

Each finding subsection is preceded by an **explicit anchor** (`<a id="fN"></a>`) so Findings → Details links resolve regardless of how the renderer slugs the heading text. The heading itself is the principle name as a markdown link to the rule file, followed by ` — <Specific Issue>`. The `[TAG]` prefix stays on the heading. There is **no separate "Principle" field** below the heading — the link in the heading replaces it.

    ## Details

    #### P0

    <a id="f1"></a>
    ##### [GO] [Fail-Fast & Defensive Programming](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Reliability/Robustness%20and%20Safety.md#fail-fast--defensive-programming) — silent error swallow in `Crawl`

    **Location**: `file.py:line_number`

    **Confidence**: high | medium

    **Evidence**: <the code path and a concrete failure scenario that shows the finding is real>

    **Effort**: quick | normal | risky

    **Problem**: <facts only — what the code does and how it diverges from the principle. No opinion, no recommendation.>

    **Before**:
    ```language
    <problematic code>
    ```

    **After**:
    ```language
    <improved code>
    ```

`TAG` is one of `GEN` / `GO` / `PY` / `TS` / `SC` / `HTML` / `CSS` / `DOC` and is required on every heading.

The principle link in the heading points to the rule file on GitHub `main` (branch link is fine — no commit permalink needed):

    https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/<Category>/<File>.md#<anchor>

The heading's principle name must match the rule file's `## H2` heading **verbatim** — do not abbreviate (`Fail-Fast & Defensive Programming`, not `Fail-Fast`).

URL-encoding and slug rules:
- Encode spaces in the file path as `%20`.
- The anchor is GitHub's auto-slug of the H2: lowercase, drop characters outside `[\w\- ]` (apostrophes, colons, ampersands, parens, commas — removed without substitution), collapse whitespace runs to `-`.
- Adjacent-space pairs caused by a dropped `&` or `/` collapse to a double dash.

Examples:

- `## Law of Demeter` → `Architecture/Coupling%20and%20Dependencies.md#law-of-demeter`
- `## DRY: Don't Repeat Yourself` → `Architecture/Organization%20and%20Structure.md#dry-dont-repeat-yourself`
- `## KISS: Keep It Simple, Stupid` → `Clean%20Code/Simplicity%20and%20Minimalism.md#kiss-keep-it-simple-stupid`
- `## Fail-Fast & Defensive Programming` → `Reliability/Robustness%20and%20Safety.md#fail-fast--defensive-programming` *(double dash where `&` was)*

If unsure, the subagent confirms the slug by viewing the rendered rule file on GitHub and copying the auto-generated anchor.

## Coverage

A `## Coverage` section. One `####` subsection per applicable category, in the same order as the *Principle Coverage Checklist*. The heading is a markdown link to the rule file (or the parent folder for multi-file categories like Documentation and Languages) and ends with the score `<passing>/<total>`:

    #### [Category Name](<rule-file-or-folder-url>): <passing>/<total>

**Collapse fully-green categories.** If `<passing> == <total>` (every row ✅), emit **only the heading** — no bullets. The score communicates that every row was considered and none violated.

If at least one row is ❌, emit one bullet per row in that category. Order: all ❌ rows first (in checklist order), then all ✅ rows (in checklist order), so failures lead the section:

- `- ❌ [Principle name](<rule-url>#<anchor>) — <one-line reason>` — violation (reason matches the Findings one-liner)
- `- ✅ [Principle name](<rule-url>#<anchor>)` — no violation

**Always expand acronyms** in the principle name: `Don't Repeat Yourself (DRY)`, `Keep It Simple, Stupid (KISS)`, `You Aren't Gonna Need It (YAGNI)`, `Single Level of Abstraction Principle (SLAP)`, `Single-responsibility, Open-closed, Liskov, Interface-segregation, Dependency-inversion (SOLID)`, `Command-Query Separation (CQS)`.

Example coverage block (mixing a collapsed all-green category and an expanded one):

    #### [Reliability — Maintainability & Operations](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Reliability/Maintainability%20and%20Operations.md): 3/3

    #### [Architecture — Organization & Structure](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Architecture/Organization%20and%20Structure.md): 2/4
    - ❌ [Single Source of Truth](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Architecture/Organization%20and%20Structure.md#single-source-of-truth) — `cskvCacheSection` and `ec2InstanceTagsCacheKey` mirror constants the EC2 crawler must own; should live in a shared package.
    - ❌ [Separation of Concerns](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Architecture/Organization%20and%20Structure.md#separation-of-concerns) — `Crawl` fetches, filters, builds tags, and submits metrics inline.
    - ✅ [Modularity](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Architecture/Organization%20and%20Structure.md#modularity)
    - ✅ [Don't Repeat Yourself (DRY)](https://github.com/tyrcho/text-maps/blob/main/.claude/skills/clobs-review/rules/Architecture/Organization%20and%20Structure.md#dry-dont-repeat-yourself)

Skip a category subsection only if it has zero applicable principles for this slice (e.g. omit the Documentation category when no doc was detected, omit Language-Specific categories for languages not present in the slice).

## Files

A `## Files` section, after Coverage. One row per file of the slice manifest, in manifest order. A script checks it against the planner's measurements, so the orchestrator can verify that nothing was sampled.

    | File | Lines read | Last line | Status |
    |---|---|---|---|
    | `path/to/file.py` | 412 of 412 | `return result` | read in full |
    | `path/to/large.go` | 3000 of 3000 | `}` | read in full (2 chunks) |
    | `path/to/binary.dat` | 0 of 0 |  | not read: binary file |

- `Lines read` is `<lines read> of <total lines>`. A file read in chunks adds the chunks up. It must equal the manifest's line count.
- `Last line` is the last non-empty line without its leading and trailing spaces, cut to its first 40 characters, in backticks (a prefix of at least 20 characters is accepted, so an indented line quoted as it is also passes). Escape a `|` as `\|`. A line that itself contains backticks is wrapped in a longer run of backticks with a space inside (``` `` a `b` `` ```). A line made only of backticks (a closing code fence) is written as it is. It must equal the last line the planner recorded.
- `Status` is `read in full` or `not read: <reason>`. There is no other status: a file is either read completely or reported as not read.
- Every file of the manifest has a row. A missing row counts as `not read`.

## Verification

A `## Verification` section, added by the orchestrator, last in the report. It is a short list:

    ## Verification

    - **Shown**: 14 findings confirmed by the verifier.
    - **Dropped**: 3. Refuted: "silent error swallow in `Crawl`" (`pkg/y_test.go:80` already asserts this case). Unverifiable: "unbounded retry" (needs production config).
    - **Not shown**: 12 more findings (P3: 7, P4: 5). Re-run with `--max-findings all`.
    - **Unverified**: 2 findings kept after the verifier failed twice (marked `(unverified)`).
    - **Excluded**: `go.sum`, `vendor/x.go` (lock file, vendored).
    - **Oversize**: `gen/big.go` (one reviewer held more than the budget).
    - **Not listed by GitHub**: 12 files (the API lists at most 3000 files).
    - **Deleted**: `old/helper.go` (reviewed through the diff only).
    - **Not reviewed**: none.
    - **Coverage proof**: self-reported. The check shows that each reviewer reached the end of its files, not that it read the middle.

Omit a bullet when it is empty, except **Not reviewed**, which always appears.

## Important Notes

- **Coverage before depth**: A short list of findings from many categories beats a deep list from one or two.
- **Don't over-engineer**: Suggesting abstractions for single-use code violates YAGNI/KISS.
- **Context matters**: Test code has different standards (DAMP over DRY).
- **Rule of Three**: Don't suggest abstracting until pattern proven with 3+ occurrences.
- **Incidental similarity is not duplication**: Don't merge code that happens to look similar but represents different concepts.
- **Be specific**: Reference exact line numbers and provide concrete before/after code.
- **Tag every finding**: Each violation must carry `[GEN]`, `[<LANG>]` (one of `GO` / `PY` / `TS` / `SC` / `HTML` / `CSS`), or `[DOC]` so the reader can audit principle coverage without rereading the Details section.

## Priority Matrix

A priority says **what happens if the finding is left unfixed**. It does not say how hard the fix is. Rate the consequence, then pick the row.

| Priority | Consequence if left unfixed | Test | Examples |
|----------|-----------------------------|------|----------|
| **P0: Critical** | Security hole, data loss or corruption, or a crash on the main path | Can it be triggered with ordinary input or by an outside party? | SQL injection, unvalidated input that reaches a shell, race that loses writes |
| **P1: High** | A wrong result or a silent failure on a realistic input | Does a normal user or run hit it, with no visible error? | Swallowed error, early return that skips cleanup, a crash on an input the tool is meant to take |
| **P2: Medium** | A wrong result only on an uncommon input, a document that cannot be followed as written, or a real maintenance cost | Does it need an unusual input or a rare setup, or does a step fail when followed literally? | A step with no defined input, knowledge duplicated 3 times, a god class |
| **P3: Low** | A reader is confused, but nothing breaks | Is the behavior correct and only the code, text or test unclear or inconsistent? | Two documents word the same rule differently, long paragraph, magic number, weak test name |
| **P4: Optional** | Taste | Would a linter or formatter be right to fix it? | Formatting, comment cleanup |

**Rules that keep the line clear**

- **Evidence gate.** P0, P1 and P2 need a failure scenario that you reproduced or traced step by step (input, then wrong outcome). A finding without one is P3 at most.
- **Documents.** A finding in a document is P2 only when following the document literally gives a wrong or impossible result (a command that fails, a step with no input, an instruction that contradicts the code's behavior). Repetition, wording, length and drift between two documents without such an effect are P3 or P4.
- **Torn between two levels.** Pick the lower one.
- **One root cause, one finding.** Report it once at the highest level that applies, and list every location in it.
- **Effort never changes the priority.** Give it in the `Effort` line of the finding: `quick` (under 5 minutes), `normal`, or `risky` (no test covers the code: add tests before changing it). A cheap fix to a P3 stays P3.
- **Coordination.** When the change may need a team decision, say so in the finding's **Problem** field.
