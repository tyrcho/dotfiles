# Structure and Scope

## Problem First

> "If we don't agree on the problem, we can't discuss solutions."

### Core Concept

A doc that opens with the solution forces the reader to reverse-engineer what's being solved. By the time they get to "why", they have nothing to attach it to. Lead with the problem; the solution lands on prepared ground.

For technical design specifically: validate the problem statement with reviewers **before** expanding the solution. A wrong problem statement makes every downstream choice irrelevant.

### The minimum opening of any doc

1. **Problem** — who is affected, how it hurts, measurable impact if possible.
2. **Context** — only what's needed to understand the problem (history, prior attempts, constraints).
3. **Proposed direction** — one paragraph, enough to anchor the discussion.

Then expand. Reviewers stuck on the problem statement won't read past it; if they're stuck, you've found that out cheaply.

### Anti-patterns

| Smell | Why it hurts |
|-------|--------------|
| Opening with "What is X?" definitions before establishing why X matters | Reader has no reason to care |
| Restating the team's responsibilities in paragraph 1 | Burns the lede; reader already knows |
| Listing solution components before saying what's broken | Reader can't evaluate fit |
| Buried problem statement (after 2+ headings) | Most readers won't reach it |
| "Background" section that's actually unrelated history | Wastes attention budget |

### Don't bury the lede

The most important point goes **first**. The reader has other things to do — don't make them earn the key takeaway.

```markdown
<!-- ❌ The "what we did" paragraph buries the announcement -->
# Q3 update — Cloud Observability

The Cloud Observability team is responsible for AWS, GCP and Azure
integrations. This quarter we worked on a number of initiatives across
the three clouds. We had several conversations with stakeholders and
prioritized work based on customer impact ...

(... 5 paragraphs later ...)

We are shipping AWS resource crawler v2 in October.

<!-- ✅ Lead with what changes the reader's view of the world -->
# Q3 update — Cloud Observability

**AWS resource crawler v2 ships in October.** It replaces the per-region
batch jobs with a streaming pipeline and reduces tail latency from 40m
to 4m. Details below.
```

### Detection in review

- Does paragraph 1 state the problem? If not, suggest moving it up.
- Can a reader skim only the first two paragraphs and know what changes? If not, the lede is buried.
- Are the first 200 words mostly about *who you are* or *what you do* rather than *what's broken*? Reorder.

### Summary

1. **Problem before solution** — anchor the reader before asking them to evaluate.
2. **Validate the problem statement** with reviewers before expanding the design.
3. **Lead with the change** — the one fact you want the reader to walk away with goes first.
4. **Keep "Background" tight** — only what's needed to understand the problem.

**References:**
- [Write just as much technical design as you need](https://datadoghq.atlassian.net/wiki/spaces/CLOBS/blog/2025/11/25/5724439175/Write+just+as+much+technical+design+as+you+need) — Michel Daviot, 2025
- [Write to be read](https://datadoghq.atlassian.net/wiki/spaces/ENG/blog/2025/07/24/5327784041/Write+to+be+read) — Alexis Lê-Quôc, 2025

## Proportional Design

> "The time spent writing and reviewing a design should be proportional to the time the implementation will take."

### Core Concept

A two-hour change does not need a 12-page RFC. A multi-quarter project needs more than a Slack message. The doc's size should match the implementation's scope. Anything past "what helps people decide" is waste.

### Rough sizing guide

| Implementation scope | Doc shape |
|---|---|
| **Trivial (hours)** | One- or two-sentence Slack DM or Jira comment: problem + proposal. |
| **Small (days)** | One paragraph to one page. Title, problem (1¶), proposed design (1¶), open questions (bullets), tradeoffs (bullets), links. |
| **Medium (weeks)** | Add TL;DR, table of contents, rollout plan. Expand on the recommended design and at least one alternative. |
| **Large (multi-quarter)** | Full RFC. Validate problem statement first; add background, appendices, detailed interface specs — but only if a reader needs them to implement or review. |

These are starting points, not templates to fill in. Drop sections you don't need; don't add sections to look complete.

### Stop when further detail stops changing decisions

The test for "is this doc long enough?": **is there a decision that I'm leaving open because I haven't written enough?** If yes, write more. If no, stop. Detail beyond what changes a decision is friction for reviewers.

### Anti-patterns

| Smell | Why it hurts |
|-------|--------------|
| 8-page RFC for a 2-day fix | Reviewer time exceeds implementation time |
| One-sentence "design" for a multi-quarter project | Hides risk; surprises stakeholders during build |
| Section labeled "Appendix" that's actually load-bearing | If reviewers need it, it's not an appendix |
| Long "considerations" sections with no decision | Reviewer can't tell what's being asked |
| "Future work" sections speculating about non-existent requirements | YAGNI applies to docs too |

### Detection in review

- Estimate the implementation scope from the doc. Does the doc's length fit the scope?
- For each section: would removing it leave a decision unanswered? If no, suggest cutting.
- Is there a clear ask (decision needed) at the top, or only at the end?

### Summary

1. **Match doc length to implementation length.** Small change → small doc.
2. **Stop when more text stops changing decisions.** Detail past that point is waste.
3. **Drop sections you don't need.** Templates are starting points, not checklists.
4. **Make the ask explicit early** — what decision do reviewers need to make?

**References:**
- [Write just as much technical design as you need](https://datadoghq.atlassian.net/wiki/spaces/CLOBS/blog/2025/11/25/5724439175/Write+just+as+much+technical+design+as+you+need) — Michel Daviot, 2025

## DRY for Documentation

> "Knowledge — same as code — should have a single source of truth."

### Core Concept

The DRY principle applies to docs as much as code: state each fact in **one** authoritative place, and link to it everywhere else. Duplicating a paragraph between three pages produces three versions that immediately start drifting.

Documentation duplication has the same failure mode as code duplication: when the underlying fact changes, only one of the copies gets updated. Readers land on the stale one.

### Common forms of doc duplication

| Pattern | Fix |
|---------|-----|
| Same setup steps copied into three READMEs | Extract to one canonical setup page; link from each |
| Architecture diagram redrawn slightly differently in three docs | One canonical diagram, embedded everywhere |
| Glossary terms re-defined in every doc | Single glossary, linked terms |
| API contract restated in service-A, service-B, and the README | Generate from code (OpenAPI) or maintain one canonical doc |
| Concept explained from scratch each time it's referenced | Link to the canonical explanation; assume the reader can click |
| TODOs / "future work" repeated across docs | Track in tickets, not in prose |

### When duplication is acceptable

- **TL;DR at the top of a long doc** — restating the key point isn't duplication, it's signposting.
- **Examples** — the same illustration appearing in two docs is fine; the underlying *fact* lives in one place.
- **Audience-shifted versions** — a marketing brief and a tech spec covering the same release legitimately differ in framing.

### Detection in review

- Two paragraphs in the diff that look almost the same — flag and ask whether one should link to the other.
- A diagram embedded in two docs — flag and suggest a single source.
- A definition appearing in both a glossary and inline in a doc — link to the glossary.
- A list of items maintained in two places (e.g. supported regions, supported metrics) — flag as a future drift source.

### Summary

1. **Each fact in one place** — link from everywhere else.
2. **Generate over duplicate** when the source of truth is code (OpenAPI, types, configs).
3. **TL;DRs are not duplication** — they're an explicit shortcut for the busy reader.
4. **Watch for parallel lists** that will drift the moment one is updated.

**References:**
- [DRY in code (sibling rule)](<../Architecture/Organization and Structure.md>)
- [Single Source of Truth (sibling rule)](<../Architecture/Organization and Structure.md>)

## Split Long Files

> "A long markdown file is a code smell — like a 500-line function."

### Core Concept

Markdown files past one or two screens become hard to navigate, hard to link into, and hard to review. The same logic that argues for small functions argues for small docs: a reader should be able to land on the page they need and not scroll for context.

### When to split

| Symptom | Suggested split |
|---------|-----------------|
| File > ~300 lines of prose | Probably covers more than one concern; split by concern |
| Multiple H1 headings | Each H1 is a separate doc — give it its own file |
| Table of contents needed to navigate | Replace with sibling files + an index |
| Sections that grow independently and are read independently | Different lifetimes → different files |
| The same person searches for two unrelated things in one file | Two readers, two docs |

### Anti-patterns

| Smell | Why it hurts |
|-------|--------------|
| One README.md covering setup, architecture, contributing, FAQ, troubleshooting, deprecation notes | Each reader scrolls past 80% of the content |
| 1000-line design doc with 30 sections | Reviewers comment on the first third; the rest never gets read |
| Single CONVENTIONS.md as a kitchen sink | Convention violations are not localized — reviewers can't tell what applied to their change |

### How to split

- **By concern, not by length.** Two short files about unrelated topics are better than one short file with both.
- **Use an index file.** A small `README.md` or `index.md` linking to the per-concern files keeps discovery easy.
- **Preserve incoming links.** Add the new path and consider stubbing the old location with a pointer.
- **Each file should pass the elevator test.** Open it cold: can you tell what it's about from the H1 and the first paragraph?

### When to keep things together

- **Truly short.** A 50-line README that covers one concern is fine.
- **Sequential narrative.** A tutorial that's read top-to-bottom belongs in one file.
- **Per-page Confluence equivalents.** If the consumption pattern in Confluence is one URL = one topic, follow that grain in the repo too.

### Detection in review

- A new file added at > 400 lines — flag and ask whether it should be two files from the start.
- A diff that grows an existing file past 600–800 lines — same.
- A "table of contents" at the top of a file — the file is probably too long.
- Several unrelated H2 sections under one H1 — each H2 is a candidate for its own file.

### Summary

1. **Split by concern**, not by length.
2. **One H1 per file.** Multiple H1s = multiple docs.
3. **Need a table of contents? Need separate files.**
4. **Preserve incoming links** when you split; leave a pointer at the old location.

**References:**
- [Small Functions (sibling rule)](<../Clean Code/Simplicity and Minimalism.md>) — same logic, applied to prose
- [Documentation Discipline (sibling rule)](<../Clean Code/Clarity and Readability.md>)
