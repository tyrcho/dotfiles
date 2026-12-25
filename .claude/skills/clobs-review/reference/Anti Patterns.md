# Anti-Patterns Quick Reference

Recurring smells named so they're easier to flag in review.

| Anti-Pattern | Symptoms | Violates |
|--------------|----------|----------|
| **God Class** | 500+ lines, "Manager"/"Handler" suffix, does everything | SRP, Modularity |
| **Feature Envy** | Method uses another class's data more than its own | Encapsulation |
| **Shotgun Surgery** | One change requires edits in 10+ files | Separation of Concerns |
| **Primitive Obsession** | Passing `(str, str, int)` instead of `User` object | Encapsulation |
| **Data Clumps** | Same 3-4 params always passed together | Encapsulation |
| **Long Method** | Function > 50 lines, multiple levels of abstraction | Small Functions |
| **Speculative Generality** | Unused interfaces, "for future use" code | YAGNI |
| **Dead Code** | Unreachable code, unused functions | YAGNI, Boy Scout |
| **Magic Numbers** | `if x > 86400` instead of `SECONDS_PER_DAY` | Self-Documenting |
| **Inappropriate Intimacy** | Class accesses another's private details | Encapsulation, LoD |
| **Message Chains** | `a.getB().getC().getD()` | Law of Demeter |
| **Middle Man** | Class delegates everything, adds no value | KISS |
| **Refused Bequest** | Subclass doesn't use inherited methods | Liskov, Composition |
| **Comments as Deodorant** | Comments explaining bad code instead of fixing it | Self-Documenting |
| **Cargo Cult** | Patterns used without understanding why | KISS, YAGNI |
