# Organization and Structure

## DRY: Don't Repeat Yourself

> "Every piece of knowledge must have a single, unambiguous, authoritative representation within a system."
> — Andy Hunt & Dave Thomas, *The Pragmatic Programmer*

### Core Concept

DRY is about **knowledge**, not code. Avoid duplication of *meaning*, not syntax.

**Two types:**
1. **Knowledge Duplication** — Same business rule in multiple places. **Always fix.**
2. **Incidental Duplication** — Code *looks* similar but represents *different* concepts. **Leave it.** Merging couples unrelated concerns.

### The Rule of Three

> **First time**: Write it. **Second time**: Note it. **Third time**: Abstract it.

Patience to find the *right* abstraction. Two occurrences can't distinguish true duplication from incidental similarity. Three reveal the pattern.

### The Wrong Abstraction

> "Duplication is far cheaper than the wrong abstraction."
> — Sandi Metz

**The sunk cost trap**: Developer A creates an abstraction. Developer B needs similar functionality but not quite—adds a parameter. Developer C adds another. Developer D adds conditionals. Eventually the abstraction becomes incomprehensible, but no one deletes it because of the investment already made.

**The fix**: When an abstraction accumulates conditionals or parameters to handle "just one more case," inline it back into all callers, delete the unnecessary parts, and start fresh. It's cheaper to re-extract than to maintain the wrong abstraction.

### Recognizing True vs. Incidental Duplication

| True Knowledge Duplication (FIX) | Incidental Similarity (LEAVE) |
|---------------------------------|------------------------------|
| Same business rule/concept | Different business concepts |
| Changes *must* affect all instances | Instances will evolve independently |
| 3+ occurrences confirm the pattern | 1-2 occurrences—pattern unclear |
| Abstraction simplifies | Abstraction requires conditionals |
| Single source of truth needed | Coupling would be harmful |

### Common Violations

**Obvious**: Copy-pasted functions, duplicated validation, repeated magic numbers

**Hidden**: Inconsistent business rules across apps, divergent type definitions, scattered config, parallel data structures (DB columns in SQL strings AND ORM models)

### Anti-Patterns

```python
# ❌ Over-DRY: Merged with conditionals
def get_user_by_something(identifier, by_type):
    if by_type == "id": ...
    elif by_type == "email": ...

# ✅ Separate functions with clear responsibilities
def get_user_by_id(user_id: int) -> User: ...
def get_user_by_email(email: str) -> User: ...
```

### DRY Beyond Code

- **Database**: Define constraints once in schema, not duplicated in app
- **API**: Generate OpenAPI from code (FastAPI/Pydantic), don't maintain separately
- **Config**: Centralize in one module, import everywhere
- **Docs**: Single source of truth, reference elsewhere

### Summary

1. **Knowledge duplication is always a code smell**—always fix it
2. **Incidental similarity is not duplication**—don't merge different concepts
3. **Rule of Three**: Patience to find the *right* abstraction, not permission to ignore duplication
4. **Wrong abstractions**: Delete and start over—they merged incidental similarity
5. **Beyond code**: Databases, APIs, config, documentation (see also: Single Source of Truth)

**References:**
- *The Pragmatic Programmer* (Hunt & Thomas, 1999)
- [The Wrong Abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction) — Sandi Metz

## Single Source of Truth

> "There should be one—and preferably only one—obvious way to store a piece of information."

### Core Concept

**Every piece of data has exactly one authoritative location.** All other references derive from that source. The problem: when data exists in multiple places, which is correct?

### SSoT vs. DRY

| Aspect | DRY | SSoT |
|--------|-----|------|
| **Focus** | Code and logic duplication | Data storage duplication |
| **Scope** | Within a codebase | Across systems and databases |
| **Violation** | Copy-pasted functions | Same field in multiple tables |
| **Fix** | Extract to shared function | Designate authoritative source |

### Common Violations

1. **Storing Foreign Keys in Multiple Databases**
2. **Duplicating User Data Across Services**
3. **Storing Derived Data Without Clear Ownership**

### When Duplication Is Acceptable

1. **Intentional Caching** with TTL
2. **Read Model Denormalization** (CQRS)
3. **Computed/Derived Values**
4. **Cross-Region Replication**

### Summary

1. **Every piece of data needs exactly one authoritative source**
2. **Other systems should reference, not duplicate** authoritative data
3. **Derived/computed values are acceptable** — they don't need synchronization
4. **Ask "which is correct?"** — if you can't answer immediately, fix the design

**References:**
- [Single Source of Truth — Wikipedia](https://en.wikipedia.org/wiki/Single_source_of_truth)
- *Domain-Driven Design* (Eric Evans, 2003) — Bounded Contexts

## Separation of Concerns

> "The separation of concerns, even if not perfectly possible, is yet the only available technique for effective ordering of one's thoughts."
> — Edsger W. Dijkstra

### Core Concept

**Decompose systems into distinct parts, each addressing one concern.** A "concern" = any aspect of functionality (business logic, persistence, UI, etc.).

**Measures:** High cohesion (related things together) · Low coupling (unrelated things independent)

### Types of Concerns

| Type | Examples |
|------|----------|
| **Functional** | Authentication, data processing, payment |
| **Non-functional** | Performance, security, scalability |
| **Cross-cutting** | Logging, error handling, caching |

### Common Violations

**Code Smells**: DB queries in UI handlers, business rules in CSS, validation scattered across layers, formatting in business classes.

**SoC-Specific Anti-Patterns:**

| Anti-Pattern | Description | Fix |
|--------------|-------------|-----|
| **Blob/God Object** | One class centralizes most functionality | Split into single-purpose classes |
| **Divergent Change** | One class changes for multiple reasons | Extract class per reason |
| **Shotgun Surgery** | One change modifies many places | Consolidate related logic |

### Anti-Patterns

```python
# ❌ Wrong - Mixed concerns: business logic + presentation + I/O
def process_order(order_id):
    order = db.query(f"SELECT * FROM orders WHERE id = {order_id}")
    if order.total > 100:
        order.discount = order.total * 0.1
    print(f"<div class='order'>Order #{order.id}: ${order.total}</div>")
    send_email(order.customer, "Your order is ready")

# ✅ Correct - Separated concerns
class OrderRepository:
    def get_by_id(self, order_id: int) -> Order:
        return self.db.query(Order).get(order_id)

class OrderService:
    def apply_discount(self, order: Order) -> Order:
        if order.total > 100:
            order.discount = order.total * 0.1
        return order

class OrderPresenter:
    def to_html(self, order: Order) -> str:
        return f"<div class='order'>Order #{order.id}: ${order.total}</div>"
```

### Summary

1. **One concern per component** — functions, classes, modules, layers
2. **High cohesion, low coupling** — related together, unrelated separate
3. **Natural boundaries** — separate where concerns genuinely differ
4. **Avoid over-separation** — don't fragment for its own sake

**References:**
- ["On the role of scientific thought"](https://www.cs.utexas.edu/users/EWD/transcriptions/EWD04xx/EWD447.html) — E. W. Dijkstra, 1974
- [Separation of Concerns — Wikipedia](https://en.wikipedia.org/wiki/Separation_of_concerns)

## Modularity

> "Every module is characterized by its knowledge of a design decision which it hides from all others."
> — David Parnas

### Core Concept

Modularity is **dividing software into independent components** where each module encapsulates a specific responsibility and hides implementation details behind a well-defined interface.

**The Parnas Principle**: Decompose systems by **design decisions likely to change**. Each module hides one decision.

**Two measures:**
1. **Cohesion** — How strongly elements within a module belong together (aim: high)
2. **Coupling** — How much modules depend on each other's internals (aim: low)

### Deep vs. Shallow Modules

| Type | Characteristics |
|------|-----------------|
| **Deep** | Simple interface, complex implementation |
| **Shallow** | Complex interface, little hidden |

**Aim for depth**: Hide significant complexity behind minimal APIs.

### Common Violations

**Code Smells**: God Class, Feature Envy, Shotgun Surgery, Utilities junk drawer

### Summary

1. **Hide design decisions** — Each module encapsulates one decision likely to change
2. **High cohesion** — Elements within a module belong together
3. **Low coupling** — Modules depend only on interfaces
4. **Deep over shallow** — Simple interface, complex implementation
5. **No God modules** — If it does "everything," it encapsulates nothing

**References:**
- *A Philosophy of Software Design* (John Ousterhout, 2018) — Deep Modules
- ["On the Criteria To Be Used in Decomposing Systems into Modules"](https://www.win.tue.nl/~wstomv/edu/2ip30/references/criteria_for_modularization.pdf) — David Parnas, 1972
