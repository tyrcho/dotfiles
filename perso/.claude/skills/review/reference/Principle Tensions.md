# Principle Tensions

Principles disagree. The table records the calls we've already made so reviewers don't have to re-derive them every time.

| Tension | Resolution |
|---------|------------|
| **DRY vs. Coupling** | Duplication is cheaper than wrong abstraction. Wait for Rule of Three. If abstracting requires parameters/conditionals to handle differences, keep separate. |
| **YAGNI vs. Extensibility** | Build for today, but keep code malleable. Don't add extension points; ensure code is easy to modify when needed. |
| **KISS vs. DRY** | Three lines of obvious code beats one line of clever abstraction. Optimize for reader comprehension. |
| **Fail-Fast vs. Resilience** | Fail fast for bugs (programmer errors). Retry/degrade for operational failures (network, disk). |
| **Encapsulation vs. Testing** | Prefer testing through public interface. If you need to test internals, the design may need work. |
| **Postel's Law vs. Fail-Fast** | Be liberal on input *format* (accept trailing whitespace), but strict on *required data* (reject missing fields). |
| **Small Functions vs. Cognitive Load** | Too many tiny functions forces readers to jump around. Balance: functions should do one thing, but that "thing" can be substantial. |
| **DRY vs. Decoupling** | Shared code creates coupling. Sometimes copy-paste is correct for independence. |
