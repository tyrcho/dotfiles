Each example is a sentence an agent wrote and the version Michel kept after editing it by hand. Sources: his "vault backup" edits in `michel-daviot-notes`, his edit of the PR 16598 description in `ddoghq-sandbox/experimental` (2026-11-20), and his feedback memories on Jira epics.

## S1 Session leak

- **Bad:** Each tab follows the layout Michel set in the GCP tab of the first skill run: the team title, ... (from Michel's later edit of that tab), ...
- **Good:** Each tab follows a new layout: the team title, ...
- **Bad:** Real-data run for review, one subagent per cloud with no access to earlier report docs: [2026-11-16 CLOBS Operational Report (skill run 17)](...). All 5 tabs have the title style, the author chip, ...
- **Good:** Real-data run for review, one subagent per cloud: [2026-11-16 CLOBS Operational Report](...).
- **Bad:** Used by `daily-brief`. Both tasks sweep Gmail the same way; this file holds the shared method.
- **Good:** Used by `daily-brief`. This file holds the shared Gmail sweep method.
- **Bad (Jira epic):** sibling epics as "B1", "No team outside CLOBS is named by the draft".
- **Good:** the sibling epic's full title, or its Jira link.

## S2 Backstory tail

- **Bad:** Every link, datacenter group and wording rule is code, so two runs on the same data give the same tab, and a wrong value is fixed in the JSON, not in the doc.
- **Good:** Every link, datacenter group and wording rule is code, so two runs on the same data give the same tab.
- **Bad:** Sarah Waldner named Director of Product Management ... This is the Director-hire outcome Matt Boyle's 1:1s have been tracking since mid-August.
- **Good:** (last sentence removed)
- **Bad:** a rule in `run-scheduled-claude-task.md`, followed by "`claude` itself then failed to authenticate ... Do not add `set -u` back around the rc-sourcing block."
- **Good:** the rule alone.

## S3 Duplicate

- **Bad (Jira epic):** a dependency listed both as a Jira link and again in the Dependencies text; Sources entries with the date and author of the linked page.
- **Good:** the Jira link only; Sources as bare links.
- **Bad (Jira epic):** the same problem told in Problem and again in Design Today.
- **Good:** told once.

## S4 Vague referent

- **Bad:** Use whichever resolved to full names for `meeting_host`/`participants`.
- **Good:** Use whichever of the two lookups (email or display name) resolved to full names for `meeting_host`/`participants`.
- **Bad:** `NO MATCH` (exit 1): new attendee, go to item 3.
- **Good:** `NO MATCH` (exit 1): new attendee, see *New attendee* below.
- **Bad:** the day this brief is *for*, even though it's generated the night before
- **Good:** the day this brief is *for*, even though it's generated at ~03:00 that morning
- **Bad:** (the `grep -rl` above undercounts: each note carries the path twice)
- **Good:** (`grep -rlZ` lists files, not occurrences: each note carries the path twice)

## S5 Unexplained term

- **Bad:** The rules for how Pages and Incidents weigh on the overall State are left for later.
- **Good:** The rules for how Pages and Incidents weigh on the overall color code are left for later.
- **Bad:** Ivan to sync with him on the Log4R/LFO work while Hari is on PTO.
- **Good:** Ivan to sync with him on the LFO work while Hari is on PTO.
- **Bad:** **Don't** use it for a task that must notice new data appearing throughout the day (e.g. `process-transcripts`: new meeting transcripts can land any time, so it keeps checking every fire regardless of an earlier success).
- **Good:** **Don't** use it for a task that must notice new data appearing throughout the day (e.g. a task watching for new meeting transcripts, which can land any time).

## S6 Packed sentence

- **Bad:** SKILL.md lists the sections each cloud gets (Metric Latency for GCP, AWS, Azure and Alicloud; Cloud Streams Latency for AWS and OCI), so no tab shows the retired Crawler On-Time % or Harbinger % Overdue.
- **Good:** No tab shows the retired Crawler On-Time % or Harbinger % Overdue.
- **Bad:** Incidents count only SEV-1 to SEV-3, grouped under a bold line per severity, each with its number and title.
- **Good:** Incidents count only SEV-1 to SEV-3, grouped per severity, each with its number and title.

## S7 Open question left in

- **Bad:** Is a project a new object, or a goal with extra fields (repos, memory, coordinator)?
- **Good:** project as a new object
- **Bad:** One Slack channel per project, or one parent thread in my channel?
- **Good:** One Slack channel per project
- **Bad:** Traces: few. Mostly through the Lambda extension (Serverless) and X-Ray. Open question: anything else worth listing?
- **Good:** Traces: few. Mostly through the Lambda extension (Serverless) and X-Ray.

## S8 Over-precise detail

- **Bad:** 52 of 62 services test on shared staging branches, and staging goes away by Q3 2027.
- **Good:** Most of our services are tested on shared staging branches.
- **Bad:** Per-service AGENTS.md with run, test and verify commands, and tested skills.
- **Good:** Per-service AGENTS.md with run, test and verify commands.

## W Word rules

- **Bad:** meetings with no content yet simply have no file until a later run
- **Good:** meetings with no content yet have no file until a later run
