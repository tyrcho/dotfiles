# Robustness and Safety

## Fail-Fast & Defensive Programming

> "The best debugging is the debugging you never have to do because you found the problem immediately."
> — Jim Shore

### Core Concept

**Detect and report errors at the earliest possible moment.** Don't let invalid state propagate.

1. **Fail-Fast** — Detect early, fail immediately with clear diagnostics
2. **Defensive Programming** — Anticipate misuse, validate at boundaries

### Contracts

| Contract | Responsibility | Example |
|----------|---------------|---------|
| **Preconditions** | Caller must satisfy before calling | `assert user_id is not None` |
| **Postconditions** | Method must satisfy before returning | `assert result.is_valid()` |
| **Invariants** | Must hold throughout object lifetime | `assert self.balance >= 0` |

### Common Patterns

```python
# ✅ Guard Clauses - Fail fast at entry
def process_order(order):
    if order is None:
        raise ValueError("order required")
    if not order.items:
        raise ValueError("items required")

# ✅ Config Validation at Startup
def __init__(self):
    self.key = os.getenv("API_KEY")
    if not self.key:
        raise ConfigError("API_KEY required")
```

### Error Handling Strategies

| Error Type | Strategy |
|------------|----------|
| **Precondition violation** | Raise immediately |
| **Transient failure** | Retry with backoff |
| **Deterministic failure** | Fail permanently |
| **Invariant violation** | Assert (crash in dev) |

### Summary

1. **Validate early** — Check inputs at function entry, config at startup
2. **Fail loudly** — Clear error messages beat silent corruption
3. **Distinguish error types** — Transient (retry) vs. deterministic (fail) vs. bug (crash)
4. **Use assertions for invariants** — Things that should never be false (see also: Design by Contract)
5. **Trust validated data** — Don't re-validate inside trusted boundaries (see also: Parse, Don't Validate)

**References:**
- [Fail Fast](https://www.martinfowler.com/ieeeSoftware/failFast.pdf) — Jim Shore, IEEE Software, 2004

## Design by Contract

> "A software system is not a bunch of components thrown together. It is a construction of interacting elements, connected by clear contracts."
> — Bertrand Meyer

### Core Concept

**Agreements between callers and routines.** Functions promise results (postconditions) **if** callers meet requirements (preconditions).

### Precondition, Postcondition, Invariant

| Element | Definition | Who Benefits | Who Obligates |
|---------|------------|--------------|---------------|
| **Precondition** | What must be true before | Supplier | Client |
| **Postcondition** | What the routine guarantees | Client | Supplier |
| **Invariant** | What must always be true | Both | Supplier |

### Inheritance Rules (Liskov Substitution)

| Contract Element | Subtype Rule |
|------------------|--------------|
| **Preconditions** | Can only be **weakened** |
| **Postconditions** | Can only be **strengthened** |
| **Invariants** | Can only be **strengthened** |

### DbC vs. Defensive Programming

| Aspect | Design by Contract | Defensive Programming |
|--------|-------------------|----------------------|
| **Philosophy** | Trust but verify at boundaries | Trust no one |
| **Responsibility** | Caller ensures preconditions | Callee handles all cases |
| **When to use** | Internal interfaces | External interfaces |

### Summary

1. **Contracts make responsibilities explicit** — Caller ensures preconditions; supplier ensures postconditions
2. **Invariants define valid object state** — Must hold after construction and every public method
3. **Assertions are executable contracts** — Document and verify simultaneously (see also: Fail-Fast)
4. **DbC complements defensive programming** — Use DbC internally, defensive at boundaries

**References:**
- [Design by Contract — Eiffel](https://www.eiffel.org/doc/eiffel/Design_by_Contract_(TM))
- *Object-Oriented Software Construction* (Bertrand Meyer, 1988)

## Postel's Law (Robustness Principle)

> "Be conservative in what you send, be liberal in what you accept."
> — Jon Postel, RFC 793 (1981)

### Core Concept

**Conservative output, liberal input.** Generate strictly conformant output; accept non-conformant input if meaning is clear.

### Real-World Examples

| System | How Postel's Law Applied | Outcome |
|--------|-------------------------|---------|
| **HTML Browsers** | Render malformed HTML gracefully | Web grew explosively; browser code became nightmarishly complex |
| **Unix Pipes** | Tools accept varied input, produce consistent output | Composable ecosystem |
| **SMTP Email** | Accept lines >998 chars despite spec limit | Pragmatic interop; many systems now depend on non-standard behavior |
| **JSON APIs** | Ignore unknown fields | Forward-compatible evolution |

### When to Apply

| Context | Recommendation |
|---------|----------------|
| **Protocol extensions** | Ignore unknown fields; don't reject |
| **Public APIs** | Accept variations; can't control all clients |
| **Backward compatibility** | Old clients shouldn't break with new servers |
| **Security-critical input** | Validate strictly; liberal acceptance creates attack surface |
| **Internal systems** | Strict validation catches bugs early |

### The Tolerant Reader Pattern

Ignore unknown fields rather than failing.

### The Dark Side

| Problem | Description |
|---------|-------------|
| **Specification Rot** | Receivers accept malformed input → senders never fix bugs |
| **Security Vulnerabilities** | "Reasonable" input may be crafted to exploit edge cases |
| **Hidden Bugs** | Liberal receivers mask sender bugs; problems surface years later |
| **Bug-for-Bug Compatibility** | New implementations must replicate bugs to maintain compatibility |

### Modern Balanced Approach

```python
def process_webhook(data: dict) -> None:
    # STRICT: Validate required fields (fail-fast)
    if "event_type" not in data:
        raise ValueError("Missing required field: event_type")
    if "timestamp" not in data:
        raise ValueError("Missing required field: timestamp")

    # TOLERANT: Ignore unknown fields (enables future extensions)
    event_type = data["event_type"]
    payload = data.get("payload", {})

    # CONSERVATIVE: Output follows strict contract
    handle_event(event_type, payload)
```

### Summary

1. **Conservative output, liberal input** — Generate strictly, accept generously
2. **Enables extensibility** — Unknown fields should be ignored, not rejected
3. **Has a dark side** — Masks bugs, enables specification rot, creates security risks
4. **Context matters** — Liberal for interop and extensibility; strict for security
5. **Modern balance** — Validate required fields strictly, ignore unknowns, output predictably

**References:**
- [RFC 761 §2.10 — TCP](https://datatracker.ietf.org/doc/html/rfc761#section-2.10) — Jon Postel, 1980
- [Robustness Principle — Wikipedia](https://en.wikipedia.org/wiki/Robustness_principle)

## Resilience & Graceful Degradation

> "In complex systems, failure is the normal state. Success is the special case that requires explanation."
> — Richard Cook

### Core Concept

**Continue operating despite partial failures.** Anticipate failure, implement recovery, degrade gracefully.

### Retry, Fallback, Protect

| Pillar | Purpose | Mechanism |
|--------|---------|-----------|
| **Retry** | Recover from transient failures | Exponential backoff with jitter |
| **Fallback** | Provide degraded service | Cached data, default values |
| **Protect** | Prevent cascade failures | Circuit breakers, timeouts |

### Pattern 1: Exponential Backoff with Jitter

```python
delay = min(base_delay * 2^attempt + random_jitter, max_delay)
```

### Pattern 2: Circuit Breaker

Three states: CLOSED (normal) → OPEN (fail fast) → HALF-OPEN (test recovery)

### Pattern 3: Graceful Degradation

```python
# Cascading fallback strategy
def get_recommendations(user_id: str) -> list[Product]:
    try:
        return recommendation_service.get_personalized(user_id)
    except ServiceUnavailableError:
        cached = cache.get(f"recommendations:{user_id}")
        if cached:
            return cached
        return get_popular_items()  # Final fallback
```

### Summary

1. **Failures are inevitable** — Design for them, don't assume success
2. **Retry with exponential backoff and jitter** — Prevents thundering herd
3. **Only retry transient errors** — Auth failures should fail fast
4. **Use circuit breakers** — Prevent cascading failures
5. **Always set timeouts** — Unbounded waits exhaust resources

**References:**
- *Release It!* (Michael Nygard, 2007)
- [AWS Architecture Blog — Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)

## Principle of Least Privilege

> "Every program and every user of the system should operate using the least set of privileges necessary to complete the job."
> — Jerome Saltzer, 1974

### Core Concept

**Minimum permissions necessary for intended function — nothing more.**

1. **Minimize Attack Surface** — Fewer permissions = fewer entry points
2. **Limit Blast Radius** — Contain damage when breaches occur

74% of breaches start with privileged credential abuse
([Verizon DBIR 2023](https://www.verizon.com/business/resources/reports/dbir/)).

### Application at Every Level

| Level | Example |
|-------|---------|
| **Function** | A function that reads config shouldn't have write access |
| **Class** | A `ReportGenerator` shouldn't have user deletion capabilities |
| **Service** | A payment microservice shouldn't access user profile data |
| **Account** | A database user for reads shouldn't have DROP TABLE privileges |

### Common Violations

**Code Smells**: Service accounts with `*` wildcard permissions, database connections with admin privileges, shared credentials across services, functions that accept more capabilities than needed.

**Verbal Cues**: "Just give it admin access, it's easier", "We'll lock it down later", "It needs these permissions for debugging"

### Anti-Patterns

```python
# ❌ Wrong - Over-privileged database connection
def get_user_email(user_id: int) -> str:
    conn = get_admin_connection()  # Has DELETE, DROP, etc.
    return conn.execute("SELECT email FROM users WHERE id = ?", user_id)

# ✅ Correct - Minimal privileges for the task
def get_user_email(user_id: int) -> str:
    conn = get_readonly_connection()  # Only SELECT privilege
    return conn.execute("SELECT email FROM users WHERE id = ?", user_id)
```

```yaml
# ❌ Wrong - IAM policy with wildcard
Effect: Allow
Action: "s3:*"
Resource: "*"

# ✅ Correct - Scoped to specific actions and resources
Effect: Allow
Action: ["s3:GetObject", "s3:PutObject"]
Resource: "arn:aws:s3:::my-bucket/uploads/*"
```

### Implementation Strategies

| Strategy | Description |
|----------|-------------|
| **Default deny** | Start with no access, explicitly grant what's needed |
| **Separate accounts by function** | Different credentials for read vs. write operations |
| **Time-bounded access** | Temporary elevated privileges that expire |
| **Audit unused permissions** | Regularly review and remove permissions not being used |

### Summary

1. **Grant minimum necessary permissions** — Start with nothing, add only what's required
2. **Scope permissions tightly** — Specific resources, specific actions, specific time windows
3. **Separate credentials by function** — Read-only users for reads, write users for writes
4. **Audit and prune regularly** — Permissions accumulate; actively remove unused access
5. **Design for minimal access** — Functions, classes, and services should request only what they need

**References:**
- [Saltzer & Schroeder — The Protection of Information in Computer Systems](http://web.mit.edu/Saltzer/www/publications/protection/) — 1975
- [OWASP — Access Control](https://owasp.org/www-community/Access_Control)
