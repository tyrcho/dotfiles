Result of one review of the three samples by a fresh agent that read only `SKILL.md` and `examples.md` (2026-12-17, Sonnet). The expected findings are in `expected/`.

## Score

| Sample | Expected | Caught | Missed | Flagged but not expected |
|---|---|---|---|---|
| PR Description | 7 | 7 | 0 | 0 |
| Vault Note | 3 | 3 | 0 | 0 |
| Routine Doc | 3 | 3 | 0 | 0 |

A first run, before two fixes to `SKILL.md`, caught 12 of 13. It missed "It also handles OCI." (S4) and flagged "Hari and Kat agree on the rollback plan" as corporate wording. S4 now names the case "It after a sentence naming several things", and the word rule says "agree" is the plain word. That first run also made up a decision in a rewrite ("The threshold is global"), so `SKILL.md` now asks for a `<placeholder>` when a fact is missing.

Still imperfect in this run: it split the last Routine Doc sentence into two blocks (the skill asks for one rewrite per sentence), and it added S8 to the "Run 14" sentence.

## Output

### PR Description.md

**L6 · S1 Session leak**
> Each cloud tab follows the format we agreed on in the second run, with the cost line under the incidents.
Needs the session ("agreed on in the second run").
→ Each cloud tab shows the cost line under the incidents.

**L6 · S6 Packed sentence, W Word rules (em-dash)**
> The check compares the last 7 days against the 4 weeks before, flags a rise above 10% in yellow and above 20% in red, and links the cost widget (filtered by team, on the period) so a reader can check the number — this replaces the old biweekly line.
Holds four ideas, has an em-dash and a parenthesis. The "replaces the old biweekly line" part repeats the first sentence.
→ The check compares the last 7 days against the 4 weeks before. A rise above 10% shows yellow, above 20% red. A link to the cost widget, filtered by team, lets the reader check the number.

**L6 · S4 Vague referent**
> It also handles OCI.
"It" follows a sentence naming several things (check, widget, line).
→ The check also covers OCI.

**L6 · S1 Session leak, S8 Over-precise detail**
> Run 14 confirmed all 5 tabs render correctly, with no access to the previous docs.
Run number and a note on what was verified.
→ (remove)

**L9 · W Word rules (simply, in order to), S2 Backstory tail**
> `render_tab.py`: adds the cost line. We simply reuse the existing widget link builder in order to keep one place for links.
→ `render_tab.py`: adds the cost line, reusing the existing widget link builder.

**L10 · S2 Backstory tail**
> `costs.py`: new, computes the two windows. This was needed because the old helper silently dropped the last day, which we found when the AWS numbers looked off on Tuesday.
Incident story after the fact is stated.
→ `costs.py`: new, computes the two windows. The old helper dropped the last day.

**L12 · S7 Open question left in**
> Open question: should the threshold be per team?
Already labeled an open question, but it ends the description with no decision or list. Keep it only if it is a real open item; otherwise state the decision.
→ Threshold: global for now (per team later if needed). Or move to an explicit "Open questions" section.

7 sentences flagged (S1: 2, S2: 2, S4: 1, S6: 1, S7: 1, S8: 1, W: 2)

### Vault Note.md

**L3 · S8 Over-precise detail, S6 Packed sentence, S3 Duplicate**
> 41 of 57 crawlers are migrated, 9 are in review and 7 are blocked on the IAM change, which is tracked in AWSINTS-4512 (owner: Hari, due 2027-01-15, status In Progress).
Exact counts, and owner, due date and status copy what the linked ticket already shows. Over 30 words with a parenthesis and a "which" chain.
→ Most crawlers are migrated, a few are in review, and 7 are blocked on the IAM change ([AWSINTS-4512](link)).

**L5 · S5 Unexplained term**
> The blocked ones depend on the RBP flag.
"RBP flag" is an internal name with no gloss or link.
→ The blocked ones depend on the <full name> flag (link or short gloss).

**L9 · S3 Duplicate**
> As noted above, 7 crawlers are blocked on the IAM change.
Repeats L3.
→ (remove)

3 sentences flagged (S3: 2, S5: 1, S6: 1, S8: 1)

### Routine Doc.md

**L3 · S4 Vague referent**
> If it returns `NO MATCH`, go to step 4.
"it" is ambiguous after the lookup/email, and "step 4" does not exist in this short doc.
→ If the lookup returns `NO MATCH` (new attendee), see *New attendee* below.

**L5 · S4 Vague referent**
> Use whichever returned a full name for the `participants` field.
Which lookups? "whichever" has no referent.
→ Use whichever lookup (email or display name) returned a full name for the `participants` field.

**L5 · S1 Session leak**
> Both routines resolve names the same way; this file holds the shared method, ...
"Both routines" needs the session; name them (for example `daily-brief` and the other routine).
→ Used by `daily-brief` and `<other routine>`. This file holds the shared name lookup method.

**L5 · S2 Backstory tail, S1 Session leak**
> ..., which was split out after the daily-brief run of 2026-11-03 showed duplicated people pages.
Incident story and run date after the fact is stated.
→ (remove)

4 sentences flagged (S1: 2, S2: 1, S4: 2)
