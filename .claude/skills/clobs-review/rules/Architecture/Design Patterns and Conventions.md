# Design Patterns and Conventions

## SOLID Principles

> "SOLID principles are the foundation of good software design—they make code more maintainable, flexible, and testable."
> — Robert C. Martin (Uncle Bob)

### Overview

| Letter | Principle | Core Idea |
|--------|-----------|-----------|
| **S** | Single Responsibility | One reason to change |
| **O** | Open/Closed | Open for extension, closed for modification |
| **L** | Liskov Substitution | Subtypes must be substitutable for base types |
| **I** | Interface Segregation | Many specific interfaces over one general |
| **D** | Dependency Inversion | Depend on abstractions, not concretions |

### S — Single Responsibility Principle

> "A class should have one, and only one, reason to change."

**Violations**: Mixed I/O and logic, persistence in domain objects, god classes, class names with "And" or "Manager"

### O — Open/Closed Principle

> "Software entities should be open for extension but closed for modification."

**Violations**: `if/elif` chains checking types, `isinstance()` checks, modifying existing code for new variants

### L — Liskov Substitution Principle

> "Subtypes must be substitutable for their base types."

**Violations**: Subclass raises `NotImplementedError`, empty `pass` overrides, type checks before method calls

### I — Interface Segregation Principle

> "Clients should not be forced to depend on interfaces they do not use."

**Violations**: Fat interfaces (20+ methods), `raise NotImplementedError` in implementations

### D — Dependency Inversion Principle

> "High-level modules should not depend on low-level modules. Both should depend on abstractions."

**Violations**: Direct instantiation in constructors, concrete imports in business logic, can't mock for testing

### When NOT to Apply SOLID

1. **Simple scripts**: Overhead outweighs benefits
2. **Prototyping**: Flexibility over structure
3. **Performance-critical paths**: Abstractions add indirection
4. **Single implementations**: Don't create interfaces for classes that won't have alternatives
5. **Early development**: Wait for patterns to emerge (Rule of Three)

### Detection Checklist

| Principle | Code Smells |
|-----------|-------------|
| **SRP** | Class name has "And"/"Manager", methods don't use most attributes |
| **OCP** | Adding features requires modifying existing classes, `isinstance()` chains |
| **LSP** | Subclass raises `NotImplementedError`, empty overrides, type checks |
| **ISP** | Interfaces with 10+ methods, classes implement unused methods |
| **DIP** | Direct instantiation in constructors, can't mock for testing |

**References:**
- [SOLID — Wikipedia](https://en.wikipedia.org/wiki/SOLID)
- [DevIQ — SOLID](https://deviq.com/principles/solid)

## Convention Over Configuration

> "By giving up vain individuality, you can leapfrog the toils of mundane decisions, and make faster progress in areas that really matter."
> — David Heinemeier Hansson, The Rails Doctrine

### Core Concept

**Sensible defaults that work out of the box.** Explicit configuration only when deviating from norm. Core insight: most decisions aren't worth making—if 90% use `id` as primary key, don't force specification.

### The Power of Defaults

| Without CoC | With CoC |
|------------|----------|
| Specify database table name for every model | `User` class → `users` table automatically |
| Configure primary key column | `id` assumed unless overridden |
| Define foreign key naming | `user_id` derived from `User` association |
| Set up file locations manually | `app/models/`, `app/views/`, etc. by convention |

### Real-World Examples

| Framework | Convention | Override When Needed |
|-----------|-----------|---------------------|
| **Rails** | `User` → `users` table | `self.table_name = "legacy_accounts"` |
| **Spring Boot** | Auto-configure from classpath | `@Configuration` for custom beans |
| **Django** | `model_name` → `appname_modelname` table | `class Meta: db_table = "custom"` |
| **Next.js** | `pages/about.js` → `/about` route | Custom routing configuration |
| **pytest** | `test_*.py` files auto-discovered | `pytest.ini` for custom patterns |

### When to Apply

| Good Fit | Poor Fit |
|----------|----------|
| Repeated patterns across projects | Highly unique domain requirements |
| Reducing boilerplate for common cases | Legacy systems with established conventions |
| Framework/library design | When explicitness aids understanding |
| Lowering barriers for beginners | Security-critical configurations |

### The Dark Side

1. **Hidden Magic** — implicit behavior hard to debug
2. **Learning Cliff** — must learn convention to deviate
3. **Rigidity at Scale** — common-case optimizations may not scale

### Summary

1. **Provide sensible defaults** — Common cases should require zero configuration
2. **Allow overrides** — Escape hatches for when convention doesn't fit
3. **Conventions compose** — Build deeper abstractions from consistent patterns
4. **Document the magic** — Implicit behavior must be discoverable
5. **Know when to deviate** — Convention serves you until it doesn't; then configure explicitly

**References:**
- [Martin Fowler — CoC](https://martinfowler.com/bliki/CoC.html)
- [The Rails Doctrine](https://rubyonrails.org/doctrine#convention-over-configuration) — DHH

## Command-Query Separation

> "Asking a question should not change the answer."
> — Bertrand Meyer

### Core Concept

| Type | Purpose | Returns | Side Effects |
|------|---------|---------|--------------|
| **Query** | Return info | Yes | None |
| **Command** | Change state | None | Yes |

Methods returning values shouldn't change state. Methods changing state shouldn't return values.

### Why CQS Matters

1. **Reasoning Confidence**: Queries are safe to call anywhere
2. **Testing Simplicity**: Queries tested in isolation
3. **Caching Safety**: Queries can be cached
4. **Parallelization**: Queries run concurrently without race conditions

### Anti-Patterns

```python
# ❌ Wrong - Modifies AND returns
def get_or_create_user(self, email: str) -> User:
    user = self.db.find_by_email(email)
    if not user:
        user = User(email=email)
        self.db.save(user)  # Side effect!
    return user

# ✅ Correct - Separate operations
def find_user_by_email(self, email: str) -> User | None:
    """Query: Returns user or None, no side effects."""
    return self.db.find_by_email(email)

def create_user(self, email: str) -> None:
    """Command: Creates user, returns nothing."""
    self.db.save(User(email=email))
```

### Pragmatic Exceptions

- Stack pop operation (atomic)
- Thread-safe increment-and-get
- Database identity generation

### Summary

1. **Separate queries from commands** — Return value OR change state, not both
2. **Queries are safe** — Call them anywhere, cache them, parallelize them
3. **Commands need care** — Order matters, test state changes explicitly
4. **Break CQS pragmatically** — Atomic operations sometimes require both

**References:**
- [Martin Fowler — CommandQuerySeparation](https://martinfowler.com/bliki/CommandQuerySeparation.html)
- *Object-Oriented Software Construction* (Bertrand Meyer, 1988)

## Code Reusability

> "A little copying is better than a little dependency."
> — Rob Pike

### Core Concept

**Code usable in multiple contexts without modification.** Unlike DRY (eliminating existing duplication), reusability is forward-looking.

**The paradox**: Reusable components cost 3-10x more to develop. Payoff only materializes with actual reuse.

### Characteristics of Reusable Code

| Trait | Description |
|-------|-------------|
| **Modular** | Self-contained with minimal external dependencies |
| **Generic** | Handles a range of inputs without modification |
| **Well-documented** | Clear API, usage examples, edge cases documented |
| **Stable Interface** | Public API changes infrequently |
| **Thoroughly Tested** | Works reliably across scenarios |

### The Reusability Trap

Designing for reuse before proving need creates complexity without value. Rule of Three applies: wait until three different contexts.

```python
# ❌ Wrong - Premature reusability (YAGNI violation)
class GenericDataProcessor:
    def __init__(self, parser, transformer, validator, serializer):
        self.parser = parser
        # ...

# ✅ Correct - Start specific, generalize when needed
def parse_user_csv(csv_data: str) -> list[dict]:
    """Parse user data from CSV format."""
    rows = csv_data.strip().split('\n')
    headers = rows[0].split(',')
    return [dict(zip(headers, row.split(','))) for row in rows[1:]]
```

### When Reusability Hurts

Verbose, redundant code sometimes beats elegant abstractions:
- **Debugging**: Isolated code means problems stay isolated
- **Onboarding**: Simple duplication is easier to understand than clever abstractions
- **Change velocity**: Modifying copy-pasted code can't break other systems
- **Coupling**: "Reusable" components become coupling points across systems

### Summary

1. **Reusability is earned, not designed** — Wait for three use cases before investing
2. **Upfront cost is real** — Reusable code costs more to develop and understand
3. **Dependencies are the enemy** — Minimize external coupling; a little copying beats a little dependency
4. **Simple duplication can be better** — Isolated, obvious code often beats clever abstractions
5. **Stable interfaces enable reuse** — Public APIs should change rarely

**References:**
- [The Wrong Abstraction](https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction) — Sandi Metz
- [Go Proverbs — "A little copying is better than a little dependency"](https://go-proverbs.github.io/)
