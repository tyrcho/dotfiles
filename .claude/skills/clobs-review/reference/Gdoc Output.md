# Gdoc Output

How the orchestrator publishes a review to Google Docs when `--output gdoc` is specified. The canonical markdown report stays in `/tmp/clobs-review-<TS>.md` and is not modified — these transforms target a separate gdoc copy.

## Procedure

1. **Create the doc** with `mcp__datadog-google-workspace__create_document`. Title format: `Review: <short-id> <YYYY-MM-DD>` where `<short-id>` is:
   - **PR**: the slug `owner/repo#NNN`.
   - **Folder or file path**: the bare folder/file name (last path segment).
   - **Doc URL**: the last path segment of the URL.
2. **Transform** the report for gdoc (see [Transformation](#transformation)) — `insert_markdown` translates structural markdown but not inline HTML anchors or markdown anchor links.
3. **Insert** the transformed body with `mcp__datadog-google-workspace__insert_markdown`.
4. **Patch heading links** (see [Heading links](#heading-links)) so every `## Findings` row jumps to its matching `## Details` entry.
5. **Print** the doc URL `https://docs.google.com/document/d/<id>/edit` as the chat reply. Do not also print the report body.

`insert_markdown` renders fenced code blocks as monospace (`Courier New`) with a `#F2F2F2` background — readable as-is. The visual differs from Google Docs' native code-block Building Block (which uses `Roboto Mono` plus syntax highlighting), but matching that exactly is not worth the extra round-trip and is not done.

## Transformation

`mcp__datadog-google-workspace__insert_markdown` translates headings, bold, lists, and code blocks into native Google Docs structure, but it does **not** translate:

- `<a id="fN"></a>` anchor tags — they pass through as literal `<a id="fN"></a>` text or get stripped silently.
- `[details](#fN)` markdown anchor links — they render as plain text without a working hyperlink.

Apply these two transforms to the assembled report **before** calling `insert_markdown`:

1. **Strip explicit anchors.** Remove every `<a id="fN"></a>` line (and any surrounding blank line introduced just for the anchor).
2. **Strip the Findings → Details cross-ref link.** In every `## Findings` row, remove the trailing ` → [details](#fN)` suffix. The summary line stays; the dead link is dropped — the heading-link pass replaces it with a real internal hyperlink on the whole row.

Do **not** restructure into a single section. The two-section layout (summary index up top, full details below) is still readable in gdoc, and the heading-link pass restores per-finding navigation.

## Heading links

Google Docs auto-generates a stable `headingId` for every heading paragraph (`paragraphStyle.headingId`, e.g. `h.1ggc4ad037bs`). URLs of the form `https://docs.google.com/document/d/<doc-id>/edit?tab=t.0#heading=<headingId>` jump to that heading. After `insert_markdown`, run a linking pass:

1. Call `mcp__datadog-google-workspace__read_document(document_id)`. The response is large — save to a file and process with `jq` rather than reading inline.
2. From `tabs[0].documentTab.body.content`, harvest every `HEADING_5` paragraph's `headingId` in document order. (Markdown H5 — `##### Finding heading` — renders as Docs `HEADING_5`; per-finding headings use that level by convention.) These are the per-finding headings under `## Details`, ordered f1…fN (priority groups in P1, P2, P3 order; within a group, in report order).
3. From the same tree, harvest every list-item paragraph under `## Findings` (between the Findings `HEADING_2` and the Details `HEADING_2`) with its `startIndex`/`endIndex`. They appear in the same priority-group ordering, so row k corresponds to fk.
4. For each row k, call `mcp__datadog-google-workspace__format_text(document_id, start_index=row.startIndex, end_index=row.endIndex - 1, link_url=<URL for hk>)`. Subtract 1 from `endIndex` to exclude the trailing newline. Run the calls in parallel — they only set link metadata, so they don't shift indices.

The Coverage section is not linked; only `## Findings` rows get hyperlinks.
