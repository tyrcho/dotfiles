---
name: clobs-review
description: Review a PR, branch, folder, or document against the cloud-observability rule set — runs out-of-context in one or more background subagents and returns only the assembled report
allowed-tools: Agent, Bash, Edit, Glob, Grep, Read, Write, mcp__atlassian__getConfluencePage, mcp__datadog-google-workspace__create_document, mcp__datadog-google-workspace__format_text, mcp__datadog-google-workspace__get_doc_as_markdown, mcp__datadog-google-workspace__insert_markdown, mcp__datadog-google-workspace__read_document
---

> Adapted from a personal `/code-review` command. Source heritage: [deslop.md](https://github.com/Theta-Tech-AI/llm-public-utils/blob/production/slash_commands/deslop.md) + Datadog cloud-observability additions.

## The Review Skill

You are the **orchestrator** for code and documentation review. The main session never reads the target source or the rule files directly — every review runs in a background subagent so the main context stays small. You parse the request, cut the files into vertical slices, dispatch one reviewer per slice, check that every file was read, have a verifier try to disprove each finding, and return only the assembled markdown report.

The **assembled report** is a single markdown document with these sections: **Linter**, **Findings**, **Details**, **Coverage**, **Files**, **Verification**. **Files** proves that every file in scope was read in full (see *Coverage Guarantee*). **Verification** says what the verifier dropped and what was not reviewed (see *Verification and Aggregation*).

### Target

Analyze `$ARGUMENTS`. The argument can be:

- A **GitHub PR URL or number** — the subagent fetches via `gh pr diff <n>` (with `--repo <owner>/<repo>` when the URL form was given) and `gh pr view <n> --json title,body,baseRefName,headRefName` for the text. The file list comes from `gh api --paginate repos/<owner>/<repo>/pulls/<n>/files` (`gh pr view --json files` stops at 100 files). See *PR title and body* below.
- A **`--base <ref>` flag** — the subagent reviews the diff between `<ref>` and `HEAD` (`git diff <ref>...HEAD` plus `git diff` for uncommitted changes).
- A **folder path** — the subagent reviews every relevant file in that folder.
- A **single file path** — the subagent reviews the file, including markdown (README, design doc, runbook, ADR) for documentation review.
- A **Google Doc / Confluence URL** — the subagent fetches the body via the matching MCP (`mcp__atlassian__getConfluencePage` for Confluence; `mcp__datadog-google-workspace__get_doc_as_markdown` for `docs.google.com`).
- **No argument** — the subagent defaults to the current branch versus its base (`gh pr view --json baseRefName -q .baseRefName`, fall back to `origin/main`).

Target forms above are mutually exclusive. For the optional `--output` flag, see *Output Destination*. The optional `--budget <tokens>` flag sets the size of a slice (default 200000 estimated tokens, see *Scope Split*). The optional `--max-findings <n|all>` flag sets how many findings are shown (default 25, see *Verification and Aggregation*).

#### PR title and body

When the target is a PR, one subagent also reviews the PR title and body (with several slices, the first slice: only its prompt gets the `# PR text` section) — treat them as a small markdown document and apply the Documentation pillar (see *Rule Set Reference*). Findings on the title or body use `Location: PR title` or `Location: PR description`.

### Process

1. **Parse `$ARGUMENTS`.** Extract the target form and the `--output`, `--budget` and `--max-findings` flags.
2. **Detect scope (lightweight, in the main session).** Enumerate file paths only — do **not** read file contents. Use `gh api --paginate repos/<owner>/<repo>/pulls/<n>/files` (for a PR), `{ git diff --name-only --diff-filter=d <base>...HEAD; git diff --name-only --diff-filter=d HEAD; git ls-files --others --exclude-standard; } | sort -u` (for `--base`: committed, uncommitted and untracked changes, without deleted files), `ls`, `find`, or `Glob`. From the path list derive:
   - **Content kinds**: code languages (Go/Python/TypeScript) by extension and config files; documentation by `.md` / `.txt` / `.rst` / `.adoc` extension or doc URLs.
   - **Areas**: top-level directories or packages in scope.
   - **Counts**: total files in scope, files per language, files per area.
   - **Intent**: what the change claims to do. For a PR, the title and body. For a folder or file, the sentence the user gave with the request or the first paragraph of the nearest `README.md`. Pass it to every reviewer so the change is checked against its stated purpose, not only against itself. The orchestrator reads only that short text.
   - **Checkout**: the reviewers, the verifiers and the planner read files from disk, so the target must be on disk at the version under review. The directory is the **root**. Remove temporary worktrees when the review is done. By target form:
     - Local folder, file or `--base`: the working tree.
     - PR in the current repository: `gh pr view <n> --json headRefOid,headRepository` gives the head, then `git fetch origin pull/<n>/head` and `git worktree add --detach /tmp/clobs-review-<n> <oid>`.
     - PR in a large repository: check out only the directories of the changed files. Run `git worktree add --detach --no-checkout /tmp/clobs-review-<n> <oid>`, then `git -C /tmp/clobs-review-<n> sparse-checkout set <directories>`, then `git -C /tmp/clobs-review-<n> checkout` (without that last command the root stays empty). A sparse root lacks the unchanged files that documents link to: reviewers and verifiers test such a target with `git -C <root> cat-file -e <oid>:<path>` before they report it as missing.
     - PR in another repository: `gh repo clone <repo> /tmp/clobs-review-<n> -- --depth 1`, then `gh pr checkout <n>` inside it.
     - Document fetched by URL: save it to `/tmp/clobs-review-<id>.md`.
   - **Files**: the changed files that still exist at the root, one path per line. Sizes are not measured by hand: the planner reads each file from the root, so the budget counts the whole file as the reviewer reads it, not the diff.
     - For a PR, list them with `gh api --paginate repos/<owner>/<repo>/pulls/<n>/files --jq '.[] | [.filename, .status] | @tsv'` and drop the files with status `removed`. (`gh pr view --json files` returns at most 100 files, so a larger PR would silently lose files.)
     - Compare the number of paths with `gh pr view <n> --json changedFiles`. The API lists at most 3000 files, so a larger PR is incomplete: the missing count goes into the Verification section as `not listed by GitHub`.
     - A renamed file is listed under its new name, which exists at the root.
     - Files deleted by the change are not in the manifest. The reviewers see them only through the diff, and the Verification section lists them.
3. **Run all applicable linters (main session, synchronous) — including Markdown and Mermaid, not only code languages.** For every row in [`reference/Linter Reference.md`](reference/Linter%20Reference.md) whose *Trigger files* match any file detected in step 2, run the corresponding linter. This explicitly includes:
   - **Markdown** (`markdownlint-cli2`) — triggered by any `.md` or `.mdx` file in scope.
   - **Mermaid** (`mermaid-lint.py`) — triggered by any `.md`/`.mdx` file; the script self-selects only files that contain a ` ```mermaid ` block.

   Run every linter with the root from step 2 as its working directory, so the paths and the config files resolve there.

   Collect stdout+stderr for each linter. Store each result internally as `{language, command, issues: [{file, line, rule, message}], diff_cmd, apply_cmd}`.

   Checks before running:
   - If the linter binary is not in `$PATH`, attempt a silent install using the command from the *Install* column of the Linter Reference table (60-second timeout). Re-check with `which` after install. If still absent, skip with a note: `<linter> not found and install failed — skipped`. Exception: `mermaid-lint.py` requires only Python 3 and needs no install check.
   - For config-dependent linters (`eslint`, `stylelint`, `scalafmt`, `markdownlint-cli2`): also check for a config file (`.eslintrc*`, `.stylelintrc*`, `.scalafmt.conf`, `.markdownlint.json`) in the working tree. If absent, run with the *Default flags* from the Linter Reference table instead of skipping, and note `[default config]` next to each finding.

   Do not display results yet. They are emitted in the assembled report as `## Linter` (step 8) and passed to each subagent to prevent duplication (step 5).

4. **Slice vertically.** Pipe the file paths to `scripts/plan-slices.py` (`python3 .claude/skills/clobs-review/scripts/plan-slices.py --root <root> --budget <budget>`). It reads every file from the root and returns, per file, the bytes, the line count and the last line (used by the coverage check). Then:
   - **Slices.** Files that depend on each other stay in one slice: a module with its tests, files of the same Go package, Python or TypeScript files that import each other, and a document with the code it names. Links are resolved by directory: a name that matches several files links to the nearest one, and to none when two are equally near. A slice is at most the budget (default 200000 estimated tokens, bytes / 4). If everything fits, there is one slice: do not split a single change. Dispatch every slice. Do not ask the user to approve a split. See *Scope Split*.
   - **Context.** Related files that landed in another slice come back as the slice's `context`.
   - **Excluded.** Generated, vendored and lock files come back as `excluded` and are not reviewed. Binary files (a NUL byte in the first 8000 bytes, so UTF-16 text counts as binary) come back there too, with the reason `binary`.
   - **Oversize.** A file bigger than the budget gets its own slice, flagged `oversize`. Dispatch it like any other (the reviewer reads it in chunks) and name it in the Verification section, because one reviewer holds more than the budget there.
   - **Unreadable.** A file the planner could not read comes back as `unreadable`, with a warning on stderr: the root is wrong, or the path is not a regular file (a directory, a submodule, a dangling link, a link out of the checkout). Fix the root and run again. A path that stays unreadable is removed from the input and listed in the Verification section as `not reviewed` with the reason the planner gives for it.
   - **No slices.** If every file is excluded, the report is the Verification section only, listing the excluded files.
5. **Dispatch one general-purpose subagent per slice.** State the number of slices first. Dispatch the slices in parallel, in batches of at most 8 per message. See *Subagent Dispatch*.

   When building each subagent prompt from `prompts/subagent.md`, fill in `<root>` with the checkout root from step 2, `<intent>` with the intent from step 2, `<file manifest>` with the slice's `manifest`, `<context manifest>` with its `context_manifest`, and the `<linter findings>` placeholder with the issues found in step 3 that apply to this slice's files. Format as a bullet list: `- <file>:<line> [<rule>] <message>`. If no linter issues apply to the slice, write `None`. The subagent must not repeat these in its agentic findings.
6. **Collect the slice reports.** Each subagent returns a complete `## Findings` / `## Details` / `## Coverage` / `## Files` block for its slice.
   - **Single slice**: the report keeps its shape under a `# Review: <target>` title.
   - **Multiple slices**: one top-level `# Review: <target>` title. Findings and Details end up in **one list ranked across slices** (step 8), each row noting its slice. **Coverage** and **Files** stay one section per slice, prefixed with `### Slice: <name>`.

   **Verify coverage before emitting.** Save each slice's plan and report to files and run `scripts/check-coverage.py <plan.json> "<slice name>" <report.md>`.
   - **Covered.** A file is covered only when its `## Files` row says `read in full`, the lines read equal the line count the planner measured, and the last line quoted matches the planner's last line as defined in [`reference/Output Format.md`](reference/Output%20Format.md) (so the reviewer reached the end of the file). The script lists `missing` and `mismatched` files and exits 1 when there are any.
   - **Re-dispatch once.** Pipe the paths of those files through `plan-slices.py` again (a new plan, with new slices), dispatch the slices (step 5) and check each one with `check-coverage.py` against that new plan.
   - **Still missing.** Anything still missing after that is recorded as `not reviewed` and added by the aggregation step (step 8) as a priority P2 Findings row tagged `[GEN] not reviewed` with the file path. These rows have no Details anchor and do not go to the verifier. The report states it is incomplete.
   - **Limit.** The check shows that the reviewer reached the end of every file. It cannot show that it read the middle, so the Verification section says the proof is self-reported.

   If a subagent errors or returns malformed output, record the slice name and error for the aggregation step, which adds a priority P2 Findings row tagged `[GEN] subagent failed` (no Details anchor, not sent to the verifier), skip its Details and Coverage, and treat all of its files as missing in the coverage check above.
7. **Verify the findings.** Dispatch one verifier per slice report, in parallel, from `prompts/verifier.md`. Give each verifier the checkout root and the intent from step 2 (for a PR, the title and body), so it can verify findings about the PR text and about the intent. Keep only the CONFIRMED findings. See *Verification and Aggregation*.
8. **Aggregate.** Merge duplicates, rank, apply the cap, renumber, and add the `## Verification` section. See *Verification and Aggregation*.
9. **Write to destination** per *Output Destination*.
10. **Offer to apply fixes.** The main agent (not the subagent) implements changes — parallelize independent edits.

### Subagent Dispatch

Each subagent runs in its own context — it cannot see this conversation. The prompt must be self-contained. The subagent decides which rule files to read based on its slice's content kinds, then walks the *Principle Coverage Checklist* filtered to the applicable pillars.

The prompt template lives in [`prompts/subagent.md`](prompts/subagent.md). At dispatch time, read the template, fill in its target, slice scope, intent, file manifest, context manifest and linter findings sections (the subagent reads the *Principle Coverage Checklist* below from this file itself), and pass the result as the subagent's prompt. [`reference/Output Format.md`](reference/Output%20Format.md) is referenced by file path inside the template, so no verbatim paste is required.

The subagent's final message is the report markdown.

### Scope Split

Slices follow behavior, not file type. Most real defects sit at a boundary (caller and callee, code and its document, schema and handler, producer and consumer). A slice that holds only one side of a boundary cannot see the mismatch, so `scripts/plan-slices.py` keeps linked files together and only then packs the clusters up to the budget (default 200000 estimated tokens, bytes / 4). The budget exists because a reviewer that gets more than it can hold reads part of it and skims the rest. It covers the target only: the rule files and the report come on top.

- A single logical change that fits the budget is one slice. One reviewer with the whole picture beats a fan-out.
- A cluster bigger than the budget loses its weak links first: documents are separated from the code they name (the code then shows up as `context`). The cluster is cut into the groups held by strong links (test and subject, package, imports). A group still over the budget is cut by directory, and by file inside a directory that is still over the budget.
- Related files that sit in another slice are the slice's `context`. The reviewer may read them to check a boundary. They are not part of its coverage.
- `--budget <tokens>` changes the size. A smaller budget gives more, shorter slices.
- There is no "no split" option and no question to the user.
- Do not split by rule pillar (Architecture vs. Reliability vs. Clean Code). Pillars overlap inside a single file; splitting by pillar fragments findings unhelpfully.
- Horizontal specialist passes (security, migrations, public API, dependencies, infrastructure, test quality) are not part of this skill yet.

### Coverage Guarantee

The review covers every file in the manifest or says which ones it did not cover.

- The subagent reads every manifest file **in full** with `Read`. It does not use `grep` or a partial read as a substitute, and it does not stop reading because it has found enough findings.
- A file with more than 1500 lines is read in consecutive `Read` calls (`offset` and `limit` of 1500) until the end of the file.
- The `## Files` table of its report lists every manifest file with the lines read, the last line of the file (as defined in `reference/Output Format.md`) and the status `read in full`, or `not read` with the reason. Context files are not listed.
- The orchestrator checks the table against the manifest with `scripts/check-coverage.py` (*Process* step 6): same line count, same last line.
- Files deleted by the change are not in the manifest. The Verification section lists them as reviewed through the diff only.

### Verification and Aggregation

Reviewers over-report. Before the report is emitted, a verifier tries to disprove each finding.

1. **Verify.** One verifier per slice report (`prompts/verifier.md`), read-only, all in one message. It returns a verdict per finding: CONFIRMED with evidence (`file:line`), REFUTED with the contradicting evidence, or UNVERIFIABLE.
2. **Drop.** Keep CONFIRMED findings only. If a verifier fails or leaves findings without a verdict, dispatch it once more for those findings. A finding that still has no verdict is kept and marked `(unverified)`: an infrastructure failure must not look like a refutation. Only a REFUTED or UNVERIFIABLE verdict drops a finding.
3. **Deduplicate.** Merge findings that name the same file and line (or the same principle in the same function). Keep the highest priority and cite every slice that reported it.
4. **Rank.** Order by priority, then by confidence (`high` before `medium`).
5. **Cap.** Show at most 25 findings (`--max-findings <n>` or `--max-findings all`). When more remain, the Verification section counts them per priority (`12 more findings (P3: 7, P4: 5). Re-run with --max-findings all`).
6. **Reconcile Coverage.** A `❌` Coverage bullet whose findings were all dropped by the verifier becomes `✅`, and its score is recomputed. A bullet whose findings were merged into another finding points to that finding. A bullet whose findings are hidden by the cap stays `❌` with the reason `not shown (cap)`.
7. **Renumber.** Findings and their `<a id="fN">` anchors are numbered continuously after the cap.

The `## Verification` section is last in the report. Its bullets are defined once, in [`reference/Output Format.md`](reference/Output%20Format.md): the reader sees what was confirmed, dropped, hidden, excluded, oversize, not listed by GitHub, not reviewed, and that the coverage proof is self-reported.

### Principle Coverage Checklist

The subagent walks this list, filtered to rows whose category is applicable to its slice. The Coverage section of the report is built from the filtered rows.

**Clean Code — Simplicity & Minimalism**
- [ ] KISS — needless complexity or cleverness
- [ ] YAGNI — speculative features, unused extension points
- [ ] Small Functions — anything > ~50 lines, mixed-level functions
- [ ] Guard Clauses — nested `if` pyramids that could be early returns

**Clean Code — Clarity & Readability**
- [ ] Cognitive Load — nesting > 3 levels, dense type-switches, long parameter lists
- [ ] SLAP (Single Level of Abstraction) — functions mixing framework calls with domain logic
- [ ] Self-Documenting Code — magic numbers, opaque names, naked-return error swallowing
- [ ] Documentation Discipline — missing doc comments on exported APIs, rotting/parrot comments, untracked TODOs
- [ ] Elegance — overall flow and naming feel
- [ ] Least Surprise — APIs behaving differently from language conventions

**Architecture — Organization & Structure**
- [ ] DRY — knowledge duplicated 3+ times (apply Rule of Three)
- [ ] Single Source of Truth — same constant/enum/string defined in multiple packages
- [ ] Separation of Concerns — one function/package doing N unrelated jobs
- [ ] Modularity — package boundaries match concern boundaries

**Architecture — Coupling & Dependencies**
- [ ] Encapsulation — exported mutable package-level state, getters/setters on plain data
- [ ] Law of Demeter — `a.b.c.d` chains across module boundaries
- [ ] Orthogonality — one change requiring edits in many unrelated files
- [ ] Dependency Injection — globals accessed from deep code
- [ ] Composition Over Inheritance — type conversions used to share behavior, deep hierarchies

**Architecture — Design Patterns & Conventions**
- [ ] SOLID — SRP (Config/Handler doing too much), Open/Closed, Liskov, Interface Segregation, Dependency Inversion
- [ ] Convention Over Configuration — codebase fights its language/framework conventions
- [ ] Command-Query Separation — query functions that mutate, or vice versa
- [ ] Code Reusability — shared helpers in private packages that should be exported (or vice versa)

**Architecture — Data & State**
- [ ] Parse, Don't Validate — `Validate(x)` returning bool/error instead of parsing into a stricter type
- [ ] Immutability — shared mutable structs passed by pointer where a copy would be safer
- [ ] Idempotency — retry-unsafe endpoints, missing request IDs on writes

**Reliability — Robustness & Safety**
- [ ] Fail-Fast — silent swallows, log-and-continue on critical errors
- [ ] Early-return scope — when an `if err != nil { return }` is added or moved earlier, verify that all previously-reachable logic (partial result submission, deferred flushes, metrics, cleanup) is still reachable on that error path; an early return silently skips everything below it
- [ ] Design by Contract — undocumented preconditions on exported APIs
- [ ] Postel's Law — strict where it should be liberal (or vice versa)
- [ ] Resilience — no retries / backoff / circuit breaker on critical external calls
- [ ] Least Privilege — over-broad credentials, default-allow patterns

**Reliability — Maintainability & Operations**
- [ ] Boy Scout Rule — obvious cleanups untouched (typos, dead code, tiny scattered files)
- [ ] Alphabetical Ordering — long enumerable lists in random order

**Reliability — Observability & Transparency**
- [ ] Observability — silent drops, no metrics for failure paths, package-level logger when ctx is available

**Documentation** (apply if any markdown/doc file or doc URL was detected)
- [ ] Problem First — does the doc lead with the problem, or with the solution / team intro?
- [ ] Proportional Design — does the doc's length match the implementation scope?
- [ ] DRY for Documentation — facts duplicated across pages instead of linked
- [ ] Split Long Files — markdown files with multiple H1s, table-of-contents, > 400 lines
- [ ] Words to Avoid — `align`, `leverage`, `resource` (when meaning people), `streamline`, `strategy`, `utilize`, marketing voice
- [ ] Sentence and Paragraph Length — sentences > 40 words, paragraphs > 8 lines
- [ ] References Resolve — every path, symbol, command, link and anchor that a document names exists (check with `ls`, `grep` or the linter, including targets outside the slice)
- [ ] Be Precise — vague nouns / verbs / timing ("things", "improve", "soon"), pronouns adrift from their antecedents

**Language-Specific** (apply for each detected language)
- [ ] Go — every file under `Languages/Go/` has been read and applied.
- [ ] Python — every file under `Languages/Python/` has been read and applied.
- [ ] TypeScript — every file under `Languages/TypeScript/` has been read and applied.
- [ ] Scala — every file under `Languages/Scala/` has been read and applied.
- [ ] HTML — every file under `Languages/HTML/` has been read and applied.
- [ ] CSS — every file under `Languages/CSS/` has been read and applied.

Before it returns, the subagent confirms that every manifest file is marked `read in full` in its `## Files` table. A file it cannot read in full is marked `not read` with the reason. Finding few violations is not a reason to stop reading (see *Coverage Guarantee*).

### Output Destination

Parse an `--output` flag from `$ARGUMENTS` before treating the remainder as the target. The flag is optional and accepts:

| Flag | Behavior |
|------|----------|
| *(none, default)* | Write the assembled report to `/tmp/clobs-review-<YYYYMMDD-HHMMSS>.md`. Print it as the chat reply, with the temp file path on the first line. |
| `--output gdoc` | Upload the report to a new Google Doc and print the doc URL as the chat reply. See *Gdoc procedure* below. |
| `--output <path>` | Write the report to `<path>` (create parent directories if missing; recommend `.md` extension). Print the path as the chat reply. Do not also print the report. |
| `--output stdout` | Only print the report as the chat reply. Skip the file write. |

`--output` and `--base` can be combined; `--output` is independent of the target form.

#### Gdoc procedure

`--output gdoc` follows a multi-pass procedure: create doc → transform markdown → insert → patch heading links → print URL. The full procedure, transformation rules, and heading-link pass are documented in [`reference/Gdoc Output.md`](reference/Gdoc%20Output.md). Load that file when handling a `--output gdoc` request.

### Output Format

See [`reference/Output Format.md`](reference/Output%20Format.md) — defines the Linter, Title, Findings, Details, Coverage, Files and Verification sections, Important Notes, and Priority Matrix in full. Load that file before writing any report.

### Reference Appendices

The subagent reads these on demand when its report needs to cite them, not on every invocation:

- [`reference/Anti Patterns.md`](<reference/Anti Patterns.md>) — God Class, Shotgun Surgery, Feature Envy, etc.
- [`reference/Diagnostics.md`](reference/Diagnostics.md) — symptom → likely principle / language file lookup tables.
- [`reference/Output Format.md`](reference/Output%20Format.md) — full report format spec (Linter, Findings, Details, Coverage, Files, Verification).
- [`reference/Principle Tensions.md`](<reference/Principle Tensions.md>) — DRY vs Coupling, KISS vs DRY, Fail-Fast vs Resilience.
- [`reference/References.md`](reference/References.md) — canonical books, articles, and Datadog internal sources.
- [`reference/When to Relax Rules.md`](<reference/When to Relax Rules.md>) — contexts where principles are deliberately relaxed (tests, scripts, glue code).

When a symptom doesn't match a checklist row, the subagent consults `reference/Diagnostics.md` — it indexes the rule files by symptom.

## Rule Set Reference

| Pillar | Path | When |
|---|---|---|
| Architecture | `.claude/skills/clobs-review/rules/Architecture/` | Always |
| Clean Code | `.claude/skills/clobs-review/rules/Clean Code/` | Always |
| Reliability | `.claude/skills/clobs-review/rules/Reliability/` | Always |
| Documentation | `.claude/skills/clobs-review/rules/Documentation/` | When any markdown / doc URL is in the slice |
| Languages/Go | `.claude/skills/clobs-review/rules/Languages/Go/` | When any `.go` / `go.mod` is in the slice |
| Languages/Python | `.claude/skills/clobs-review/rules/Languages/Python/` | When any `.py`, `pyproject.toml`, `requirements.txt`, `setup.py` is in the slice |
| Languages/TypeScript | `.claude/skills/clobs-review/rules/Languages/TypeScript/` | When any `.ts` / `.tsx` / `.mts` / `.cts` / `tsconfig.json` / `package.json` is in the slice |
| Languages/Scala | `.claude/skills/clobs-review/rules/Languages/Scala/` | When any `.scala` / `.sc` / `build.sbt` / `build.sc` is in the slice |
| Languages/HTML | `.claude/skills/clobs-review/rules/Languages/HTML/` | When any `.html` / `.htm` is in the slice |
| Languages/CSS | `.claude/skills/clobs-review/rules/Languages/CSS/` | When any `.css` / `.scss` / `.sass` / `.less` is in the slice |

## Linter Reference

See [`reference/Linter Reference.md`](reference/Linter%20Reference.md) — maps each language to its check, diff, apply, and install commands, including config-file requirements and non-macOS fallbacks.

## References

See [`reference/References.md`](reference/References.md) for canonical books, articles, online resources, and Datadog internal sources.
