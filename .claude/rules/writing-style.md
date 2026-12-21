# Writing & Communication Style

## General

- Write for colleagues, as a human writing for a human reader. Don't write like an agent writing for an agent.
- Use simple words. Favor clarity and concision.
- Prefer short sentences and paragraphs. Avoid run-on or comma-heavy sentences.
- Say each thing once. If information repeats, reorganize and merge it.
- Limit emojis.
- Use **bold** and *italic* to put emphasis or structure.
- Don't use line breaks (`---`). Use headings like `## heading 2` instead.
- Write for a reader who did not see this session: no session labels or draft codes (C3, B2), link the ticket instead of copying its dates or owner, no notes on why you wrote something.

### Four themes (Michel, 2026-12-17)

- **Reader and context:** name the expected readers near the top (team, manager, leaders, people outside the team, AI agents). Spell out each acronym, and define or link each system or technology at its first use, unless the named reader knows it.
- **Visible structure:** one topic per bullet or paragraph, details in sub-bullets, the reader's action first or on its own line.
- **Evidence linked on the words:** link each claim to the thread, ticket, doc or query it comes from. Put the link on the words that make the claim, never on added words like "[#channel] [message]".
- **Full sentences:** subject, verb, complement. No verbless fact lines.

Before you publish a PR description, a vault note, a doc, an epic or a brief longer than about 10 lines, review your draft with the `writing-review` skill and apply its rewrites.

## Avoid AI writing tells

- Don't use the em-dash (—). Use other punctuation instead: commas, parentheses, colons, semicolons or periods.
- Don't use "real," "honest," or "genuine" (or "really," "honestly," "in reality"), either for emphasis or as adjectives ("genuine concern," "honest feedback"). State the point plainly.
- Don't use "delve".


## Datadog Style Guide

### Words to Avoid - Quick Reference

**Corporate Jargon → Simple Words:**
- align → agree
- leverage → use
- resource (verb) → people
- strategy → plan
- streamline → simplify, reduce steps, speed up
- utilize → use

**Marketing Speak → Direct:**
- single pane of glass → unified view, single place
- slice and dice → filter and group
- drill down → examine, investigate
- seamless → (remove)
- turn-key → ready to use
- unlock → gain, access, discover
- baked in → included

**Vague Intensifiers → Remove:**
- highly, very, easily, simply, just, obviously → (delete these words)

**Idioms → Clear Alternatives:**
- figure out → determine
- bear/keep in mind → consider, note
- let's say → assuming, for example
- under the hood → (remove)
- on the fly → real-time

**Wordy Phrases → Concise:**
- in order to → to
- a number of → few, several, many
- create a new → create a
- e.g./i.e./etc. → for example / that is / such as
- note that → **Note:**

**Inclusive Language:**
- whitelist/blacklist → allowlist/blocklist
- master/slave → (use only when referencing unchangeable technical terms)


## Slack Links

Link to the specific thread or message, not the channel, whenever possible.

- Thread link: `https://dd.slack.com/archives/CXXXXXXX/pNNNNNNNNNNNNNN` (preferred)
- Channel link: `https://dd.slack.com/archives/CXXXXXXX` (only when no specific thread is relevant)

## Datadog Incident References

Always link incidents using the format: `SEV-X [Incident name](https://app.datadoghq.com/incidents/NNNNN)`

Example: SEV-2 [AWS me-south-1 and me-central-1 outages](https://app.datadoghq.com/incidents/50263)

- `IR-NNNNN` references are always Datadog incidents, never Jira tickets
- Apply this to any mention by incident number, name, or IR prefix

## Documentation Workflow

Before writing documentation:
1. Create todo list breaking down all sections
2. Work through each section systematically

## Source Citations

**CRITICAL**: Always include source links when providing information.

When writing about numbers or facts, give links that let a human or an agent verify them independently.

- **Every count or metric** in a report or slide links to the query that produced it: Datadog query or notebook, JQL, SQL. A number without its query is not done.
- **Every fact** links to its source: code permalink, doc, ticket, Slack thread.

**Format:**
```markdown
[Your answer]

**Sources:**
- [description of the code](GitHub permalink with line numbers)
- [Web link with title](url)
- [Confluence/Jira full URL]
```

### GitHub Permalinks

**Always use commit-based permalinks, not branch-based links.**

Branch-based links change as the branch is updated. Commit-based permalinks are permanent and always point to the exact version of the code.

**How to get a commit-based permalink:**
1. Navigate to the file on GitHub
2. Manually replace branch name with commit hash in URL

**Examples:**
- ❌ Branch-based (changes over time): `https://github.com/org/repo/blob/main/path/file.ext`
- ✅ Commit-based (permanent): `https://github.com/org/repo/blob/abc123def456/path/file.ext`

**With line numbers:**
`https://github.com/org/repo/blob/abc123def456/path/file.ext#L14-L20`

**Quick method:**
```bash
# Get current commit hash
git rev-parse HEAD

# Or for a specific file's last commit
git log -1 --format=%H path/to/file
```
