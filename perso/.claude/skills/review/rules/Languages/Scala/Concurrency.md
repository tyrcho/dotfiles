## Concurrency with Futures

> "Prefer Futures for independent, one-shot async operations. Use Actors only when you need long-lived mutable state or supervision."
> — *Twitter Effective Scala*

### Core Concept

`scala.concurrent.Future` is the standard async primitive for stateless, one-shot operations (HTTP calls, database queries, file I/O). Three rules keep Future-based code safe: always provide an `ExecutionContext`, never block inside a Future, and always handle failures explicitly.

### Require an explicit `ExecutionContext`

Every `Future` constructor needs an `ExecutionContext`. Accept it via `using` (Scala 3) or `implicit` (Scala 2) so callers control the thread pool. Don't hardcode `ExecutionContext.global` inside library or service code — callers with tight SLAs need to supply their own pool.

```scala
// ❌ Hardcoded global EC — callers lose control
def fetchUser(id: Int): Future[User] =
  import scala.concurrent.ExecutionContext.Implicits.global
  Future(db.query(id))

// ✅ Caller-supplied EC
def fetchUser(id: Int)(using ExecutionContext): Future[User] =
  Future(db.query(id))
```

### Never block inside a Future or on a Future

`Await.result` blocks the calling thread until the Future completes. In a thread-pool-backed service this starves all other requests sharing that thread.

When you must call blocking code (JDBC, a legacy SDK), isolate it with `scala.concurrent.blocking` so the `ExecutionContext` can compensate by adding threads.

```scala
// ❌ Blocks thread — starves the thread pool
val user = Await.result(fetchUser(id), 5.seconds)

// ❌ Blocking call without annotation — EC can't compensate
Future { legacyJdbcCall(sql) }

// ✅ Chain with combinators
fetchUser(id).map(greet)

// ✅ Blocking call wrapped so the EC knows to spin up a thread
Future { blocking { legacyJdbcCall(sql) } }
```

`Await` in production code is almost always wrong. The only legitimate uses are at the outer edge of a main method or in tests.

### Always handle Future failures

An unhandled failed Future is silently discarded by default. Use `recover`, `recoverWith`, or `onComplete` — never leave a Future chain that drops the failure branch.

```scala
// ❌ Failure is silently swallowed
fetchUser(id).map(sendEmail)

// ✅ Recover with a fallback
fetchUser(id)
  .recover { case _: TimeoutException => defaultUser }
  .map(sendEmail)

// ✅ Log and surface at the boundary
fetchUser(id).onComplete {
  case Success(user)  => handleUser(user)
  case Failure(ex)    => log.error("fetchUser failed", ex)
}
```

### Combine independent Futures in parallel

When two Futures are independent, start both before awaiting either. Sequencing them wastes time equal to the first Future's duration.

```scala
// ❌ Sequential — total time = latency(A) + latency(B)
for
  user  <- fetchUser(id)
  posts <- fetchPosts(id)
yield (user, posts)

// ✅ Parallel — total time = max(latency(A), latency(B))
val userF  = fetchUser(id)
val postsF = fetchPosts(id)
for
  user  <- userF
  posts <- postsF
yield (user, posts)
```

### Reserve Actors for long-lived stateful workloads

Actors add supervision, mailbox ordering, and location transparency. For a single async API call, a Future is simpler and sufficient.

```scala
// ❌ Actor for a stateless, one-shot fetch
class FetchUserActor(id: Int) extends Actor:
  def receive = { case Fetch => fetchUser(id).pipeTo(sender()) }

// ✅ Just use a Future
def fetchUser(id: Int)(using ExecutionContext): Future[User] = ...
```

Use Actors when you need: mutable state that multiple callers access serially, supervision hierarchies, or back-pressure via mailbox throttling.

### Summary

1. **Explicit `ExecutionContext`** via `using`/`implicit` — never hardcode `global` in library code.
2. **No `Await.result`** in production; use combinators (`map`, `flatMap`, `recover`).
3. **Wrap blocking calls** with `scala.concurrent.blocking`.
4. **Always handle the failure branch** with `recover`, `recoverWith`, or `onComplete`.
5. **Start independent Futures before the for-comprehension** to run them in parallel.
6. **Actors only for long-lived stateful work**; Futures for stateless async.

**References:**
- [Twitter Effective Scala — Futures](https://twitter.github.io/effectivescala/#Concurrency)
- [Scala Documentation — Futures and Promises](https://docs.scala-lang.org/overviews/core/futures.html)
- [Scala `scala.concurrent.blocking`](https://www.scala-lang.org/api/current/scala/concurrent/package.html#blocking)
