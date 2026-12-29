# Maintainability and Operations

## Boy Scout Rule

> "Always leave the code better than you found it."
> — Robert C. Martin (Uncle Bob), *Clean Code*

### Core Concept

**With each commit, leave code slightly better than you found it.** Without active maintenance, technical debt accumulates. Continuous small improvements beat periodic "refactoring sprints."

### Why It Works

| Traditional Approach | Boy Scout Rule |
|---------------------|----------------|
| Accumulate debt, then "refactoring sprint" | Continuous small improvements |
| Cleanup disrupts feature delivery | Cleanup happens alongside features |
| Requires dedicated time allocation | Built into every commit |
| Big changes = big risk | Small changes = low risk |
| Code rot between sprints | Code improves continuously |

### What "Better" Looks Like

Small improvements that take seconds to minutes:

| Category | Examples |
|----------|----------|
| **Naming** | Rename `$a` to `$account`, `proc()` to `process_order()` |
| **Cleanup** | Remove unused imports, dead code, extra blank lines |
| **Deprecations** | Replace deprecated API calls with current alternatives |
| **Formatting** | Fix inconsistent indentation, add missing whitespace |
| **Duplication** | Extract repeated logic into a helper (if pattern is proven) |
| **Clarity** | Simplify a complex conditional into a named method |

### The Campground, Not the Forest

Clean the campground, not the entire forest. Scope cleanup to files you're already touching. Issues elsewhere? Create a ticket.

### Common Violations

**Code Smells Left Behind**:
- Ignoring deprecation warnings
- Leaving unused variables/imports
- Not fixing obvious naming issues
- Copying code instead of extracting

**Verbal Cues**:
- "I'll clean it up later" (you won't)
- "That's not my code"
- "It works, don't touch it"
- "We need a refactoring sprint"

### When NOT to Apply

- **Unfamiliar code**: Don't "improve" code you don't fully understand
- **No test coverage**: Risky refactors in untested code can introduce bugs
- **Time-critical fixes**: Production incidents need the fix, not cleanup
- **Shared/external code**: Extra care when changes affect other teams

### Summary

1. **Leave code better than you found it** — Every commit is an opportunity
2. **Small improvements compound** — Minutes daily beats weeks annually
3. **Clean the campground, not the forest** — Scope to files you're touching
4. **Don't ignore the mess** — "Not my code" is not an excuse
5. **Make cleanup socially expected** — It should be as unacceptable to leave mess as to litter

**References:**
- [Uncle Bob — The Boy Scout Rule](https://www.informit.com/articles/article.aspx?p=1235624&seqNum=6)
- *Clean Code* (Robert C. Martin, 2008)

## Alphabetical Ordering

> "Having the list be in lexicographical ordering makes diffs easier to read when reviewing."

### Core Concept

When the order of items in a list does not carry meaning, **sort alphabetically**. A reviewer should not have to scan the whole list to know what was added. Duplicates should pop out. AI-generated insertions should not be free to drop entries wherever they like.

This is the cheapest review-time improvement available. Most editors and linters can do it for you.

### Where it applies

| Construct | Why sort |
|-----------|----------|
| `const` / `enum` / `final` blocks | One canonical lookup; typos jump out |
| Import groups (after grouping by stdlib / third-party / local) | Tooling does it (`goimports`, `isort`, ESLint `sort-imports`) — accept the output |
| Configuration arrays (feature flags, scopes, allowlists) | Duplicates and near-duplicates become obvious |
| Metric / event / route registries | Lookup-by-eye works; merge conflicts shrink |
| Dependency lists in package manifests | Same |
| Independent `case` branches in a `switch` | When no branch depends on order |
| Struct / object field initializers when fields are independent | Free of arbitrary order |
| Test cases inside a table-driven test where order is irrelevant | Easier to add cases without diff churn |

### Where it does *not* apply

Some lists encode meaning in their order. **Don't sort these** even when they look enumerable:

- **Pipeline / workflow steps** — `["validate", "fetch", "transform", "publish"]`.
- **Precedence-sensitive rules** — auth middleware order, regex pattern fall-through.
- **External schema fields** — `proto` files, REST response shapes, serialized bytes layouts.
- **Sequence-flag tables** — `iota` Go enums where the numeric value is part of the API.
- **Performance-sorted cases** — `switch` arms ordered by hit frequency on purpose.
- **Visual / UI order** — menu items, dashboard widgets, anything a human reads in sequence.

When unsure, ask whether reordering changes behavior. If yes, leave it; if no, sort.

### Anti-Patterns

```python
# ❌ Arbitrary insertion order — duplicates hide
SUPPORTED_REGIONS = [
    "us-east-1",
    "eu-west-1",
    "us-west-2",
    "ap-southeast-1",
    "us-east-1",        # duplicate, invisible at a glance
    "eu-central-1",
]

# ✅ Sorted — duplicate jumps out
SUPPORTED_REGIONS = [
    "ap-southeast-1",
    "eu-central-1",
    "eu-west-1",
    "us-east-1",
    "us-east-1",        # duplicate is now visually adjacent
    "us-west-2",
]
```

### Make it mechanical

The principle only sticks if the tooling enforces it. Set up auto-sort where you can: `goimports`, `isort`, `ruff`, ESLint `sort-imports`, project Makefile targets.

### Summary

1. **Sort lists alphabetically** when order doesn't carry meaning.
2. **Duplicates become visible** — the highest-value side effect.
3. **AI insertions stop drifting** — they have one obvious place to go.
4. **Don't sort** pipelines, precedence rules, external schemas, sequence-flag enums.
5. **Automate it** — `goimports`, `isort`, ESLint plugins, project Makefile targets.
6. **Boy Scout it** — when editing a file with an unsorted enumerable, sort while you're there.

**References:**
- [goimports](https://pkg.go.dev/golang.org/x/tools/cmd/goimports)
- [isort](https://pycqa.github.io/isort/)
- [ESLint sort-imports](https://eslint.org/docs/latest/rules/sort-imports)
