## Explicit Return Types on Public Members

> "Type inference is great for local variables, but public API return types should be explicit."
> — *Databricks Scala Guide*

### Core Concept

Public methods and vals are the contract your module publishes. When the return type is inferred, that contract silently changes whenever the implementation changes — callers break at runtime, not at the definition site. Explicit return types make the contract compiler-checked documentation.

The same logic applies doubly to `implicit` / `given` declarations: missing type annotations cause the compiler to pick the wrong instance, often silently, producing bugs that are extremely difficult to trace.

### Explicit return types on public methods

```scala
// ❌ Caller's inference depends on every implementation detail
def getUserCount = users.size
def processData(input: String) = parseAndValidate(input)

// ✅ Contract is stable regardless of implementation changes
def getUserCount(): Int = users.size
def processData(input: String): Either[ValidationError, Result] = parseAndValidate(input)
```

Exceptions: private methods, local defs, and one-liner vals whose type is obvious (`val x = 42`).

### Annotate implicits and givens

```scala
// ❌ Wrong instance can be silently selected
implicit val config = Config(8080, "localhost")
given config = Config(8080, "localhost")

// ✅ Type annotation makes the declaration unambiguous
implicit val config: Config = Config(8080, "localhost")
given config: Config = Config(8080, "localhost")
```

### Prefer `given`/`using` over `implicit` in Scala 3

`implicit` is a single keyword that covers instances, parameters, conversions, and extension methods — each with different semantics. Scala 3 separates them:

- `given` for instances (replaces `implicit val/def`)
- `using` for contextual parameters (replaces `implicit` parameter lists)

```scala
// ❌ Scala 2 style in a Scala 3 codebase
implicit val userOrdering: Ordering[User] = Ordering.by(_.id)
def sorted(users: List[User])(implicit ord: Ordering[User]): List[User] = ...

// ✅ Scala 3 idiom
given Ordering[User] = Ordering.by(_.id)
def sorted(users: List[User])(using Ordering[User]): List[User] = ...
```

### Avoid implicit conversions

Implicit conversions silently change the type of an expression. The result compiles but the conversion is invisible at the call site, making bugs extremely hard to spot.

```scala
// ❌ Silent conversion — dangerous
implicit def stringToInt(s: String): Int = s.toInt
val x: Int = "42"  // looks like a type error, but compiles

// ✅ Explicit conversion
val x: Int = "42".toInt

// ✅ Extension methods are fine (the caller still opts in explicitly)
extension (s: String)
  def asInt: Int = s.toInt
val x: Int = "42".asInt
```

In Scala 3, `implicit def` for conversions triggers a deprecation warning unless `import scala.language.implicitConversions` is in scope — treat that import as a red flag in review.

### Summary

1. **Explicit return type** on every public method and val.
2. **Type annotation required** on every `implicit val/def` and `given`.
3. **Prefer `given`/`using`** over `implicit` in Scala 3 code.
4. **No implicit conversions** — use extension methods or explicit calls.

**References:**
- [Scala Style Guide — Return Types](https://docs.scala-lang.org/style/types.html)
- [Databricks Scala Style Guide](https://github.com/databricks/scala-style-guide#implicit)
- [Scala 3 — Contextual Abstractions](https://docs.scala-lang.org/scala3/reference/contextual/)
- [Scala 3 — Implicit Conversions](https://docs.scala-lang.org/scala3/reference/contextual/conversions.html)
