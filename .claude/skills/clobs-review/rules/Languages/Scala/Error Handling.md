## Error Handling

> "Exceptions are for exceptional conditions; expected errors belong in the type system."
> — *Scala Best Practices*

### Core Concept

Scala has three standard wrappers for absent or failed values: `Option` for the absence of a value, `Either` for errors that carry context, and `Try` to safely wrap code that throws. Choose the right wrapper so the type signature declares what can go wrong — callers cannot forget to handle it.

### `Option[T]` — absence is not an error

Use `Option` when a value can legitimately be absent and that absence needs no explanation. Never call `.get` — it throws `NoSuchElementException`.

```scala
// ❌ .get throws if None
val name = getUserById(id).get.name

// ✅ Pattern match
getUserById(id) match
  case Some(user) => process(user)
  case None       => logger.warn(s"user $id not found")

// ✅ Map over present value
val displayName = getUserById(id).map(_.name).getOrElse("Unknown")
```

### `Either[E, V]` — errors that carry context

Use `Either` when the failure needs a message or a structured error type. Prefer a specific sealed error type over raw `String`.

`Either` is right-biased since Scala 2.12: `flatMap` and `map` operate on the `Right` value, making it a drop-in monad.

```scala
// ❌ String errors lose structure; callers cannot programmatically inspect them
def validateEmail(s: String): Either[String, Email] = ...

// ✅ Sealed error type — callers can pattern-match on the specific case
sealed trait ValidationError
case class InvalidFormat(msg: String)    extends ValidationError
case class AlreadyRegistered(email: String) extends ValidationError

def validateEmail(s: String): Either[ValidationError, Email] =
  if s.contains("@") then Right(Email(s))
  else Left(InvalidFormat(s"$s is not a valid email address"))

// ✅ Chain with for-comprehension
for
  email <- validateEmail(input)
  user  <- createUser(email)
  _     <- sendConfirmation(user)
yield user
```

### `Try[T]` — wrapping exception-throwing code

Use `Try` to convert exception-based APIs into functional ones at the boundary. Don't expose `Try` in public API return types — convert to `Either` or handle inside.

```scala
// ✅ Wrap at the boundary; convert outward
def parseConfig(path: String): Either[String, Config] =
  Try(Json.parse(io.Source.fromFile(path).mkString).as[Config])
    .toEither
    .left.map(_.getMessage)

// ❌ Returning Try from a public API leaks exception-handling style
def parseConfig(path: String): Try[Config] = ...  // callers can't compose easily
```

### Never throw for expected errors

Exceptions escape the type system — callers cannot see from the signature that a method can fail. Reserve `throw` for truly unrecoverable programmer errors (assertion violations, contract breaches in library code).

```scala
// ❌ Caller has no idea this can fail
def divide(a: Int, b: Int): Int =
  if b == 0 then throw new ArithmeticException("division by zero")
  else a / b

// ✅ Caller must handle the failure
def divide(a: Int, b: Int): Either[String, Int] =
  if b == 0 then Left("division by zero") else Right(a / b)
```

### Exhaustive pattern matching on error branches

Match all cases — use `sealed` traits so the compiler enforces this (see `Pattern Matching and ADTs.md`). Avoid `case _ =>` catch-alls that silently swallow new error variants.

```scala
// ❌ New ValidationError subclass is silently ignored
validateEmail(input) match
  case Right(email)             => send(email)
  case Left(_: InvalidFormat)   => println("bad format")
  case Left(_)                  => ()  // silent catch-all

// ✅ Exhaustive — compiler warns when new case added
validateEmail(input) match
  case Right(email)                    => send(email)
  case Left(InvalidFormat(msg))        => println(s"bad format: $msg")
  case Left(AlreadyRegistered(email))  => println(s"$email already registered")
```

### Summary

1. **`Option`** for absence — never `.get`.
2. **`Either[SealedErrorType, V]`** when the error needs context or the caller needs to inspect it.
3. **`Try`** only at exception-throwing boundaries; convert to `Either` before returning from public APIs.
4. **Never `throw`** for expected failures — encode them in return types.
5. **Exhaustive matches** on error branches — sealed types + compiler warnings enforce this.

**References:**
- [Twitter Effective Scala — Error handling](https://twitter.github.io/effectivescala/#Error%20handling)
- [Xebia — Try, Option, or Either](https://xebia.com/blog/try-option-or-either/)
- [Scala Documentation — Either](https://www.scala-lang.org/api/current/scala/util/Either.html)
- [Scala Documentation — Try](https://www.scala-lang.org/api/current/scala/util/Try.html)
