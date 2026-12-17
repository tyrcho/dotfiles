---
name: writing-review
description: Review AI-written text (a Markdown note, a doc, a PR description, a Jira epic, a Slack draft) against Michel's writing style and flag each sentence he would rewrite, with the reason and a proposed rewrite. Use when asked to "review the writing of X", "check the style", "is this readable", and run it yourself on your own long text before you publish it (PR description, vault note, doc, epic).
allowed-tools: Bash, Read
---

## When to run

- **On demand:** "review the writing of <file / PR / doc>". Report the findings, change nothing unless asked.
- **Before publishing:** after you draft a PR description, a vault note, a doc or an epic of more than about 10 lines, run this review on your own draft, apply the rewrites, then publish. Do not show the review unless asked.

## How to run

1. Get the text: a file path, `gh pr view <n> --json body --jq .body`, or your own draft. Skip code blocks, tables of data, YAML front matter and quoted text written by someone else.
2. Run the word check. It catches the mechanical rules (em-dash, banned and wordy words) with line numbers:
   ```
   ~/.claude/skills/writing-review/scripts/word_check.py FILE   # or - for stdin
   ```
3. Read the text once as a reader who did not see the session that wrote it. For each sentence, apply the checks below. The bad and good examples for each check are in [examples.md](examples.md): read it before the first review in a session.
4. Report only sentences you would rewrite. Several findings on one sentence give one rewrite. When a rewrite needs a fact the text does not give (what an acronym means, which other task), write a `<placeholder>`: never guess.

## Checks

| ID | Flag a sentence that... |
|---|---|
| **S1 Session leak** | needs the session to make sense: draft codes (B1, C3), run numbers, "the layout Michel set", "both tasks", "as above in this run", notes on why you wrote it or what you verified. |
| **S2 Backstory tail** | ends with a rationale, incident story or "confirmed live" aside after the rule or fact is already stated. Keep the rule, cut the tail. |
| **S3 Duplicate** | repeats a point made elsewhere in the text, or copies what a link already shows (dates, owner, status of a linked ticket). |
| **S4 Vague referent** | uses "it", "this", "they", "whichever", "the above", "item 3", "the night before" where the reader cannot tell what it points to, for example a sentence that starts with "It" after a sentence naming several things. Name the thing. |
| **S5 Unexplained term** | uses an internal name, acronym, code or invented label (a task name, a framework phrase, a field name) the reader of this text may not know, with no link or short gloss. |
| **S6 Packed sentence** | holds more than one idea: over about 30 words, three or more commas, a parenthesis plus a semicolon, or a "so ... which ..." chain. Split it or drop the minor part. |
| **S7 Open question left in** | ends a finished note or description with a question or an "X or Y?" list the text never answers. Turn it into the decision, or move it to an explicit open questions list. |
| **S8 Over-precise detail** | gives exact counts, dates or feature lists in a summary for leaders where a plain statement carries the point ("52 of 62 services" for "most services"). |
| **W Word rules** | anything `word_check.py` reports: em-dash, "real/honest/genuine", intensifiers (simply, just, very), e.g./i.e./etc., corporate words (leverage, utilize, align, streamline, seamless, delve). The full list is in `~/.claude/rules/writing-style.md`. "Agree" is the plain word the rules ask for: never flag it. |

Do not flag: terse fragments in Michel's own notes, technical names inside backticks, sentences that are long only because they hold a link.

## Output

One block per flagged sentence, in text order:

```
**L12 · S4 Vague referent, S6 Packed sentence**
> Use whichever resolved to full names for the host, consistent with the other task's convention.
Which lookup? "the other task" needs the session.
→ Use the lookup (email or display name) that returned full names for the host, as `meeting-notes` does.
```

End with one line: `N sentences flagged (S1: a, S2: b, ...)`, or `No sentence flagged.`

## Tests

`tests/samples/` holds AI-written texts with the sentences that must be flagged in `tests/expected/`. `tests/Sample Run.md` is the result of one review of these samples. Run `make -C ~/.claude/skills/writing-review test` to check the word check against its approved output.
