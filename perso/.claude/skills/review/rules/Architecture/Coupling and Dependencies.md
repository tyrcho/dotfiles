# Coupling and Dependencies

## Encapsulation

> "Ask not what an object knows; ask what it can do for you."

### Core Concept

**Bundle data with behavior, hide internals behind interfaces.**

1. **Bundling**: Group related data and behavior
2. **Information Hiding**: Restrict direct access to internal state

### Tell, Don't Ask

Don't query state and decide externally—tell the object what to do.

```python
# ❌ Wrong - Asking for state, making decisions externally
def process_order(order):
    if order.get_status() == "pending":
        if order.get_total() > 100:
            discount = order.get_total() * 0.1
            order.set_total(order.get_total() - discount)
        order.set_status("processed")

# ✅ Correct - Telling the object what to do
def process_order(order):
    order.process()  # Order knows its own business rules
```

### Common Violations

- **Data Classes Without Behavior**: A "data class" that only contains fields and getters/setters
- **Getter/Setter Pairs That Add No Value**: Accessors without validation or computation
- **Returning Mutable Internal State**: Allowing callers to corrupt object invariants
- **Feature Envy**: Methods that use more data from another class than their own

### Summary

1. **Bundle data with behavior** — Objects should do things, not just hold data
2. **Hide implementation details** — Internals can change without affecting callers
3. **Tell, don't ask** — Command objects to act rather than querying their state
4. **Protect invariants** — Use access control to enforce object validity (see also: Parse, Don't Validate)

**References:**
- [Tell Don't Ask](https://martinfowler.com/bliki/TellDontAsk.html) — Martin Fowler
- [Refactoring Guru — Feature Envy](https://refactoring.guru/smells/feature-envy)

## Law of Demeter

> "Each unit should have only limited knowledge about other units: only talk to your immediate friends; don't talk to strangers."
> — Ian Holland

### Core Concept

**Limit knowledge of other objects' structure.** Only interact with immediate dependencies, not through them.

### The "One Dot" Rule

```python
# ❌ Wrong - Multiple dots (train wreck)
customer.get_wallet().get_credit_card().charge(amount)

# ✅ Correct - One dot
customer.charge(amount)  # Customer knows how to charge itself
```

### Formal Definition

A method `m` of object `a` may only invoke methods of:
- `a` itself
- `m`'s parameters
- Objects created within `m`
- `a`'s direct attributes
- Global/module-level objects

**Forbidden**: Methods of objects returned by other method calls.

### Exceptions: When Chaining Is Acceptable

| Pattern | Why It's OK |
|---------|-------------|
| **Builder pattern** | Same object returned; configures self |
| **Fluent interfaces** | Designed for chaining; returns `self` |
| **Data Transfer Objects** | No behavior to encapsulate |
| **Standard library** | `"hello".strip().upper()` — string ops |

### A Note on Tell-Don't-Ask

> "Tell-Don't-Ask encourages moving behavior into objects, but don't become a Getter Eradicator."
> — Martin Fowler

Objects sometimes collaborate effectively by *providing* information. Transformers that simplify data for clients (like `EmbeddedDocument`) are valid query methods. The principle is about co-locating behavior with data, not eliminating all accessors.

### Summary

1. **Only talk to immediate friends** — don't reach through objects
2. **One dot rule** — `a.b()` good, `a.b().c()` suspect
3. **Tell, don't ask** — command objects, don't interrogate (see also: Encapsulation)
4. **Exceptions exist** — builders, fluent APIs, DTOs are fine

**References:**
- [Law of Demeter paper](https://www2.ccs.neu.edu/research/demeter/papers/law-of-demeter/oopsla88-law-of-demeter.pdf) — Lieberherr et al., 1987
- [Tell Don't Ask](https://martinfowler.com/bliki/TellDontAsk.html) — Martin Fowler

## Orthogonality

> "Eliminate effects between unrelated things. Design self-contained components: independent, and with a single, well-defined purpose."
> — Andy Hunt & Dave Thomas

### Core Concept

**Changes in one component don't affect others.** Like a helicopter with coupled controls: fix one bug, two more pop up elsewhere.

### Common Violations

- **Global State**: Becomes a coupling point between different parts
- **Database-Coupled Business Logic**: SQL dialects leak into business logic
- **Presentation Mixed with Logic**: Changing display requires changing computation
- **Feature Creep in Objects**: Objects accumulate responsibilities

### Summary

1. **Two components are orthogonal if changes in one don't affect the other**
2. **Coupling is viral** — a little leads to more
3. **Measure orthogonality** by how many places change when one requirement changes
4. **Techniques that help**: dependency injection, abstract interfaces, avoiding global state

**References:**
- *The Pragmatic Programmer* (Hunt & Thomas, 1999), ch. on orthogonality

## Dependency Injection

> "The key benefit of Dependency Injection is that it removes the dependency that a class has on a concrete implementation."
> — Martin Fowler

### Core Concept

Dependencies "injected" from outside rather than created internally. A class declares what it needs, not how to get it.

### Three Forms

1. **Constructor Injection** (Preferred): Through constructor
2. **Setter Injection**: Through setters after construction
3. **Interface Injection**: Dependency provides injector method

### Anti-Patterns

```python
# ❌ Wrong - Hardcoded dependency
class MovieLister:
    def __init__(self):
        self._finder = ColonDelimitedMovieFinder("movies.txt")  # Coupled!

# ✅ Correct - Injected dependency
class MovieLister:
    def __init__(self, finder: MovieFinder):
        self._finder = finder
```

### Service Lifetimes

| Lifetime | Instance Created | Use Case |
|----------|------------------|----------|
| **Transient** | Every time requested | Lightweight, stateless services |
| **Scoped** | Once per scope/request | Request-specific state |
| **Singleton** | Once for application lifetime | Expensive to create, shared state |

### Summary

1. **DI decouples classes from dependencies** — clients declare needs, not solutions
2. **Constructor injection is preferred** — explicit, immutable, testable
3. **Too many dependencies = SRP violation** — DI makes this visible
4. **Testability is the primary benefit** — swap real dependencies for test doubles

**References:**
- [Inversion of Control Containers and the Dependency Injection pattern](https://martinfowler.com/articles/injection.html) — Martin Fowler

## Composition Over Inheritance

> "Favor object composition over class inheritance."
> — Gang of Four, *Design Patterns*

### Core Concept

**Build complex behavior by combining objects rather than extending classes.**

- **Inheritance** ("is-a"): White-box — subclass sees parent internals
- **Composition** ("has-a"): Black-box — interact via interfaces only

### Why Composition Is Preferred

| Inheritance Problem | Composition Solution |
|---------------------|---------------------|
| Tight coupling to parent | Loose coupling via interfaces |
| Changes cascade to subclasses | Changes isolated to components |
| Hierarchy fixed at compile-time | Components swappable at runtime |
| Class explosion for combinations | Mix components as needed |
| Fragile base class problem | No inherited implementation details |

### Anti-Patterns

```python
# ❌ Wrong - Class explosion via inheritance
class FileLogger: ...
class FileLoggerWithEncryption(FileLogger): ...
class FileLoggerWithCompression(FileLogger): ...
# Combinatorial explosion!

# ✅ Correct - Composition
class Logger:
    def __init__(self, writer: Writer, filters: list[Filter]):
        self.writer = writer
        self.filters = filters

logger = Logger(FileWriter(), [EncryptionFilter(), CompressionFilter()])
```

### Summary

1. **Composition = "has-a"**, Inheritance = "is-a" — choose appropriately
2. **Inheritance breaks encapsulation** — changes cascade unpredictably
3. **Class explosion** — composition avoids combinatorial hierarchies
4. **Runtime flexibility** — swap components without recompiling

**References:**
- *Design Patterns* (Gang of Four, 1994)
- [Refactoring Guru — Composite](https://refactoring.guru/design-patterns/composite)
