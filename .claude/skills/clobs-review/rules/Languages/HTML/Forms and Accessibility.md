## Forms and Accessibility

> "The first rule of ARIA: if you can use a native HTML element with the semantics and behavior you require, do so."
> — *W3C ARIA Authoring Practices Guide*

### Core Concept

Forms are the primary interaction surface between users and services. Native HTML form elements carry built-in keyboard support, accessibility roles, and browser validation for free. ARIA is a supplement for edge cases — adding it to elements that don't need it produces noise that degrades the screen reader experience. Studies show pages with incorrect ARIA have significantly more accessibility errors than pages without it.

### Every input must have an associated label

A `<label>` is the accessible name of a form control. Without it, screen reader users hear only the input type, not its purpose.

```html
<!-- ❌ No label — screen reader says "edit text" -->
<input type="email" name="email" placeholder="Enter email">

<!-- ❌ Label not associated — proximity alone doesn't link them -->
<label>Email</label>
<input type="email" name="email">

<!-- ✅ Explicit association via for/id -->
<label for="user-email">Email</label>
<input id="user-email" type="email" name="email" required>

<!-- ✅ Implicit association — label wraps input -->
<label>
  Email
  <input type="email" name="email" required>
</label>
```

`placeholder` is not a label substitute. It disappears on input, has low contrast by default, and is not reliably announced.

### Use native form elements

Native elements (`<button>`, `<input>`, `<select>`, `<textarea>`, `<fieldset>`, `<legend>`) have keyboard navigation, focus management, and ARIA roles built in. A `<div>` styled as a button needs manual `role`, `tabindex`, and keyboard handlers to replicate this — more code, more bugs, worse support.

```html
<!-- ❌ Div button — no keyboard focus, no activation on Enter/Space -->
<div class="btn" onclick="submit()">Submit</div>

<!-- ✅ Native button — focusable and keyboard-operable by default -->
<button type="submit">Submit</button>

<!-- ✅ Group related fields -->
<fieldset>
  <legend>Notification preferences</legend>
  <label><input type="checkbox" name="email"> Email</label>
  <label><input type="checkbox" name="sms"> SMS</label>
</fieldset>
```

### Describe hints and errors with `aria-describedby`

`aria-describedby` links an input to a separate element containing additional instructions or error messages. Use `aria-invalid="true"` on inputs in an error state and `role="alert"` on dynamically injected error text.

```html
<!-- ✅ Hint text linked to input -->
<label for="pw">Password</label>
<input id="pw" type="password" name="password"
       aria-describedby="pw-hint" required>
<small id="pw-hint">At least 8 characters, including a number and symbol.</small>

<!-- ✅ Error state -->
<label for="email">Email</label>
<input id="email" type="email" name="email"
       aria-invalid="true"
       aria-describedby="email-err"
       value="not-an-email">
<span id="email-err" role="alert">Enter a valid email address, e.g. you@example.com</span>
```

Don't communicate errors through color alone — include visible text.

### Use ARIA sparingly; prefer native HTML

ARIA is for cases where native HTML falls short. Adding ARIA to an element that already has the correct semantics creates redundant or conflicting announcements.

```html
<!-- ❌ Redundant ARIA on a native element -->
<nav role="navigation">...</nav>
<button role="button">Click me</button>

<!-- ❌ ARIA re-purposing a generic element — use <button> instead -->
<div role="button" tabindex="0" onclick="doThing()">Click me</div>

<!-- ✅ ARIA only where native HTML can't express the semantics -->
<!-- Icon-only button needs a visible label equivalent -->
<button aria-label="Close menu">
  <svg aria-hidden="true" focusable="false"><!-- × icon --></svg>
</button>

<!-- Live region for dynamic content updates -->
<div role="status" aria-live="polite" id="form-status"></div>
```

### Summary

1. **Every `<input>`, `<select>`, `<textarea>` must have an associated `<label>`** — `for`/`id` pairing or wrapping.
2. **Native elements first**: `<button>`, `<fieldset>`, `<select>` — not `<div>` with ARIA.
3. **`aria-describedby`** to link hints and error messages to their inputs; **`aria-invalid`** + **`role="alert"`** for error states.
4. **ARIA is a last resort** — adding it to elements that already have the right semantics produces noise, not accessibility.

**References:**
- [W3C ARIA Authoring Practices — First Rule of ARIA Use](https://www.w3.org/TR/using-aria/#firstrule)
- [W3C WAI — Labeling Controls](https://www.w3.org/WAI/tutorials/forms/labels/)
- [web.dev — Accessible Forms](https://web.dev/learn/accessibility/forms)
- [MDN — ARIA and HTML](https://developer.mozilla.org/en-US/docs/Learn/Accessibility/WAI-ARIA_basics)
