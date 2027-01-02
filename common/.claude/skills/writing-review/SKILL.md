---
name: writing-review
description: Review AI-written text in English (a Markdown note, a doc, a README, a PR description, an issue, a report) against Michel's four writing themes (reader and context, visible structure, linked evidence, full sentences) and for compressed wording, and flag each sentence or bullet he would rewrite, with the reason and a proposed rewrite. Use when asked to "review the writing of X", "check the style", "is this readable", and run it yourself on your own long English text before you publish it. For a text in French, use writing-review-fr.
allowed-tools: Bash, Read
---

## When to run

- **On demand:** "review the writing of <file / PR / doc>". Report the findings, change nothing unless asked.
- **Before publishing:** after you draft a PR description, a note, a doc, an issue or a report of more than about 10 lines, review your own draft, apply the rewrites, then publish. Do not show the review unless asked.
- **Michel's own text:** flag what you find, but when he edits a text by hand, keep his wording and style. Never rewrite his edits back.

## How to run

1. Get the text: a file path, `gh api repos/<owner>/<repo>/pulls/<n> --jq .body`, or your own draft. Skip code blocks, data tables, YAML front matter and quotes from other people.
2. Find the reader line (T1). If there is none, the first finding is to add one. Judge every other check against that reader.
3. Run the word check, which reports the mechanical rules with line numbers:
   ```
   ~/.claude/skills/writing-review/scripts/word_check.py FILE   # or - for stdin
   ```
   When the skill is not installed in `~/.claude`, use the same script from the dotfiles clone.
4. Read the text as that reader, who did not see the session that wrote it. Apply the checks below. Bad and good examples for each are in [examples.md](examples.md): read it before the first review in a session.
5. Report only what you would rewrite. One block per sentence or bullet, even with several findings. When a rewrite needs a fact the text does not give (what an acronym means, which link backs a claim), write a `<placeholder>`: never guess. A rewrite may be longer than the original: never drop a linking word to save space.

## Checks

### T1 Reader and context

The text names its expected readers near the top: players, contributors, friends, future maintainers, AI agents. Then flag:
- an acronym not spelled out at its first use;
- a system, technology, internal tool or invented label with no short definition and no link at its first use, unless the named reader knows it;
- anything only the writing session explains: run numbers, draft codes (B1, C3), "both tasks", "the layout we agreed on", notes on what you verified.

### T2 Visible structure

The layout shows how the information is organized. Flag:
- a bullet or paragraph that holds two or more separate topics: split it into lines or sub-bullets;
- a sentence with several clauses (three or more commas, a semicolon, nested parentheses, "so ... which ..."): split it, or cut its minor part;
- an action for the reader buried in the middle of a paragraph: put it first or on its own line.

### T3 Evidence linked on the words

Every claim drawn from a message, issue, web page, query or dashboard links its source. Flag:
- a claim with no link to its source;
- words added only to carry links: "([issue] [comment])", "(see thread)", "(source: ...)". Move the link onto the words that make the claim;
- a copy of what the link already shows (date, owner, status of an issue).

Files and functions in a PR description need no link: the diff shows them.

### T4 Full sentences

Each sentence has a subject, a verb and a complement. Flag:
- a verbless line or fragment that states facts ("**597 bookmarks** in about 80 folders.");
- "it", "this", "they", "whichever", "item 3", "the night before" where the reader could hesitate. Name the thing.

Headings, labels before a colon and table cells are not sentences.

### C Compressed wording

Recent AI models pack too much into few words, which makes a text [hard to understand](https://arxiv.org/html/2610.29162v1). Look for each pattern in turn. Flag:
- **Stacked nouns:** three or more nouns in a row ("user session cache policy"). Bring back the prepositions. Count an established term ("pull request") as one noun.
- **Dropped linking word:** "that" or "which" left out where the reader could misread the sentence ("the file the script reads"). Put it back.
- **Noun used as a verb:** "calendar it", "footnote the limit". Use the usual verb. Keep the common ones ("email", "test", "merge").
- **Thing that acts like a person:** "the config wants a path", "the function swallows the error". Say what the reader must do, or what happens. Keep the ordinary verbs of software ("reads", "returns", "shows").
- **Related words too far apart:** a long insert between the subject and its verb, or between the verb and its object. Bring them together, or split the sentence.
- **Unusual word pair:** two words that people rarely put together ("reader-patience budget"). Use the common phrase.

Headings, labels and table cells may stay short.

### B Backstory tail

A rule or fact followed by the story of how it was found ("confirmed live on...", "we found this when..."). Keep the rule, cut the story. A short reason that helps the next reader stays.

### W Word rules

Anything `word_check.py` reports: em-dash, "real/honest/genuine", intensifiers (simply, just, very), e.g./i.e./etc., corporate words (leverage, utilize, align, streamline, seamless, delve). The full list is in `~/.claude/rules/writing-style.md`. "Agree" is the plain word the rules ask for: never flag it.

## Output

One block per flagged sentence or bullet, in text order:

```
**L12 · T2 Visible structure, T3 Evidence**
> The importer has no case for split cards, so 12 decks lost a card ([issue](...) [comment](...)).
Two facts in one sentence; the link sits on added words.
→ The importer has no case for split cards. So [12 decks lost a card](...).
```

End with one line: `N flagged (T1: a, T2: b, T3: c, T4: d, C: e, B: f, W: g)`, or `Nothing flagged.`

## Tests

`tests/samples/` holds AI-written texts; `tests/expected/` lists what each must have flagged. `make -C ~/.claude/skills/writing-review test` checks the word check against its approved output. The word check also serves `writing-review-fr`, with `--lang fr`: after a change to the script, run both tests.
