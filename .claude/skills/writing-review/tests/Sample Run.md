Result of one review of the three samples by a fresh agent that read only `SKILL.md` and `examples.md` (2026-12-17, Sonnet, after the skill was rebuilt on Michel's four themes). The expected findings are in `expected/`.

## Score

| Sample | Expected | Caught | Missed | Flagged but not expected |
|---|---|---|---|---|
| Morning Brief | 4 | 4 | 0 | 0 |
| PR Description | 7 | 7 | 0 | 0 |
| Vault Note | 3 | 3 | 0 | 0 |

It left "Hari and Kat agree on the rollback plan" alone, as expected. Rewrites use `<placeholder>` for facts the text does not give (Liftr, RBP, missing links). One label is debatable: it tagged the `render_tab.py` line B, where the reason ("keep one place for links") is a short one the skill allows.

Two reports came back for this run. The second also caught all 14, but over-applied T3 (it asked for a link on the reused link builder in a PR) and T1 (it asked to define IAM). `SKILL.md` now says files and functions in a PR need no link. The first report is below.

## Output

### Morning Brief.md

**L5 · T1 Reader and context, T2 Visible structure, T3 Evidence**
> The ARM throttling on the Liftr path came back overnight, about 40 tenants hit it, and the fix in [AZINTS-4801](...) (retry with backoff, owner Raphael, due Dec 19, In Review) is still waiting for review ([#azure-ints-ops](...) [thread](...)). Ask Raphael for an ETA.
ARM and Liftr are not defined. Three facts in one sentence, the action at the end, owner/due/status copied from the ticket, and the link carried by added words.
→ **Azure quota alerts.** Ask Raphael for an ETA on the fix.
> - ARM (Azure Resource Manager) throttling on the Liftr path (<definition of Liftr>) [came back overnight](...); about 40 tenants hit it.
> - The fix, [retry with backoff](https://datadoghq.atlassian.net/browse/AZINTS-4801), is still waiting for review.

**L6 · T3 Evidence**
> **GCP crawler lag.** Back to normal since 06:10 UTC.
No source for the recovery time.
→ **GCP crawler lag.** The lag [is back to normal](<link>) since 06:10 UTC.

**L7 · T3 Evidence, T4 Full sentences**
> 3 new support escalations, 2 for AWS.
Fragment, and no link.
→ [3 new support escalations](<link>) came in, 2 of them for AWS.

**L8 · T3 Evidence**
> The OKR review with leaders moved to January, per Kat.
"per Kat" carries the source in added words with no link.
→ The OKR review with leaders [moved to January](<link to Kat's message>).

4 flagged (T1: 1, T2: 1, T3: 4, T4: 1)

### PR Description.md

**L1 · T1 Reader and context**
> (no reader line)
→ Add at the top: *Readers: <team or reviewers>.*

**L6 · T1 Reader and context**
> Each cloud tab follows the format we agreed on in the second run, with the cost line under the incidents.
"the format we agreed on in the second run" only makes sense in the session that wrote it.
→ Each cloud tab shows the cost line under the incidents.

**L6 · T2 Visible structure, W Word rules**
> The check compares the last 7 days against the 4 weeks before, flags a rise above 10% in yellow and above 20% in red, and links the cost widget (filtered by team, on the period) so a reader can check the number — this replaces the old biweekly line.
Four facts in one sentence, with a parenthesis and an em-dash.
→ The check compares the last 7 days against the 4 weeks before. A rise above 10% shows in yellow, above 20% in red. The [cost widget](<link>), filtered by team and period, shows the number.

**L6 · T4 Full sentences, T1 Reader and context**
> It also handles OCI.
"It" could be the check, the widget or the tab. OCI is not spelled out.
→ The check also covers OCI (Oracle Cloud Infrastructure).

**L6 · T1 Reader and context**
> Run 14 confirmed all 5 tabs render correctly, with no access to the previous docs.
A note on what the session verified.
→ (remove)

**L9 · W Word rules, B Backstory tail**
> `render_tab.py`: adds the cost line. We simply reuse the existing widget link builder in order to keep one place for links.
"simply", "in order to".
→ `render_tab.py`: adds the cost line, reusing the existing widget link builder so all links are built in one place.

**L10 · B Backstory tail**
> `costs.py`: new, computes the two windows. This was needed because the old helper silently dropped the last day, which we found when the AWS numbers looked off on Tuesday.
The story of how the bug was found.
→ `costs.py`: new, computes the two windows. The old helper dropped the last day.

7 flagged (T1: 4, T2: 1, T4: 1, W: 2, B: 2)

### Vault Note.md

**L1 · T1 Reader and context**
> (no reader line)
→ Add at the top: *Readers: <AWS team, manager>.*

**L3 · T2 Visible structure, T3 Evidence**
> 41 of 57 crawlers are migrated, 9 are in review and 7 are blocked on the IAM change, which is tracked in AWSINTS-4512 (owner: Hari, due 2027-01-15, status In Progress).
Several clauses in one sentence; the ticket is not linked; owner, due date and status are copied from it.
→ 41 of 57 crawlers are migrated and 9 are in review. 7 are [blocked on the IAM change](https://datadoghq.atlassian.net/browse/AWSINTS-4512).

**L5 · T1 Reader and context, T4 Full sentences**
> The blocked ones depend on the RBP flag. Once it ships, they can move.
RBP is not spelled out. "it" could be the flag or the IAM change.
→ The 7 blocked crawlers depend on the RBP (<definition>) flag. Once the flag ships, they can move.

3 flagged (T1: 2, T2: 1, T3: 1, T4: 1)
