# Changelog

## 2026-12-29

- `migration/Workspace Setup.md`: new step to install `rsync`, which the workspace image lacks and dd-source generators need

## 2026-12-22

- `rules/tools/Datadog Workspace.md`: new "Commits" rule. The workspace SessionStart hook still points to the `create-and-push-commit` skill, which Datadog removed from the `workspaces` plugin on 2026-11-18, so sessions reported commits as unsigned. Plain `git commit` is signed natively by the workspace git config and GitHub verifies it; the rule says to ignore the stale hook and add the `Environment: Datadog workspace` trailer

## 2026-12-21

- `rules/writing-style.md`: tidied after Igor's version. "General" is now one rule per bullet; the em-dash, "real/honest/genuine" and "delve" rules each appear once, in a new "Avoid AI writing tells" section (dropped "AI Markers to Avoid" from the word list); fixed typos ("formatting", "punctuation", "colons")

## 2026-12-17

- Added the `writing-review` skill: flags each sentence or bullet of an AI-written text that Michel would rewrite, with the reason and a rewrite. One check per theme Michel set on 2026-12-17 (reader and context, visible structure, evidence linked on the words, full sentences), plus backstory tails and the word rules. Examples come from Michel and from his hand edits in the notes vault and on PR 16598. `scripts/word_check.py` catches the word rules; `make test` checks it on the samples in `tests/`. `writing-style.md` states the four themes and asks agents to run the skill before publishing long texts; `Skill Routing.md` routes "review the writing" asks to it

## 2026-12-07

- Snowflake MCP now comes from the ADP-hosted server through wmux (`mcp.snowflake`), so nothing runs on the laptop. Dropped the old local server: the `snowflake` stdio entry in `.claude/mcp.json` and `migration/claude-mcp-servers.json`, and the unused `.config/mcp/snowflake-config.yaml`. `migration/Tools.md` gives the new setup steps

## 2026-12-03

- `rules/tools/Google Workspace MCP.md`: new "Concurrent edits" section. Pass a revision ID where the tool takes one (Slides `batch_update`); the Docs edit tools take none yet, so re-read right before each index-based edit; on a rejected edit, re-read, recompute indices, retry (from the agent friction report)
- `rules/process/git-workflows.md`: check you hold the latest version right before each change to any file likely to get concurrent edits (Drive files, Markdown notes while iterating with Michel)
- `rules/writing-style.md`: every count or metric links to the query that produced it (Datadog, JQL, SQL), and every fact to a source a human or an agent can verify independently (from the agent friction report)

## 2026-11-26

- `CLAUDE.md`: when a rule already allows an action, do it and say so instead of asking (from the 48 h agent friction report: 3 avoidable questions)
- `rules/tools/Datadog Workspace.md`: the `tyrcho/*` 403 comes from wmux rewriting the `tyrcho` entry of `~/.config/gh/hosts.yml` with a `ddtool-cli` app token at each auth refresh. Use `gh` for personal repos through a token from its own config folder `~/.config/gh-tyrcho`, and log in there, never into `~/.config/gh`
- `rules/tools/Datadog Workspace.md`: on the workspace, push `tyrcho/*` repos over SSH with the `github-tyrcho` host alias; on a 403, ask for `! gh auth login` in one line instead of trying workarounds
- Dropped Recoll everywhere: the `recollq` search rule in `rules/tools/dev-tools.md` (the Explore agent now covers documentation and architecture questions), plus the Mac setup: the `Recoll.app` PATH line in `.zshrc`, the cask and tap in `migration/Brewfile`, the tracked `.recoll/recoll.conf`, and the Recoll mentions in `migration/Laptop Setup.md`, `migration/Tools.md` and `.agents/USER.md`
- `README.md` at the repo root: what the repo holds and how the Mac and the workspace use it
- `rules/datadog/Repos and Vaults.md`: `~/dd/experimental` is a sparse checkout (`users/michel.daviot`, `teams/cloud-observability`), not a full one
- `CLAUDE.md`: every answer that reports work done links to its evidence (dashboard, doc, PR, commit, notebook, query)
- Review fixes on the new rules: `Repos and Vaults.md` keeps locations only and points to `git-workflows.md` for git, and names each project's publish target; `git-workflows.md` maps `ddoghq-sandbox/*` and `tyrcho/*` to accounts, drops the cutover-table pointer, and keeps work with an open PR on that PR; `Skill Routing.md` names the gworkspace-export skills, uses one command style, and drops the chonk-share row (now in Repos and Vaults)
- `migration/repos.tsv`: `architecture` and `devtools` now point at `ddoghq`, where they live now

## 2026-11-25

- Added `rules/datadog/Repos and Vaults.md` (where to write reports, drafts and findings: notes vault, `cloud-obs-wiki`, experimental; workspace checkouts; published go links) and `rules/tools/Skill Routing.md` (which clobs, work-analyzer and other skill fits each usual ask), wired into `CLAUDE.md`. Built from Michel's prompts in 95 workspace sessions
- `rules/process/git-workflows.md`: the notes vault also works on `main`; merge PRs with `gh pr merge --merge` only; re-read files Michel edits by hand (PR descriptions, dashboards, Google Docs, Obsidian vault notes) before changing them
- `rules/tools/Datadog Workspace.md`: Michel's standing go to push to `main` covers the repos that work on `main`
- `rules/datadog/team-context.md`: mega-repo cutovers are done (repos listed under `ddoghq/`); EMU account is in use
- `CLAUDE.md`: dropped the dangling "See auto memory files below" line

## 2026-11-24

- `rules/tools/Datadog Workspace.md`: how to share a workspace file with the laptop (`publish_page` to This Mac by default, Chonk, `dogpark serve`, `xdg-open` for URLs)

## 2026-11-16

- Removed 7 dead `com.michel.daviot.*` LaunchAgents: the August one-shot reminders (`resume-scheduled-tasks`, `reminder-work-analyzer-workflow`), the two whose scripts no longer exist (`claude-mem-health-check`, `session-resume-reminder`) and the three `.disabled` ones (`process-transcripts`, `weekly-report`, `weekly-report-retry`). Only the two work-analyzer plists remain, as a laptop fallback; they are not loaded by default since those routines now run on the Dogpark workspace

## 2026-11-13

- Added `rules/tools/Datadog Workspace.md` (workspace-only: `gh` token from ddtool, Chonk host, single-file bundles on Node 22, ask before pushing to `main`) and `rules/datadog/DORA Metrics.md` (DORA team handles and pitfalls for Cloud Observability), wired into `CLAUDE.md`. `rules/tools/mcp-integrations.md`: decode Confluence short links offline
- Added `.agents/scripts/install-agent-links.sh`: symlinks `CLAUDE.md`, `rules/`, `skills/`, `agents/` and `commands/` into `~/.claude`, `.agents/skills` into `~/.agents/skills` and `CLAUDE.md` as `~/.codex/AGENTS.md`; on macOS only also `settings.json`, `statusline.sh` and `hooks/`. Idempotent, backs up anything it replaces to `<target>.bak.<timestamp>`, `--dry-run` to preview. Setup steps for a Linux workspace in `migration/Workspace Setup.md`
- Added `rules/tools/Jira API Token.md` (where the Jira / Confluence token comes from on the Mac and on a workspace), wired into `CLAUDE.md`
- `settings.json`: hook commands use `$HOME` instead of `/Users/michel.daviot`
- Split `settings.json` into `.claude/settings/shared.json`, `mac.json` (iTerm2 `cc-status` and `it2` hooks, status line, plugins and marketplaces, auto mode, `EDITOR`) and `linux.json`. `install-agent-links.sh` now generates `~/.claude/settings.json` with `.agents/scripts/merge-settings.jq` (Mac: shared + mac; Linux: workspace file + shared + linux, lists joined without duplicates) and links `hooks/` on Linux too. `settings.json`, `settings.local.json` and `plugins/*.json` are no longer tracked
- `settings`: removed the `md-link-check.sh` and `herdr-agent-state.sh` hooks (scripts were never committed)
- `CLAUDE.md`: removed imports of rule files that were never committed (Obsidian Vault Git Races, Open Markdown in Obsidian, Markdown Link Verification, Observer Memory, Confluence Writing, Jira Writing, direct-reports) and the `graphify` / `search-context` skill pointers (skills not installed)
- `rules/process/git-workflows.md`: added the `ddoghq-sandbox/experimental` push-to-main exception (was a Mac-only memory)
- `mcp.json`: `meetings-frontmatter` points at the notes vault (`${HOME}/dd/michel-daviot-notes/notes`) and runs `frontmatter-mcp` from the `PATH`
- `.codex/config.toml`: dropped the per-machine `[projects.*]` trust entries
- `SIGNET-ARCHITECTURE.md`, `web-search` skill: no hardcoded Mac paths

## 2026-11-12

- Added `~/.local/bin/load-creds.sh` and the `creds` alias: sourcing it exports `JIRA_API_TOKEN` and `GITLAB_TOKEN` from 1Password on demand (not at shell startup), so agents started afterwards get them with no delay

## 2026-11-09

- Laptop migration: dotfiles now also track shell/tool config (`.tmux.conf`, `.vimrc`, zed, cmux, herdr, gh, topgrade, recoll), Claude `agents/`, `commands/`, `mcp.json`, plugin lists and all `com.michel.daviot.*` LaunchAgents. Added `~/migration/` with `Laptop Setup.md`, `Brewfile`, `repos.tsv`, VS Code extensions, iTerm2/AltTab prefs and the user MCP servers extracted from `~/.claude.json`

## 2026-10-09

- Removed the PreToolUse Bash hook `hooks/common-mistakes.py` (it blocked bare `cd`) from `settings.json` and deleted the script. `.zshrc` now skips the zoxide `cd` override when `$CLAUDECODE` is set (`[[ -z $CLAUDECODE ]]`)

## 2026-08-03

- Updated `rules/process/git-workflows.md`: replaced the `gh stack` extension recommendation with `git rebase --update-refs` workflows for stacked PRs (sync after feedback, catch up with base, interactive reorder), plus the one-time `rebase.updateRefs` config and worktree caveat. Also added a "Replying to PR/Issue Comments" rule requiring draft-and-approve before posting

## 2026-07-30

- Added `rules/process/Proactive Improvement Suggestions.md`: flag durable, fixable gaps noticed in passing (missing linters/hooks, upstream library/plugin bugs, repeated manual steps, stale docs, missing guardrails) at the end of a response instead of staying silent, without proactively auditing unrelated code. Wired into `CLAUDE.md` under "Development Process"

## 2026-07-25

- Added `rules/tools/Worktree Isolation.md`: guidance for passing `isolation: "worktree"` to Agent/Workflow calls for concurrent agent writes, plus `symlinkDirectories`/`sparsePaths` tips to keep worktree setup cheap. Wired into `CLAUDE.md` under "Tool Guidelines"

## 2026-06-25

- Updated `rules/process/git-workflows.md`: added "Before every commit" rule requiring CHANGELOG, TODO, README, docs/, and Makefile to be checked and updated before committing; strengthened "Pushing to an existing PR branch" to rewrite the full PR description from scratch on every push, treating the branch as one coherent changeset without surfacing commit history

## 2026-06-22

- Updated `.claude/hooks/readme-check.sh`: extended the PostToolUse readme-check hook to also remind about CHANGELOG, TODO, and `doc/` directory updates after file edits (previously only checked for README.md)

## 2026-05-23

- Added `rules/process/Approval Tests.md`: default to approval (a.k.a. snapshot / golden-file) tests whenever a test verifies multi-line structured text — JSON, Markdown, HTML, source code, ADF, YAML, CLI output. Approval files must keep the real content extension (`.json`, `.md`, `.html`, source-language ext) rather than tool-default opaque blobs (`.snap`, `.ambr`, `.golden`) so reviewers get syntax highlighting in editors and diff viewers. Tool-specific guidance: syrupy `SingleFileSnapshotExtension`, vitest `toMatchFileSnapshot`, goldie `WithNameSuffix`. Wired into `CLAUDE.md` under "Approval / Snapshot Tests"

## 2026-05-22

- Updated `skills/find-session/scripts/find_session.py` and `skills/find-session/SKILL.md`: flipped the active-session filter so past sessions now include the running session by default; opt-out via `--exclude-active` (the skill itself always passes the flag, since you almost never want the running session back). Default `--limit` lowered from 10 → 3. Match snippet preserves newlines and shows up to 3 lines with aligned continuation (was a single `re.sub`-collapsed line; pad widened from 25 to 80 chars). `--project` accepts paths: a needle containing `/` is normalised (lowercased, `/` and `.` → `-`, trailing `-` stripped) and anchored to exact `cwd` equality, so `--project ~/` (= `/Users/michel.daviot/`) matches only the home folder, not its subfolders; bare names without `/` still substring-match the folder name and its decoded form

## 2026-05-18

- Updated `commands/code-review.md`: replaced the vague "reread relevant principles" step with an explicit **Principle Coverage Checklist** that walks every general principle by category (Clean Code, Architecture, Reliability, language-specific). Reworded step 1 to make clear that all general principles are already loaded via `@`-directives and the `code-review:...` Skill entries are progressive disclosure (selective loading was the failure mode that caused entire categories — SOLID, Parse-Don't-Validate, Separation of Concerns, Idempotency, Resilience, Observability — to be skipped). Require every finding to carry a `[GEN]` / `[<LANG>]` tag
- Added tracked `.finicky.js` (force-added past the home-repo `*` gitignore): routes `docs.google.com`, `drive.google.com`, `sheets.google.com`, `slides.google.com`, `mail.google.com`, `gmail.com`, `*.new`, `login.microsoftonline.com`, and `portal.azure.com` to the Datadog Chrome profile. These hostnames were previously declared but never referenced, so Google Docs links fell through to `defaultBrowser` with no profile and opened in whichever Chrome instance was focused — including test-automation profiles. Dropped unused govcloud + ninja config (`ChromeProfiles.DatadogGov`/`DatadogNinja`, `GoogleIdp.DdGov`/`DdGovVault`/`DdNinja`, `AWSFedDirectoryId`, gov-routing handlers) and salesforce config. Switched to ESM `export default` per Finicky's v4 deprecation warning, used profile names (`Datadog`, `Michel`) instead of paths (`Default`, `Profile 1`), converted top-level identifiers to `const`

## 2026-05-11

- Reorganised `rules/` into topic subfolders: `code/` (coding-style, Software Architecture, Claude Plugins), `tools/` (mcp-integrations, Google Workspace MCP, Jira Writing, dev-tools, user-lookup, visualization), `process/` (git-workflows, dev-process, Confluence Writing), `datadog/` (datadog-patterns, team-context, direct-reports); `writing-style.md` stays at root. Updated all `@~/.claude/rules/...` references in `CLAUDE.md` and feature agents
- Added language-specific code-review principles under `commands/code-review/Languages/`: 5 files each for Python (Pythonic Idioms, Style and Naming, Type Hints, Error Handling and Resources, Data Structures), TypeScript (Strict Mode and Compiler Flags, Type System Discipline, Modern Syntax and Async, Type Definitions, Naming and Style), and Go (Code Style and Formatting, Error Handling, Interfaces and APIs, Concurrency, Testing). Sources: PEP 8/20/484, TypeScript Handbook, Effective Go, Go Code Review Comments, Datadog Cloud Platform Golang wiki, internal PR-review patterns
- Updated `commands/code-review.md`: added language-detection step (file extensions + config files), on-demand `Read` of the matching `Languages/<lang>/` folder, new "Part IV: Language-Specific Practices" section, and a Language-Specific Diagnostics table
- Added `commands/code-review/Reliability/Maintainability and Operations/Alphabetical Ordering.md`: general (language-agnostic) principle covering const blocks, registries, switch cases, dependency lists; where it does NOT apply (pipelines, precedence, external schemas); how to mechanize with `goimports`/`isort`/ESLint
- Added `commands/code-review/Languages/Go/Logging and Observability.md`: structured logging rules — static message + variable data in fields (never `Warnf`-style interpolation), context-attached logger so request-scoped fields propagate, typed field values, error helpers, wrap-and-return over log-and-return, levels, no-secrets rule
- Activated `compile-check.sh` in PostToolUse hooks (`settings.json`) so Python and TypeScript files are syntax/compile-checked after every Edit/Write. Removed the now-redundant "Python Projects - Hooks" section from `coding-style.md`
- Updated `rules/process/git-workflows.md`: added README structure convention — only `## Usage` and `## Implementation details / Architecture` top-level sections for code-project READMEs

## 2026-04-28

- Updated `rules/Software Architecture.md`: replaced generic hexagonal `core/adapters` folder structure with a concrete three-folder layout — `domains/` (pure logic + interfaces), `repositories/` (DB/service implementations), `main/` (entrypoints such as API, CLI, GSheet functions)
- Created `rules/Claude Plugins.md`: extracted Claude plugins folder organization from `Software Architecture.md` into its own rule; added reference in `CLAUDE.md`
- Updated `rules/Software Architecture.md`: removed "Bad" folder structure columns, keeping only the "Good" examples
- Updated `rules/Software Architecture.md`: resolved two contradictions — folder structure now shows domain-first hexagonal layout; port naming aligned between key rules and code examples
- Created `rules/Software Architecture.md`: consolidated "Folder Organization - Domain Over Layer" and "Hexagonal Architecture (Ports & Adapters)" sections moved from `coding-style.md`
- Updated `rules/coding-style.md`: removed "Folder Organization" and "Hexagonal Architecture" sections (moved to `Software Architecture.md`)
- Updated `CLAUDE.md`: added `Software Architecture` reference under Code Quality section
- Updated `rules/coding-style.md`: added "Hexagonal Architecture (Ports & Adapters)" section covering ports/adapters pattern, folder structure, TypeScript example, and testing with in-memory fakes
- Updated `rules/git-workflows.md`: added `--draft` flag to all `gh pr create` commands so PRs are always opened as drafts
- Added `rules/Google Workspace MCP.md`: actionable rule for Docs MCP covering tool selection, known gaps (nested lists, tables, HRs), index stability, and Docs vs. Slides disambiguation
- Updated `CLAUDE.md`: added references to Google Workspace MCP, Confluence Writing, and Jira Writing rules under MCP & Integrations / Writing sections
- Updated `rules/writing-style.md`: added Slack links and Datadog incident reference sections
- Updated `commands/code-review.md`: fixed formatting of per-violation template blocks
- Updated `settings.json`: added `faq@cloud-observability` plugin, fixed marketplace path for `cloud-observability` to use absolute path, reordered plugin entries
- Deleted `scripts/common-mistakes.py` (already moved to `hooks/` in a prior commit; removed stale copy)

## 2026-04-14

- Added `post-push-check.sh` hook to verify TODO/CHANGELOG files stay synchronized with code changes after each push
- Updated `git-workflows.md`: added PR body template (Goals / Implementation / Next steps) and rule to never add `Co-Authored-By` trailers to commits
- Added `.claude/hooks/readme-check.sh` PostToolUse hook that reminds Claude to update existing README sections after file edits
- Moved `common-mistakes.py` from `.claude/scripts/` to `.claude/hooks/` and updated the reference in `settings.json`
