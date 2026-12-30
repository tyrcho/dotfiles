# Simplicity and Minimalism

## KISS: Keep It Simple, Stupid

> "Perfection is achieved, not when there is nothing more to add, but when there is nothing left to take away."
> — Antoine de Saint-Exupéry

### Core Concept

KISS is the discipline of **avoiding unnecessary complexity**. Coined by Kelly Johnson at Lockheed Skunk Works (1960), the principle states systems work best when kept simple.

**Two sins of complexity:**
1. **Too many parts** in the system
2. **Too many interconnected parts** coupling the system together

**Simple ≠ Easy:** Simple systems have few interconnected parts. Easy tasks require little effort.

### Measuring Complexity

| Metric | Measures | Threshold | Use Case |
|--------|----------|-----------|----------|
| **Cyclomatic Complexity** | Independent paths through code | ≤10/function | Test planning |
| **Cognitive Complexity** | Mental effort to understand | ≤15/function | Readability |

### Common Violations

**Code Smells**: Single-implementation interfaces, factories of factories, deep inheritance, "clever" one-liners.

**Verbal Cues**: "This pattern will be useful when...", "Let me make this more flexible...", "This is the proper enterprise way..."

### Four Classes of Violations

| Class | Example |
|-------|---------|
| **Cleverness Over Clarity** | Nested ternaries, regex golf |
| **Premature Optimization** | Caching before profiling |
| **Unnecessary Abstraction** | Interface for single implementation |
| **Speculative Generality** | Calculator with plugin architecture |

### Anti-Patterns

```python
# ❌ Wrong - Over-engineered calculator
class OperationInterface(ABC):
    @abstractmethod
    def execute(self, a: float, b: float) -> float: ...

class AddOperation(OperationInterface):
    def execute(self, a, b): return a + b

class OperationFactory:
    def create(self, op: str) -> OperationInterface: ...

# ✅ Correct - Direct solution
def calculate(a: float, b: float, op: str) -> float:
    if op == '+': return a + b
    if op == '-': return a - b
    if op == '*': return a * b
    if op == '/': return a / b
    raise ValueError(f"Unknown operation: {op}")
```

### The Simplicity Test

Before adding complexity: **Can a junior understand this?** — **Does it solve a problem we have today?** — **Am I trying to impress or communicate?**

### Summary

1. **Fewer parts, fewer connections** — complexity kills maintainability
2. **Simple ≠ Easy** — simple systems may require skill to build
3. **Junior-readable code** — if they can't understand it, it's too complex
4. **Hardcode first** — add configurability when proven necessary (see also: YAGNI)
5. **Measure complexity** — cyclomatic ≤10, cognitive ≤15 per function
6. **Simplest sufficient code** — not incomplete, not over-engineered

**References:**
- [KISS Principle — Wikipedia](https://en.wikipedia.org/wiki/KISS_principle) — Kelly Johnson, Lockheed Skunk Works
- *A Philosophy of Software Design* (John Ousterhout, 2018)

## YAGNI: You Aren't Gonna Need It

> "Always implement things when you actually need them, never when you just foresee that you need them."
> — Ron Jeffries, XP co-founder

### Core Concept

YAGNI is the discipline of **not building functionality until it's required**. Every feature has costs: development, testing, maintenance, cognitive load. Features you don't need yet carry these costs without delivering value.

**The trap**: "While I'm here, I'll just add..." — **The reality**: ⅔ of speculative features fail to improve their target metrics.

### Four Costs of YAGNI Violations

| Cost | Description |
|------|-------------|
| **Build** | Time developing, testing, debugging unused code |
| **Delay** | Value lost by not building needed features instead |
| **Carry** | Complexity slowing all future development |
| **Repair** | Fixing when requirements differ from predictions |

### When YAGNI Applies

| Apply YAGNI | Don't Apply YAGNI |
|-------------|-------------------|
| Speculative features | Security (build in from start) |
| "Just in case" abstractions | Logging/observability |
| Unused configuration options | API versioning (public APIs) |
| Premature optimization | CI/CD and testing infrastructure |
| Generic frameworks for single use | Data migration paths |

### Common Violations

**Code Smells**: Config options no one uses, ABC with one implementation, extensibility points never extended, commented "future" code, unused API endpoints.

**Verbal Cues**: "We might need this later", "Just in case", "While we have the hood open...", "For future flexibility..."

### Anti-Patterns

```python
# ❌ Wrong - Speculative abstraction
class DataExporter(ABC):
    @abstractmethod
    def export(self, data): ...

class JSONExporter(DataExporter):
    def export(self, data): return json.dumps(data)
# CSVExporter, XMLExporter never built...

# ✅ Correct - Build what you need
def export_to_json(data):
    return json.dumps(data)
# Add abstraction when second exporter is needed
```

### The Delete Test

Before adding code: **Who needs this today?** (not "might need") — **What breaks without it?** (if nothing, skip it) — **Can we add it later?** (usually yes, with better understanding)

### Summary

1. **Build only what's needed now** — ⅔ of speculative features fail
2. **Delete speculative code** — git has history
3. **Hardcode first** — configure when needed (see also: KISS)
4. **Concrete over abstract** — until third occurrence (see also: DRY's Rule of Three)
5. **Keep code malleable** — YAGNI requires easy-to-change code

**References:**
- [Yagni](https://martinfowler.com/bliki/Yagni.html) — Martin Fowler
- [Extreme Programming Explained](https://en.wikipedia.org/wiki/Extreme_programming) — Kent Beck (1999)

## Small Functions

> "The first rule of functions is that they should be small. The second rule of functions is that they should be smaller than that."
> — Robert C. Martin, *Clean Code*

### Core Concept

Small Functions is the principle that **functions should be short, focused, and do one thing well**. Decompose logic into small, named units that can be understood at a glance.

**Guideline sizes** (not rigid rules):
- **Ideal**: 5-15 lines
- **Warning**: 20-30 lines
- **Smell**: 50+ lines

### Why Small Functions Work

| Large Functions | Small Functions |
|-----------------|-----------------|
| Hard to name (does too many things) | Easy to name (does one thing) |
| Multiple levels of abstraction | Single level of abstraction |
| Difficult to test in isolation | Easy to unit test |
| Changes risk breaking unrelated logic | Changes are localized |

### The Stepdown Rule

See [Single Level of Abstraction (SLAP)](./Clarity%20and%20Readability.md#single-level-of-abstraction-slap) — the canonical definition lives there.

### Common Violations

**Code Smells**:
- Functions over 30 lines
- Multiple `# Section` comments within one function
- Deeply nested conditionals (3+ levels)
- Functions with "And" in the name (`validateAndSave`)

**Verbal Cues**:
- "This function is long but it's all related"
- "Let me add a comment to explain this section"
- "I'll refactor it later when we have time"

### When NOT to Apply

**The Counterargument** (Cindy Sridharan's "Small Functions Considered Harmful"):
- **Loss of locality**: Jumping across many files increases cognitive load
- **Naming explosion**: More functions = more names to invent and remember
- **Shallow modules**: Many trivial functions can be worse than fewer deep ones

**The test**: Can a newcomer understand this function in one read? If yes, it's fine—regardless of line count.

### Anti-Patterns

```python
# ❌ Too shallow - interface complexity exceeds implementation
def is_empty(collection): return len(collection) == 0
def is_not_empty(collection): return len(collection) > 0

# ✅ Better - meaningful abstraction hiding complexity
def get_active_users(user_ids: list[int]) -> list[User]:
    users = fetch_users_batch(user_ids)
    active = [u for u in users if u.is_active]
    return sorted(active, key=lambda u: u.last_active, reverse=True)
```

### Summary

1. **Keep functions short** — 5-20 lines is a good target, 50+ is a smell
2. **One level of abstraction** — Don't mix high-level flow with low-level details
3. **Name the "what"** — Extract code and name the function after its purpose
4. **Balance depth vs. breadth** — Avoid shallow modules with trivial functions
5. **Optimize for the reader** — Newcomers should understand the code quickly

**References:**
- *Clean Code* (Robert C. Martin, 2008)
- [Small Functions Considered Harmful](https://copyconstruct.medium.com/small-functions-considered-harmful-91035d316c29) — Cindy Sridharan

## Guard Clauses (Early Return)

> "The guard clause says, 'This is rare, and if it happens, do something and get out.'"
> — Martin Fowler, *Refactoring*

### Core Concept

Early exit when preconditions aren't met. Check invalid states at the top, return immediately. Keeps the "happy path" at outermost indentation.

**Fights rightward drift**—the "arrow anti-pattern"—by handling exceptions first.

### The Transformation

```python
# ❌ Wrong - Nested conditionals obscure the happy path
def get_pay_amount(employee):
    result = 0
    if employee.is_dead:
        result = dead_amount()
    else:
        if employee.is_separated:
            result = separated_amount()
        else:
            if employee.is_retired:
                result = retired_amount()
            else:
                result = normal_pay_amount()
    return result

# ✅ Correct - Guard clauses make special cases obvious
def get_pay_amount(employee):
    if employee.is_dead:
        return dead_amount()
    if employee.is_separated:
        return separated_amount()
    if employee.is_retired:
        return retired_amount()
    return normal_pay_amount()
```

### When to Use

1. **Precondition validation** — null checks, empty inputs, invalid states
2. **Edge case handling** — special states that bypass normal logic
3. **Base cases** — recursive function termination

### When NOT to Use

When both branches are equally valid, use conventional conditionals (`if`/`else`). A guard clause signals "this is unusual—handle it and leave." Equal-weight branches deserve equal-weight syntax.

### The Single-Return Myth

Some codebases enforce "single return point" rules—a practice from Dijkstra's era when early returns could cause resource leaks in C. In modern languages with garbage collection and `try/finally`, this constraint is obsolete.

### Summary

1. **Exit early for exceptional cases** — handle invalid states at the top
2. **Flatten nested conditionals** — each guard removes a nesting level (see also: Cognitive Load)
3. **Signal intent** — guards = "unusual," if/else = "both paths normal"
4. **Keep guards at the entrance** — preconditions belong at the top
5. **Embrace multiple returns** — single-return is obsolete

**References:**
- [Refactoring Guru — Replace Nested Conditional with Guard Clauses](https://refactoring.guru/replace-nested-conditional-with-guard-clauses)
- *Refactoring* (Martin Fowler, 1999)
