## Collections and Functional Patterns

> "Prefer immutable data. It is easier to reason about."
> — *Twitter Effective Scala*

### Core Concept

Scala's collections library is large. The most common review mistakes are: reaching for a mutable collection when an immutable one works, picking the wrong immutable type, writing manual recursion without `@tailrec`, and building unreadable chains. Each has a simple fix.

### Immutable collections by default

Use `List`, `Vector`, `Set`, and `Map` from `scala.collection.immutable` (the default namespace). Only switch to mutable when a profiler shows it matters.

```scala
// ❌ Mutable when immutable suffices
val users = scala.collection.mutable.ListBuffer[User]()
users += fetchUser(1)
users += fetchUser(2)

// ✅ Build immutable from the start
val users: List[User] = List(fetchUser(1), fetchUser(2))
```

### Choose the right immutable type

| Type | Use when |
|---|---|
| `List` | Sequential processing, frequent head/tail operations |
| `Vector` | Random access, frequent updates in the middle |
| `Set` | Membership tests, deduplication |
| `Map` | Key-value lookup |
| `Array` | JVM interop, performance-critical tight loops only |

```scala
// ❌ Using List for random-access workloads
val items: List[Item] = loadItems()
val third = items(2)  // O(n)

// ✅ Vector for indexed access
val items: Vector[Item] = loadItems().toVector
val third = items(2)  // O(log n)
```

### Prefer higher-order functions; use `@tailrec` for recursion

`map`, `filter`, `foldLeft`, `flatMap`, and `collect` cover most patterns and are easier to read than explicit recursion. When recursion is the clearest approach, always annotate with `@tailrec` so the compiler catches stack-overflow bugs.

```scala
// ❌ Manual recursion without @tailrec — will stack-overflow on large lists
def sum(items: List[Int]): Int =
  if items.isEmpty then 0 else items.head + sum(items.tail)

// ✅ Higher-order function
val total = items.sum

// ✅ When recursion is truly needed, annotate
import scala.annotation.tailrec

@tailrec
def sum(items: List[Int], acc: Int = 0): Int = items match
  case Nil          => acc
  case head :: tail => sum(tail, acc + head)
```

### For-comprehensions for chained monadic operations

For-comprehensions are syntactic sugar for nested `flatMap`/`map` calls. Use them when chaining 3+ operations over `Option`, `Either`, `Future`, or similar — they read like sequential steps.

```scala
// ❌ Nested flatMap — hard to follow
getUser(id).flatMap(user =>
  getOrder(user.defaultOrderId).flatMap(order =>
    getShipment(order.id).map(shipment => (user, order, shipment))))

// ✅ For-comprehension — reads like sequential logic
for
  user     <- getUser(id)
  order    <- getOrder(user.defaultOrderId)
  shipment <- getShipment(order.id)
yield (user, order, shipment)
```

Don't force for-comprehensions for a single `map` or `flatMap` — they add noise there.

### Name intermediate steps in long chains

A chain of 4+ operations is harder to debug and read than the same logic split into named values.

```scala
// ❌ Long, hard to debug
users.filter(_.isActive).sortBy(_.createdAt).map(_.toDTO)
  .groupBy(_.department).values.flatMap(_.take(5)).toList

// ✅ Named intermediates — type is clear, each step is debuggable
val active     = users.filter(_.isActive)
val sorted     = active.sortBy(_.createdAt)
val byDept     = sorted.map(_.toDTO).groupBy(_.department)
val topPerDept = byDept.values.flatMap(_.take(5)).toList
```

### Summary

1. **Immutable collections by default**; mutable only when profiling justifies it.
2. **Match collection type to access pattern**: `List` for sequential, `Vector` for indexed, `Set`/`Map` for lookup.
3. **Prefer HOFs** (`map`, `filter`, `fold`) over manual recursion.
4. **Always `@tailrec`** on recursive functions to catch non-tail calls at compile time.
5. **For-comprehensions** for 3+ chained monadic steps.
6. **Name intermediate values** in chains longer than 3 operations.

**References:**
- [Twitter Effective Scala — Collections](https://twitter.github.io/effectivescala/#Collections)
- [Databricks Scala Style Guide — Collections](https://github.com/databricks/scala-style-guide#collections)
- [Scala Documentation — Collections Overview](https://docs.scala-lang.org/overviews/collections-2.13/overview.html)
- [Scala `tailrec` annotation](https://www.scala-lang.org/api/current/scala/annotation/tailrec.html)
