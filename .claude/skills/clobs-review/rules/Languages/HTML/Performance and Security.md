## Performance and Security

> "Security must be designed in, not bolted on."
> — *OWASP*

### Core Concept

Two performance mistakes account for most HTML-level page-speed regressions: render-blocking scripts and missing meta tags. Two security mistakes account for most client-side vulnerabilities: injecting user input via `innerHTML` and relying solely on client-side validation.

### Use `defer` or `async` on scripts

A `<script>` tag without `defer` or `async` in the `<head>` pauses HTML parsing until the script is fetched and executed. On slow connections this adds hundreds of milliseconds before the page renders.

- `defer`: script executes after parsing is complete, in order. Use for scripts that depend on the DOM.
- `async`: script executes as soon as it downloads, out of order. Use for independent scripts (analytics, ads).

```html
<!-- ❌ Blocks HTML parsing -->
<head>
  <script src="app.js"></script>
  <script src="vendor.js"></script>
</head>

<!-- ✅ defer preserves order; executes after DOM is ready -->
<head>
  <script src="vendor.js" defer></script>
  <script src="app.js" defer></script>
</head>
```

### Required meta tags

Every HTML document should include at minimum:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="One-sentence page summary for search results.">
  <title>Page Title — Site Name</title>
</head>
```

Missing `charset` causes encoding bugs. Missing `viewport` produces a desktop-sized page on mobile. Missing `lang` on `<html>` prevents screen readers from selecting the right pronunciation engine.

```html
<!-- ❌ Missing essential meta -->
<html>
<head>
  <title>Page</title>
</head>
```

### Never inject untrusted content via `innerHTML`

`innerHTML` parses its argument as HTML and executes any scripts it contains. Assigning user-supplied content to `innerHTML` directly is a cross-site scripting (XSS) vulnerability.

```html
<!-- ❌ XSS — attacker supplies <img src=x onerror="stealCookies()"> -->
<script>
  document.getElementById("comment").innerHTML = userComment;
</script>

<!-- ✅ textContent assigns plain text — never parsed as HTML -->
<script>
  document.getElementById("comment").textContent = userComment;
</script>

<!-- ✅ When HTML is needed, sanitize first -->
<script>
  // DOMPurify removes dangerous tags and attributes
  element.innerHTML = DOMPurify.sanitize(userHtml);
</script>
```

In frameworks that support it (React, Vue, Angular), use the framework's safe rendering path. React's `dangerouslySetInnerHTML`, Vue's `v-html`, and Angular's `[innerHTML]` all still require a sanitized string.

### Validate on both client and server

HTML5 input types and attributes (`type="email"`, `required`, `minlength`, `pattern`) give immediate user feedback but provide no security guarantee — they can be bypassed by sending a raw HTTP request.

```html
<!-- ✅ Client-side validation for UX (not security) -->
<input type="email" name="email" required>
<input type="number" name="age" min="18" max="120" required>
```

Every field validated on the client **must also be re-validated and sanitized on the server**. The client-side check is a UX enhancement; the server-side check is the security boundary.

### Summary

1. **`defer` or `async`** on all `<script>` tags in `<head>` to avoid blocking HTML parsing.
2. **Required meta tags**: `charset`, `viewport`, `description`; `lang` attribute on `<html>`.
3. **Never `innerHTML` with user input** — use `textContent` for plain text, or DOMPurify before assigning HTML.
4. **Client validation is UX; server validation is security** — always validate and sanitize on the server.

**References:**
- [web.dev — Defer Non-Critical Resources](https://web.dev/articles/defer-non-critical-css)
- [MDN — `<script>` defer and async](https://developer.mozilla.org/en-US/docs/Web/HTML/Element/script#attr-defer)
- [OWASP — XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [MDN — HTML Sanitizer API](https://developer.mozilla.org/en-US/docs/Web/API/HTML_Sanitizer_API)
- [OWASP — Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
