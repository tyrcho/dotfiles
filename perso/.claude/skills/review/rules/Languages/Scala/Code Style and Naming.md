## Code Style and Naming

> "Readability is a first-class feature."
> — *Scala Style Guide*

### Core Concept

Consistent naming and structural conventions let a reader infer meaning from syntax alone. Scala's official style guide establishes the baseline; Databricks and Twitter both converge on the same choices. Reviewers should flag deviations so the codebase stays uniform.

### Naming conventions

| Element | Convention | Example |
|---|---|---|
| Classes, traits, objects, enums | `PascalCase` | `UserService`, `HttpClient` |
| Methods, `val`, `var`, parameters | `camelCase` | `getUserCount`, `maxRetries` |
| Constants in companion objects | `UPPER_SNAKE_CASE` | `MAX_CONNECTIONS`, `DEFAULT_PORT` |
| Type parameters | Single uppercase letter or short `PascalCase` | `T`, `K`, `V`, `Elem` |
| Packages | Lowercase, no underscores | `com.example.services` |

```scala
// ❌ Mixed conventions
class userService  // should be UserService
val MAX_users = 100  // should be MAX_USERS or maxUsers (depending on context)
def Get_User_Count() = ...  // should be getUserCount

// ✅ Consistent
class UserService:
  val MaxRetries = 3  // companion object would use UPPER_SNAKE_CASE
  def getUserCount(): Int = ...
```

### Line length: 100 characters

Keep lines under 100 characters. Longer lines require horizontal scrolling in side-by-side diff views and mobile code review tools.

```scala
// ❌ Too long
def process(userIds: List[Int], filter: String, timeout: Duration): Future[List[Result]] = userIds.map(id => fetchUser(id)).filter(_.status == filter).map(_.toResult).timeout(timeout)

// ✅ Broken at meaningful points
def process(
    userIds: List[Int],
    filter: String,
    timeout: Duration,
)(using ExecutionContext): Future[List[Result]] =
  userIds
    .map(fetchUser)
    .filter(_.status == filter)
    .map(_.toResult)
    .timeout(timeout)
```

### Method length: ≤ 30 lines

A method that exceeds 30 lines is typically doing more than one thing. Extract the distinct concerns into named private methods.

```scala
// ❌ 60-line createUser method: validates, persists, sends email, logs
def createUser(data: UserData): Future[UserId] = {
  // 60 lines of mixed concerns
}

// ✅ Each step named and independently testable
def createUser(data: UserData)(using ExecutionContext): Future[UserId] =
  for
    validated <- validateUser(data).toFuture
    id        <- persistUser(validated)
    _         <- sendWelcomeEmail(id)
  yield id

private def validateUser(data: UserData): Either[ValidationError, ValidUser] = ...
private def persistUser(user: ValidUser)(using ExecutionContext): Future[UserId] = ...
private def sendWelcomeEmail(id: UserId)(using ExecutionContext): Future[Unit] = ...
```

### Import ordering

Group imports in this order, separated by blank lines, alphabetized within each group:

1. `java.*` / `javax.*`
2. `scala.*`
3. Third-party libraries
4. Project-internal packages

```scala
// ✅
import java.io.File
import java.time.Instant

import scala.concurrent.{ExecutionContext, Future}
import scala.util.Try

import cats.effect.IO
import org.slf4j.LoggerFactory

import com.example.config.AppConfig
import com.example.services.UserService
```

Wildcard imports (`_`) are acceptable only when importing 6+ entities from a single package. Never use wildcards to pull in implicits or givens — always import them by name.

### Summary

1. **PascalCase** for types; **camelCase** for methods and vals; **UPPER_SNAKE_CASE** for constants.
2. **100-character line limit** — break parameter lists and chains at natural points.
3. **≤ 30 lines per method** — extract named private helpers for distinct concerns.
4. **Ordered imports**: java → scala → third-party → project, blank-line-separated, alphabetized within groups.
5. **No wildcard imports for implicits/givens** — import by name so intent is visible.

**References:**
- [Scala Style Guide](https://docs.scala-lang.org/style/)
- [Databricks Scala Style Guide — Naming Conventions](https://github.com/databricks/scala-style-guide#naming-convention)
- [Twitter Effective Scala — Formatting](https://twitter.github.io/effectivescala/#Formatting)
