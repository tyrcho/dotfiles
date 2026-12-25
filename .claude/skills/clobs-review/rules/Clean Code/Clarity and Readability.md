# Clarity and Readability

## Cognitive Load

> "Cognitive load is how much a developer needs to think in order to complete a task."
> — Artem Zakirullin

### Core Concept

Mental effort to understand code. Working memory holds ~**4 chunks**; exceed this and comprehension fails. **We read code 10x more than we write it**—every clever trick forces readers to hold more in their head.

### Three Types of Load

| Type | Description | Reducible? |
|------|-------------|------------|
| **Intrinsic** | Inherent task difficulty | No |
| **Extraneous** | How info is presented | **Yes—focus here** |
| **Germane** | Builds understanding | Desirable |

### Common Violations

```python
# ❌ Wrong - Each condition fills working memory
if val > THRESHOLD and (cond_a or cond_b) and (cond_c and not cond_d):
    process(val)  # 🤯 Reader is lost

# ✅ Correct - Named intermediates free working memory
is_above_threshold = val > THRESHOLD
is_allowed = cond_a or cond_b
is_secure = cond_c and not cond_d

if is_above_threshold and is_allowed and is_secure:
    process(val)
```

```python
# ❌ Wrong - Deep nesting accumulates load
if is_valid:           # 🧠+
    if is_authorized:  # 🧠++
        if has_quota:  # 🧠+++
            process()  # 🤯

# ✅ Correct - Early returns keep memory clear
if not is_valid:
    return
if not is_authorized:
    return
if not has_quota:
    return
process()
```

### The Familiarity Trap

**Familiarity ≠ simplicity.** Code in long-term memory feels easy; newcomers face full burden.

| Symptom | Reality |
|---------|---------|
| "It makes sense once you understand our patterns" | High learning curve = high load |
| "It's not that complicated" | Your long-term memory is doing the lifting |

### Deep vs. Shallow Modules

| Type | Interface | Implementation | Cognitive Load |
|------|-----------|----------------|----------------|
| **Deep** | Simple | Complex | Low—complexity hidden |
| **Shallow** | Complex | Simple | High—overhead exceeds value |

Unix I/O: five functions (`open`, `read`, `write`, `lseek`, `close`) hiding hundreds of thousands of lines. Contrast with `MetricsProviderFactoryFactory`—the name alone is more taxing than the implementation.

### Anti-Patterns

| Anti-Pattern | Problem |
|--------------|---------|
| **Too many tiny files** | Must hold all 80 class interactions in mind |
| **Layered architecture for its own sake** | Each indirection layer adds overhead |
| **Clever one-liners** | Reader must recreate author's thought process |
| **Premature microservices** | Distributed debugging is exponentially harder |

### Summary

1. **Working memory holds ~4 chunks** — Exceed this and comprehension fails
2. **Reduce extraneous load** — Focus on how code is presented
3. **Familiarity ≠ simplicity** — Code you know feels easy; newcomers feel the burden
4. **Prefer deep modules** — Simple interfaces hiding complex implementations
5. **Write boring code** — The best code requires no mental effort to parse

**References:**
- [Cognitive Load is what matters](https://github.com/zakirullin/cognitive-load) — Artem Zakirullin, 2023
- *A Philosophy of Software Design* (John Ousterhout, 2018) — Deep Modules

## Single Level of Abstraction (SLAP)

> "The code within a function should operate at a single level of abstraction."
> — Robert C. Martin, *Clean Code*

### Core Concept

Single Level of Abstraction Principle (SLAP) states that **every statement within a function should operate at the same level of abstraction**. When you mix high-level operations (like "process order") with low-level details (like "parse JSON field"), the code becomes harder to read because readers must mentally switch between abstraction levels.

### Abstraction Levels

| Level | Examples |
|-------|----------|
| **High** | `process_order()`, `authenticate_user()`, `generate_report()` |
| **Medium** | `validate_email()`, `calculate_tax()`, `format_response()` |
| **Low** | `strip().upper()`, `int(value)`, `encode('utf-8')` |

### Common Violations

```python
# ❌ Wrong - Mixed abstraction levels
def process_order(order_data: dict) -> None:
    user = get_user(order_data["user_id"])  # High-level

    # Low-level detail mixed in
    items = []
    for item in order_data.get("items", []):
        items.append({
            "sku": item["sku"].strip().upper(),
            "qty": int(item.get("quantity", 1))
        })

    validate_inventory(items)
    charge_payment(user, calculate_total(items))

# ✅ Correct - Single level of abstraction
def process_order(order_data: dict) -> None:
    user = get_user(order_data["user_id"])
    items = parse_order_items(order_data)
    validate_inventory(items)
    charge_payment(user, calculate_total(items))
    send_confirmation(user)
```

### The Stepdown Rule

Robert Martin's Stepdown Rule: code should read like a top-down narrative. Each function leads to the next level of abstraction, like a newspaper article—headline first, then summary, then details.

### Detecting Violations

**Smell #1: Loops with inline logic** — extract the loop body.
**Smell #2: Comment + code block** — comment indicates missing abstraction.

### Caveats

- **Over-extraction**: Forces readers to jump between many tiny functions
- **Simple code doesn't need extraction**: A 3-line function is already at one level
- **Guard clauses are OK**: An initial `if param is None: raise` at a higher-level function is acceptable

### Summary

1. **Every statement at the same abstraction level** — Don't mix orchestration with implementation
2. **Extract when you see mixing** — Loops with logic, comments + code blocks
3. **Use the stepdown rule** — High-level functions call medium-level, which call low-level
4. **Avoid over-extraction** — Balance SLAP against readability (see also: Small Functions, Cognitive Load)

**References:**
- *Clean Code* (Robert C. Martin, 2008)
- [Step-Down Rule (c2)](https://wiki.c2.com/?StepDownRule)

## Self-Documenting Code

> "Any fool can write code that a computer can understand. Good programmers write code that humans can understand."
> — Martin Fowler

### Core Concept

Code that **conveys purpose** through names, structure, and organization—without relying on comments. Comments explain *why*, code shows *what*.

**Reveals:** What/how (through naming and structure) · **Cannot reveal:** Why/context (requires comments/docs)

### The Three Pillars

**1. Intention-Revealing Names** — Names express purpose, not implementation. Spell words out completely; abbreviations force mental translation.

```python
# ❌ Wrong
def proc(d, w):
    return d * w * 8

# ✅ Correct
def calculate_billable_hours(days_worked: int, weeks: int) -> int:
    hours_per_day = 8
    return days_worked * weeks * hours_per_day
```

**2. Eliminate Magic Values** — Replace hardcoded numbers with named constants.

**3. Structured Organization** — Each function has one clear purpose. Structure tells the story.

### Naming Conventions

| Element | Convention | Examples |
|---------|------------|----------|
| **Variables** | Nouns, fully spelled out | `user_count`, `retry_delay_seconds` |
| **Functions** | Verbs/verb phrases | `calculate_total()`, `validate_input()` |
| **Predicates** | `is_`, `has_`, `can_` prefix | `is_active`, `has_permission` |
| **Classes** | Nouns, PascalCase | `UserAccount`, `OrderProcessor` |
| **Constants** | UPPER_SNAKE_CASE | `MAX_RETRIES`, `DEFAULT_TIMEOUT` |

### Common Violations

Abbreviations (`usr`, `cnt`), single-letter variables outside tiny scopes, boolean parameters without names, vague function names (`process`, `handle`, `do`).

### The Comment Balance

Self-documenting handles **what/how**. Comments handle **why/why not**.

### Summary

1. **Spell out names completely** — `user_count` not `usr_cnt` (reduces Cognitive Load)
2. **Eliminate magic values** — named constants explain meaning
3. **Structure tells story** — one function, one purpose
4. **Code shows what/how** — comments explain why/why not (see also: Documentation Discipline)

**References:**
- *Clean Code* (Robert C. Martin, 2008)
- [Refactoring Guru — Magic Number](https://refactoring.guru/smells/magic-number)

## Documentation Discipline

> "Code tells you how, comments tell you why."
> — Jeff Atwood

### Core Concept

**Right documentation at the right level.** Comments don't compile, can't be tested, and rot—yet sometimes they're essential for explaining "why." The discipline: knowing the difference.

### The Documentation Pyramid

| Layer | Audience | Purpose |
|-------|----------|---------|
| **README** | New users/devs | First contact, setup, overview |
| **API Docs** | Consumers | Contract, usage, edge cases |
| **Docstrings** | Callers | What it does, params, returns |
| **Inline Comments** | Maintainers | Why this specific implementation |

Move documentation to the highest appropriate level.

### When Comments Add Value

```python
# ✅ Why - Business logic rationale
# Orders over $1000 require manager approval per SOX compliance (POLICY-2019-04)
if order.total > MANAGER_APPROVAL_THRESHOLD:
    require_approval(order)

# ✅ Workarounds - External constraints
# Firefox doesn't fire mouse events when dragging outside the window.
# Workaround: capture position on mouseLeave and extrapolate.

# ✅ Warnings - Prevent future mistakes
# Don't use global isFinite()—it returns true for null values
Number.isFinite(value)
```

### Comment Anti-Patterns

| Anti-Pattern | Problem | Fix |
|--------------|---------|-----|
| **Parrot comments** | `i += 1  # increment i` | Delete—code already says this |
| **Rotting comments** | Comment describes deleted code | Delete or update |
| **Journal comments** | `// Fixed by John, 3/15` | Use git blame instead |
| **Commented-out code** | Dead code polluting the file | Delete—git has history |
| **Closing brace comments** | `} // end if` | Extract to smaller functions |
| **Mandated comments** | Boilerplate on every method | Comment only when valuable |
| **TODO graveyards** | `// TODO: fix this (2019)` | Create tickets or delete |
| **Inaccurate comments** | Names wrong system or describes incorrect causation | Fix or delete |

### Docstrings Done Right

```python
# ❌ Wrong - Restates the obvious
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b

# ✅ Correct - Documents non-obvious behavior
def calculate_shipping(order: Order) -> Decimal:
    """
    Calculate shipping cost with business rules.

    - Free shipping for orders over $100
    - Hawaii/Alaska adds flat $15 (no free shipping)

    Raises:
        InvalidAddressError: If shipping address is incomplete
    """
```

### Comment accuracy

A comment that names the wrong system, describes incorrect causation, or is no longer true after a refactor is actively harmful — it is worse than no comment because it actively misleads the next reader.

When reviewing a comment, verify:
1. Any system or caller named in the comment actually exists and plays the described role.
2. The described causal chain matches the code (e.g., "X controls Y" should be true).
3. The comment still applies after any refactor on this diff (rotting comment).

```go
// ❌ Inaccurate: names the wrong actor — the task scheduler controls retries, not the reporter.
// Offer the error to the issue reporter; it handles filtering to customer-actionable issues.
// This matches the pattern used by other crawlers.
issueReporter.AddProjectScopedError(ctx, err, ...)

// ✅ Accurate: describes what the code actually does and why
// AddProjectScopedError is a no-op for nil errors; call unconditionally so
// the reporter can classify any known error before we decide whether to return early.
issueReporter.AddProjectScopedError(ctx, err, ...)
```

Flag inaccurate comments at P2 when they name a wrong system or describe incorrect causation that could mislead a future debugger.

### Summary

1. **Code tells how, comments tell why** — Never explain what code does; explain why it does it
2. **Documentation has layers** — README → API docs → docstrings → inline comments
3. **Comments rot** — Review them during code review; delete rather than let them lie
4. **Anti-patterns abound** — Parrot, journal, TODO graveyard, and inaccurate comments add noise
5. **Verify comment accuracy** — Named systems, causal claims, and post-refactor relevance
6. **When in doubt, refactor** — If you need a comment to explain what, the code is unclear

**References:**
- [Google Engineering Practices — Code Review](https://google.github.io/eng-practices/review/)
- [Coding Horror — Code Tells How, Comments Tell Why](https://blog.codinghorror.com/code-tells-you-how-comments-tell-you-why/)

## Elegance

> "Perfection is achieved, not when there is nothing more to add, but when there is nothing left to take away."
> — Antoine de Saint-Exupéry

### Core Concept

**Beauty through insight.** Solves the problem with minimum complexity while revealing something fundamental about the domain.

### Four Criteria

| Criterion | Description |
|-----------|-------------|
| **Minimality** | Shortness and simplicity; no superfluous parts |
| **Accomplishment** | Does exactly what it should (non-negotiable) |
| **Modesty** | Restraint; avoids cleverness and showing off |
| **Revelation** | Shows something new about the problem domain |

### Elegance vs. Cleverness

| Elegant Code | Clever Code |
|--------------|-------------|
| Reveals domain insight | Exploits language tricks |
| Reader says "of course!" | Reader says "how does this work?" |
| Survives language changes | Implementation-dependent, fragile |
| Stands alone | Needs explanatory comments |

### Summary

1. **Minimality** — remove everything superfluous
2. **Accomplishment** — it must work correctly
3. **Modesty** — avoid cleverness and showing off
4. **Revelation** — show insight about the domain
5. **Domain symmetry** — understanding the problem suffices to understand the code

**References:**
- *A Philosophy of Software Design* (John Ousterhout, 2018)

## Principle of Least Surprise

> "In interface design, always do the least surprising thing."
> — Eric S. Raymond

### Core Concept

Components behave as users expect. Never surprise the user.

### Strategies

1. **Command-Query Separation**: Separate state-changing methods from queries
2. **Names match behavior**: Naming conventions communicate intent
3. **Consistent return types**: Similar methods return similar types
4. **Sensible defaults**: Most common, safest choice
5. **No hidden side effects**: Methods do only what signatures imply

### Common Anti-Patterns

- **Inconsistent Error Handling**: Different methods handle errors differently
- **Misleading Method Names**: Name implies query, actually mutates
- **Surprising Parameter Order**: Non-standard parameter order
- **Spooky Action at a Distance**: Unexpected effects on unrelated parts

### Summary

1. **Think like your user**: Design based on what users expect
2. **Separate commands from queries**: Methods that return values shouldn't change state
3. **Names must match behavior**: If you can't name it accurately, the design may be wrong
4. **Consistency over cleverness**: Use established patterns
5. **No hidden side effects**: Every behavior explicit in the signature and name

**References:**
- [Principle of Least Astonishment — c2 wiki](http://wiki.c2.com/?PrincipleOfLeastAstonishment)
- [The Art of Unix Programming — Eric S. Raymond, 2003](http://www.catb.org/esr/writings/taoup/html/ch11s01.html)
