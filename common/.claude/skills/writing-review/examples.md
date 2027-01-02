Bad and good examples for each check.

## T1 Reader and context

- **Bad:** a note with no reader line, that uses "EDH", "RCQ" and "Forge" with no definition.
- **Good:** *Readers: friends who are new to Commander.* at the top, then *RCQ (Regional Championship Qualifier)*, *Forge (an open-source Magic rules engine)*, or a link on the term.
- **Bad:** Each page follows the layout we agreed on in the second session: the title, ...
- **Good:** Each page follows the same layout: the title, ...
- **Bad:** Used by `import-decks`. Both tasks read the list the same way; this file holds the shared method.
- **Good:** Used by `import-decks`. This file holds the shared method to read a deck list.
- **Bad:** issues named "B1", "C3".
- **Good:** the issue's full title, or its link.

## T2 Visible structure

- **Bad:** one bullet holds two bugs, a blocker and an action:
  > **Two import bugs.** On the site, split cards have no case in the importer, so 12 decks lost a card, and the fix is in review. On the phone, the file picker refuses `.dck` files; the next step is to accept every extension. Choose which one ships first. Related: the export fix is blocked on the new file format.
- **Good:** the action first, one sub-bullet per topic:
  > **Two import bugs.** Choose which one ships first.
  > - **Site:** the importer has no case for split cards. So 12 decks lost a card. The fix is in review.
  > - **Phone:** the file picker refuses `.dck` files. The next step is to accept every extension.
  > - **Related:** the export fix waits for the new file format.
- **Bad:** The README lists the sections each format gets (Ban list for Modern, Pioneer and Legacy; Brackets for Commander), so no page shows the retired Points or Tiers.
- **Good:** No page shows the retired Points or Tiers.

## T3 Evidence linked on the words

- **Bad:** about 9 other formats share the bug ([issue](...) [comment](...), [log](...))
- **Good:** about 9 other formats [share the bug](...)
- **Bad:** a parenthetical mention like "(rules page, 2026-08-12)".
- **Good:** a link on the words that make the claim. Sources as bare links, without dates or authors.
- **Bad:** [Win rates per deck (simulation run 17)](...)
- **Good:** [Win rates per deck](...)

## T4 Full sentences

- **Bad:** **597 bookmarks** in about 80 folders. Plus 5 loose items on the bar.
- **Good:** You currently have **597 bookmarks** in about 80 folders. There are also 5 loose items on the bar.
- **Bad:** Use whichever resolved to a full name.
- **Good:** Use whichever of the two lookups (email or display name) resolved to a full name.
- **Bad:** `NO MATCH` (exit 1): new card, go to item 3.
- **Good:** `NO MATCH` (exit 1): the card is new, see *New card* below.

## C Compressed wording

- **Bad:** Change the user session cache policy.
- **Good:** Change the policy for caching user sessions.
- **Bad:** The deck the script reads first sets the format.
- **Good:** The deck that the script reads first sets the format.
- **Bad:** Calendar the release and footnote the limit.
- **Good:** Put the release in the calendar and explain the limit in a footnote.
- **Bad:** The config wants a path.
- **Good:** You must set a path in the config.
- **Bad:** `load_deck` swallows the error.
- **Good:** `load_deck` catches the error and does not report it.
- **Bad:** The importer, when a deck holds split cards and the file comes from the phone, stops.
- **Good:** The importer stops when a deck holds split cards and the file comes from the phone.
- **Bad:** Long pages exceed the reader-patience budget.
- **Good:** Readers give up on long pages.
- **Keep:** You need a pull request review. ("Pull request" counts as one noun.)

## B Backstory tail

- **Bad:** Every link and wording rule is code, so two runs on the same data give the same page, and we found this when a wrong value came back twice.
- **Good:** Every link and wording rule is code, so two runs on the same data give the same page.
- **Keep** (a short reason that helps the next reader): Already linked → skip, an earlier run handled this note.

## W Word rules

- **Bad:** decks with no games yet simply have no file until a later run
- **Good:** decks with no games yet have no file until a later run
