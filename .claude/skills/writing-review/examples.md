Bad and good examples for each check. The four themes and their main examples are Michel's (2026-12-17, in the vault note `notes/Agent Setup/Writing Review Patterns.md`). The other examples are sentences an agent wrote and the version Michel kept after editing them by hand, in the notes vault, in the description of experimental PR 16598 and in Jira epics.

## T1 Reader and context

- **Bad:** a note with no reader line, that uses "OCI", "Dataproc" and "S3A" with no definition.
- **Good:** *Readers: AWS and GCP team leads.* at the top, then *OCI (Oracle Cloud Infrastructure)*, *Dataproc (Google's managed Spark and Hadoop service)*, or a link on the term.
- **Bad:** Each tab follows the layout Michel set in the GCP tab of the first skill run: the team title, ...
- **Good:** Each tab follows a new layout: the team title, ...
- **Bad:** Used by `daily-brief`. Both tasks sweep Gmail the same way; this file holds the shared method.
- **Good:** Used by `daily-brief`. This file holds the shared Gmail sweep method.
- **Bad:** The rules for how Pages and Incidents weigh on the overall State are left for later.
- **Good:** The rules for how Pages and Incidents weigh on the overall color code are left for later.
- **Bad (Jira epic):** sibling epics named "B1", "C3".
- **Good:** the sibling epic's full title, or its Jira link.

## T2 Visible structure

- **Bad** (morning brief): one bullet holds two leaks, a blocker and an action:
  > **Two credential leaks, both security items.** In AWS, sev-5 incident 64959: CloudFormation setup URLs carry plaintext Datadog credentials, and about 9 other CloudFormation/OCI flows share the pattern. Remediation is in progress, and the proposed closure is that every flow is fixed or upper management formally accepts the risk (...). In GCP, the resource-data scrubber has no case for Dataproc clusters, so one customer's S3A access and secret keys were stored unredacted. The monitor recovered at 01:44 UTC; next steps are to purge the keys and have the customer rotate them (...). Make sure both have an owner before the holiday freeze. Related: CLOUDS-9176 (...) is blocked on its approver, Joaquin Rios, who is out until next year; Dylan Burati is still chasing him, so name another approver (...).
- **Good:** the action first, one sub-bullet per topic:
  > **Two credential leaks, both security items.** Make sure both have an owner before the holiday freeze.
  > - **AWS:** CloudFormation setup URLs carry plaintext Datadog credentials (sev-5 incident 64959). About 9 other CloudFormation and OCI flows share the pattern. ...
  > - **AWS, related:** CLOUDS-9176 fixes unsafe logging in the `aws_organizations` template. Its approver, Joaquin Rios, is out until next year. Name another approver.
  > - **GCP:** the scrubber has no case for Dataproc clusters. So it stored one customer's S3A keys unredacted. ...
- **Bad:** SKILL.md lists the sections each cloud gets (Metric Latency for GCP, AWS, Azure and Alicloud; Cloud Streams Latency for AWS and OCI), so no tab shows the retired Crawler On-Time % or Harbinger % Overdue.
- **Good:** No tab shows the retired Crawler On-Time % or Harbinger % Overdue.

## T3 Evidence linked on the words

- **Bad:** about 9 other CloudFormation/OCI flows share the pattern ([#aws-ints-ops](...) [message](...), [#incident-64959](...) [thread](...))
- **Good:** about 9 other CloudFormation and OCI flows [share the pattern](...)
- **Bad (Jira epic, AZINTS-4720):** a parenthetical mention like "(Liftr wiki page, 2026-08-12)".
- **Good:** a link on the words that make the claim. Sources as bare links, without dates or authors.
- **Bad:** [2026-11-16 CLOBS Operational Report (skill run 17)](...)
- **Good:** [2026-11-16 CLOBS Operational Report](...)
- **Bad (Jira epic, AWSINTS-4424):** a dependency both linked and written again in the Dependencies text.
- **Good:** the link only.

## T4 Full sentences

- **Bad** (bookmarks reorganisation): **597 bookmarks** in about 80 folders. PARA is already the top level (Projects, Areas, Resources, Archive) plus 5 loose items on the bar.
- **Good:** You currently have **597 bookmarks** in about 80 folders. PARA (Projects, Areas, Resources, Archive) is already the top level. There is also 5 loose items on the bar.
- **Bad:** Use whichever resolved to full names for `meeting_host`/`participants`.
- **Good:** Use whichever of the two lookups (email or display name) resolved to full names for `meeting_host`/`participants`.
- **Bad:** `NO MATCH` (exit 1): new attendee, go to item 3.
- **Good:** `NO MATCH` (exit 1): new attendee, see *New attendee* below.
- **Bad:** the day this brief is *for*, even though it's generated the night before
- **Good:** the day this brief is *for*, even though it's generated at ~03:00 that morning

## B Backstory tail

- **Bad:** Every link, datacenter group and wording rule is code, so two runs on the same data give the same tab, and a wrong value is fixed in the JSON, not in the doc.
- **Good:** Every link, datacenter group and wording rule is code, so two runs on the same data give the same tab.
- **Bad:** Sarah Waldner named Director of Product Management ... This is the Director-hire outcome Matt Boyle's 1:1s have been tracking since mid-August.
- **Good:** (last sentence removed)
- **Kept by Michel** (a short reason that helps the next reader): Already linked → skip, this note was already composed with (or later backfilled from) this transcript.

## W Word rules

- **Bad:** meetings with no content yet simply have no file until a later run
- **Good:** meetings with no content yet have no file until a later run
