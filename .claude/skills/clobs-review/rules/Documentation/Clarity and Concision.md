# Clarity and Concision

## Words to Avoid

> "Use 'agree, use, people, plan, simplify'. Avoid 'align, leverage, resource, strategy, streamline, utilize'."
> — Alexis Lê-Quôc

### Core Concept

Simple words clarify; complicated words obscure. Speak to colleagues with the same vocabulary you'd use with a respected family member. Jargon is not a sign of expertise — it's a tax on the reader.

The list below isn't exhaustive — it's the most common offenders inside Datadog engineering writing.

### The list

| Avoid | Prefer | Why |
|-------|--------|-----|
| **align** | agree | Engineers rarely "align" outside of a discussion that's really about agreement. |
| **leverage** | use | If you're not a spy with kompromat, you're using something. |
| **resource** (when meaning people) | people | People are not fungible assets. "I need 4 people" is precise; "4 resources" is not. |
| **streamline** | simplify, make simpler | Sailors streamline. The rest of us simplify. |
| **strategy** | plan | Most "strategies" are plans. |
| **utilize** | use | Same meaning, two syllables shorter. |

### Other red flags

| Avoid | Prefer | Why |
|-------|--------|-----|
| highly, very, easily, simply, just, obviously | (delete) | Empty intensifiers. The fact is or isn't. |
| in order to | to | Always shorter. |
| a number of | few, several, many | Be specific. |
| note that | **Note:** | Cleaner. |
| figure out | determine | Less colloquial in formal docs. |
| under the hood | (delete or rephrase) | Vague metaphor. |
| seamless | (delete) | Marketing voice. |
| single pane of glass | unified view, single place | Marketing voice. |
| slice and dice | filter and group | Marketing voice. |
| drill down | examine, investigate | Marketing voice. |
| delve | (delete or rephrase) | Common AI marker. |

### When jargon is correct

Some terms are correct in context — `leverage` in finance, `align` in mechanical engineering, `resource` when discussing CPU/memory allocation. Use the precise sense; don't borrow the corporate sound.

### Detection in review

- A sentence using `align`, `leverage`, `streamline`, `utilize` — flag and suggest the simpler word.
- Empty intensifiers (`very`, `highly`, `simply`) — usually deletable without loss.
- Marketing voice (`unlock`, `seamless`, `turn-key`) in internal-facing docs — flag.

### Summary

1. **Simple words clarify; complicated words obscure.**
2. **Use the simplest word that means what you mean** — and the most precise one.
3. **Delete empty intensifiers** — "very" almost never adds information.
4. **Match register to audience** — colleague-voice for colleagues, customer-voice for customers.

**References:**
- [Words to avoid](https://datadoghq.atlassian.net/wiki/spaces/ENG/blog/2025/10/07/5582586323/Words+to+avoid) — Alexis Lê-Quôc, 2025
- [Write to be read](https://datadoghq.atlassian.net/wiki/spaces/ENG/blog/2025/07/24/5327784041/Write+to+be+read) — Alexis Lê-Quôc, 2025

## Sentence and Paragraph Length

> "Prefer short sentences and paragraphs."

### Core Concept

Long sentences and dense paragraphs slow the reader and hide structure. Most ideas survive a hard split. The reader's eye needs visual anchors — line breaks, paragraph breaks, lists — to navigate.

### Rough guidelines

| Unit | Target | Smell |
|------|--------|-------|
| **Sentence** | ≤ ~25 words | Over 40 words: almost always splittable |
| **Paragraph** | 2–5 sentences | One-paragraph "section" that runs 15+ lines: split into sub-paragraphs or convert to a list |
| **List item** | One thought | Sub-bullets nested more than two levels deep: rethink the structure |
| **Section** | One scrollable screen | If you can't see the next H2, the H2 you're in is too long |

These are heuristics, not laws. A short paragraph still beats a long one even if the long one is grammatical.

### Common smells

- **Run-on sentences with semicolons + "and" + parenthetical clauses.** Split into two sentences.
- **Sentences that introduce themselves** — "It's worth noting that…", "What I want to say is…". Cut to the point.
- **Paragraphs where every sentence starts with the same word.** Hides structure; vary the openings or split.
- **Lists that should be paragraphs and paragraphs that should be lists.** A list of four things in one sentence is hard to scan; a paragraph that says "first… second… third…" is a list in disguise.

### Anti-patterns

```markdown
<!-- ❌ One paragraph trying to convey six ideas -->
The crawler is designed to fetch resources from AWS, GCP, and Azure
which involves making API calls that may be rate-limited and so we
implement retry with exponential backoff and we also cache responses
for performance reasons however the cache invalidation logic is
complex because resources can be modified between fetches and so we
have a TTL of 5 minutes but for some resource types we use 1 minute
because they change more frequently.

<!-- ✅ Same content, structured -->
The crawler fetches resources from AWS, GCP, and Azure via their APIs.
Two complications: rate limits and stale caches.

**Rate limits.** We retry with exponential backoff.

**Stale caches.** We cache responses with a 5-minute TTL by default,
dropping to 1 minute for resource types that change frequently.
```

### Detection in review

- A sentence over 40 words → suggest splitting.
- A paragraph over 8 lines on screen → suggest splitting or converting to a list.
- A section under one H2 longer than a screen → suggest sub-headings or a list.
- A list item that's itself a multi-sentence paragraph → either inline it or pull it out into a sub-paragraph with a heading.

### Summary

1. **Short sentences, short paragraphs.** Default to splitting; the resulting prose reads faster.
2. **Lists for enumerable points.** Don't bury three items in a sentence.
3. **Vary openings.** Reader's eye relies on shape.
4. **One screen, one section.** If readers have to scroll the same H2, sub-divide.

**References:**
- [Write to be read](https://datadoghq.atlassian.net/wiki/spaces/ENG/blog/2025/07/24/5327784041/Write+to+be+read) — Alexis Lê-Quôc, 2025

## Be Precise

> "Find the simplest word that describes what you mean with the right level of detail."

### Core Concept

Precision is the discipline of choosing the exact word, not a near-synonym. "I need more resources" can mean money, people, hardware, time, or access — five different requests, five different responses. The reader fills the gap with their best guess, and that guess is usually wrong.

Imprecise writing is cheap to produce and expensive to act on.

### Common imprecisions

| Vague | More precise |
|-------|--------------|
| "We need to align on this" | "I'd like to agree on the storage backend before the design review" |
| "The system is slow" | "p99 latency on the crawler tripled this week from 1s to 3s" |
| "Several customers reported issues" | "Three customers (X, Y, Z) reported failed crawls between Tue and Thu" |
| "We should improve performance" | "Reduce p99 latency by 50% for the AWS regional crawler" |
| "Some edge cases broke" | "Cross-region replication failures when the source region is offline" |
| "The user might encounter problems" | "If the token expires mid-request, the user sees a 500" |

### Quantify when you can

Numbers anchor a claim. Replace "many", "often", "sometimes", "high" with measurements where possible. If you don't have a number, say so explicitly ("I don't have a measurement, but qualitatively…") — that itself is more honest than a vague intensifier.

### Name the actor

"Mistakes were made" hides who did what. In a design doc, prefer:

- "**The crawler** times out after 60s when the source has > 10k resources."
- "**The frontend** swallows the 503 and shows an empty list."

over:

- "It times out after 60s."
- "The 503 is swallowed."

The reader needs to know which component to look at.

### Anti-patterns

- **"Stuff", "things", "various"** — these are placeholders the writer forgot to fill in.
- **"Recently", "soon", "later"** — pick a date or a release.
- **"As discussed"** — discussed where? Link the Slack thread, doc, or meeting notes.
- **"Obviously"** — if it's obvious, don't say it; if it isn't, "obviously" insults the reader.
- **Pronouns referring back too far** — by the third paragraph, "it" has lost its antecedent.

### Detection in review

- Vague nouns: `things`, `stuff`, `various`, `several`, `some`, `the system`.
- Vague verbs: `improve`, `enhance`, `optimize`, `streamline`.
- Vague timing: `recently`, `soon`, `later`, `eventually`.
- Pronouns more than 2–3 sentences from their antecedent.

### Summary

1. **The exact word, not a near-synonym** — borrow the reader's time only for the precise meaning.
2. **Quantify** — numbers beat intensifiers.
3. **Name the actor** — pick the noun, not "it".
4. **Date or release**, not "soon".
5. **Link the source** when you say "as discussed".

**References:**
- [Write to be read](https://datadoghq.atlassian.net/wiki/spaces/ENG/blog/2025/07/24/5327784041/Write+to+be+read) — Alexis Lê-Quôc, 2025
- [Words to avoid](https://datadoghq.atlassian.net/wiki/spaces/ENG/blog/2025/10/07/5582586323/Words+to+avoid) — Alexis Lê-Quôc, 2025
