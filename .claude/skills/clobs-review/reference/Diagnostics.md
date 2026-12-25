# Diagnostics

Lookup tables that map a symptom in the target to the rule file most likely to apply. Use these when triaging a violation — they're not the rules themselves, just a fast index.

## Quick Diagnostic Guide

| Symptom | Likely Principle | Quick Fix |
|---------|------------------|-----------|
| `a.b().c().d()` chains | Law of Demeter | Delegate to intermediate |
| Boolean parameters | Small Functions, KISS | Separate functions or config struct |
| Class doing many things | SOLID (SRP), Separation of Concerns | Split by responsibility |
| Comments explaining "what" | Self-Documenting Code | Rename to be obvious |
| Copy-pasted code (3+ times) | DRY | Extract shared function |
| Deep nesting (3+ levels) | Guard Clauses, Cognitive Load | Early returns |
| Enumerable list in arbitrary order | Alphabetical Ordering | Sort it; let tooling enforce |
| Function > 50 lines | Small Functions | Extract named helpers |
| Long parameter lists (5+) | Encapsulation | Parameter object |
| Magic numbers/strings | Self-Documenting Code | Named constants |
| Silent failures | Fail-Fast, Observability | Fail loudly, log |
| Speculative features | YAGNI | Delete until needed |
| Stale/wrong comments | Documentation Discipline | Delete or fix |
| Tests require complex setup | Dependency Injection | Inject dependencies |

## Documentation Diagnostics

| Symptom | Likely File |
|---------|-------------|
| 8-page design for a 2-day change (or one-line "design" for a quarter-long project) | `Documentation/Structure and Scope` — Proportional Design |
| `align`, `leverage`, `streamline`, `utilize`, marketing voice | `Documentation/Clarity and Concision` — Words to Avoid |
| Markdown file > 400 lines or with multiple H1s | `Documentation/Structure and Scope` — Split Long Files |
| Opens with "Our team is responsible for…" or definitions instead of the problem | `Documentation/Structure and Scope` — Problem First |
| Same setup steps copied into three READMEs | `Documentation/Structure and Scope` — DRY for Documentation |
| Sentences > 40 words, paragraphs > 8 lines | `Documentation/Clarity and Concision` — Sentence and Paragraph Length |
| `things`, `stuff`, `recently`, `several customers` without specifics | `Documentation/Clarity and Concision` — Be Precise |

## Language-Specific Diagnostics

| Language | Symptom | Likely File |
|----------|---------|-------------|
| Go | `append(s, x)` on a caller-supplied slice in batched code | `Go/Slices and Append Pitfalls` |
| Go | `fmt.Errorf("...: %v", err)` losing the chain | `Go/Error Handling` |
| Go | `log.Warnf("... %s ...", x)` / package-level logger when ctx present | `Go/Logging and Observability` |
| Go | `make([]T, n)` followed by `append` | `Go/Slices and Append Pitfalls` |
| Go | `mu.Lock()` without immediate `defer mu.Unlock()` | `Go/Concurrency` |
| Go | `panic` in library / handler code | `Go/Error Handling` |
| Go | Returning an interface from a constructor | `Go/Interfaces and APIs` |
| Go | Test without `t.Parallel()` or as `testify.Suite` | `Go/Testing` |
| Go | >3 params, especially same-typed booleans | `Go/Interfaces and APIs` |
| Python | `def f(items=[])` mutable default | `Python/Data Structures` |
| Python | `except:` or `except Exception:` swallowing all errors | `Python/Error Handling and Resources` |
| Python | `for i in range(len(xs))` / `if len(xs) > 0` | `Python/Pythonic Idioms` |
| Python | `List[int]` / `Optional[X]` on Python 3.10+ | `Python/Type Hints` |
| TypeScript | `: any` or `as any` outside narrow shims | `TypeScript/Type System Discipline` |
| TypeScript | `IUser` / `IRepository` interface naming | `TypeScript/Naming and Style` |
| TypeScript | `\|\|` used for defaults (loses `0`, `""`, `false`) | `TypeScript/Modern Syntax and Async` |
| TypeScript | Promise chain that could be `await` | `TypeScript/Modern Syntax and Async` |
