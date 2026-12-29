## Pattern Matching and ADTs

> "Sealed traits + case classes give you a domain model the compiler can check."
> — *Programming in Scala*

### Core Concept

Algebraic Data Types (ADTs) — sealed trait hierarchies — are one of Scala's strongest tools for making illegal states unrepresentable. The pattern-matching compiler exhaustiveness check is only as useful as the ADT definition: a non-sealed base means no exhaustiveness check; a `case _` catch-all silently defeats it.

### Use `sealed` traits for ADTs

Mark the base trait/class `sealed` so the compiler knows all subclasses are in the same file and can warn when a match is non-exhaustive.

```scala
// ❌ Non-sealed — no exhaustiveness check
trait Animal
case class Dog(name: String) extends Animal
case class Cat(name: String) extends Animal

// ✅ Sealed — compiler enforces all cases are handled
sealed trait Animal
case class Dog(name: String) extends Animal
case class Cat(name: String) extends Animal
case object Bird extends Animal

def speak(a: Animal): String = a match
  case Dog(name) => s"$name barks"
  case Cat(name) => s"$name meows"
  case Bird      => "tweet"
  // Adding a new subclass without updating this match → compile warning
```

In Scala 3, `enum` is the preferred spelling for simple ADTs:

```scala
enum Status:
  case Active
  case Inactive
  case Pending(reason: String)
```

### Use case classes for structured data

Case classes provide structural equality, pattern matching, `copy`, and `toString` for free. Prefer them over regular classes for data-holding types. Fields should be `val` (immutable) by default.

```scala
// ❌ Regular class — no pattern matching, reference equality
class User(val id: Int, val name: String)

// ✅ Case class — decomposable, value equality
case class User(id: Int, name: String)

// ❌ Mutable case class fields defeat value semantics
case class Config(var host: String, var port: Int)
```

### Name fields with a case class; no `._1`

Flag every positional tuple accessor (`._1`, `._2`, ...). The reader has to look up what each position holds, and swapping two fields of the same type still compiles. Ask for a case class whose fields name the properties, and propose those names in the finding.

Flag the cause as well as the accessor: a method that returns a tuple, or a collection or field that stores tuples, should use a case class instead.

```scala
// ❌ What are _1 and _2?
def bestPlayer(scores: List[(String, Int)]): (String, Int) =
  scores.maxBy(_._2)

println(bestPlayer(scores)._1)

// ✅ Every property has a name
case class PlayerScore(player: String, points: Int)

def bestPlayer(scores: List[PlayerScore]): PlayerScore =
  scores.maxBy(_.points)

println(bestPlayer(scores).player)
```

Some standard library calls return pairs (`Map` entries, `zipWithIndex`, `partition`). Destructure those on the spot with meaningful names, and do not pass the tuple any further:

```scala
// ❌ Positional access to a Map entry
stock.filter(_._2 > 0).map(_._1)

// ✅ Names given where the pair appears
stock.collect { case (product, quantity) if quantity > 0 => product }
```

### Destructure in patterns; avoid `asInstanceOf`

Pattern matching can destructure directly — there is no reason to match a type, then cast.

```scala
// ❌ Type test then cast — verbose and unsafe
users.foreach { u =>
  if u.isInstanceOf[AdminUser] then
    val admin = u.asInstanceOf[AdminUser]
    admin.grantAccess()
}

// ✅ Destructure in the match
users.foreach {
  case admin: AdminUser => admin.grantAccess()
  case _                => ()
}
```

### Avoid catch-all `case _` in sealed matches

A `case _ =>` at the end of a match over a sealed type silently absorbs any new variant added later. Make every branch explicit and let the compiler tell you when the hierarchy changes.

```scala
// ❌ New Status variant silently falls through
status match
  case Status.Active  => run()
  case _              => ()  // catches Inactive AND any future variant

// ✅ Every case named
status match
  case Status.Active   => run()
  case Status.Inactive => ()
  case Status.Pending  => waitForApproval()
```

If you genuinely want a default, document why:

```scala
// ✅ Explicit default with a comment
status match
  case Status.Active => run()
  case _             => ()  // all non-active states are no-ops by design
```

### Use `@` binding when you need both the whole value and its parts

```scala
// ❌ Re-constructing the value is error-prone and wasteful
case Dog(name) => process(Dog(name, ???))

// ✅ Bind the whole match with @
case dog @ Dog(name) => process(dog)
```

### Summary

1. **`sealed` on every ADT base** — enables compiler exhaustiveness checks.
2. **`case class` for data** — structural equality and pattern matching for free; fields `val` by default.
3. **No `._1`, `._2`** — a case class names the properties; destructure standard library pairs on the spot.
4. **Destructure in patterns**, not with `isInstanceOf`/`asInstanceOf`.
5. **No `case _ =>`** in matches over sealed types unless explicitly documented.
6. **`@` binding** when you need both the whole value and a destructured part.

**References:**
- [Scala Documentation — Pattern Matching](https://docs.scala-lang.org/tour/pattern-matching.html)
- [Scala 3 — Enums](https://docs.scala-lang.org/scala3/reference/enums/enums.html)
- [Programming in Scala — Case Classes and Pattern Matching](https://www.artima.com/pins1ed/case-classes-and-pattern-matching.html)
- [Databricks Scala Style Guide — Pattern matching](https://github.com/databricks/scala-style-guide#pattern-matching)
