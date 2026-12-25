## Accessibility

> "Color is powerful, but it should never be the sole method of conveying information."
> — *WCAG 2.1*

### Core Concept

CSS accessibility comes down to three concerns: sufficient color contrast so text and UI elements are readable, not relying on color as the only information channel, and respecting user system preferences. All three are verifiable objectively — WCAG AA provides exact ratio thresholds, and browser developer tools expose contrast ratios directly.

### Maintain WCAG AA contrast ratios

- **Normal text** (< 18pt / < 14pt bold): minimum contrast ratio **4.5:1** against background.
- **Large text** (≥ 18pt or ≥ 14pt bold): minimum **3:1**.
- **UI components and focus indicators** (borders, icons that convey meaning): minimum **3:1**.

```css
/* ❌ Insufficient contrast — light gray on white fails 4.5:1 */
.hint { color: #999; background: #fff; }    /* ~2.85:1 */
.link { color: #aad4f5; }                   /* fails on white */

/* ✅ Sufficient contrast */
.hint { color: #767676; background: #fff; } /* 4.54:1 — passes AA */
.link { color: #0066cc; }                   /* 8.59:1 on white */

/* ✅ Focus indicator meets 3:1 against adjacent colors */
.button:focus-visible {
  outline: 2px solid #005fcc;
  outline-offset: 2px;
}
```

Never hide the browser focus indicator without providing an equivalent:

```css
/* ❌ Removes all keyboard focus visibility */
:focus { outline: none; }

/* ✅ Replace default with a styled, visible indicator */
:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}
```

### Don't use color as the sole indicator

Color blindness affects roughly 8% of males and 0.5% of females. Any distinction conveyed only by color is invisible to those users. Pair color with shape, pattern, icon, text label, or underline.

```css
/* ❌ Required field marked only by red text */
.label--required { color: red; }

/* ✅ Red + visible asterisk (also set in HTML: <span aria-label="required">*</span>) */
.label--required { color: #cc0000; }
.label--required::after { content: " *"; }

/* ❌ Error state shown only by a red border */
.input--error { border-color: #cc0000; }

/* ✅ Border + icon prefix (set via ARIA in HTML) + text message */
.input--error { border: 2px solid #cc0000; }
```

For charts and data visualizations, pair color fills with patterns or labels so the data is distinguishable without color.

### Respect user preferences: `prefers-color-scheme` and `prefers-contrast`

Operating systems expose user preferences for dark mode and high contrast. CSS media queries make it straightforward to honor them without JavaScript.

```css
/* Default: light theme */
:root {
  --bg:    #ffffff;
  --text:  #1a1a1a;
  --brand: #0066cc;
}

/* Dark theme — user opted in via OS setting */
@media (prefers-color-scheme: dark) {
  :root {
    --bg:    #121212;
    --text:  #e8e8e8;
    --brand: #5ba4f5;
  }
}

/* High contrast — user opted in via OS accessibility setting */
@media (prefers-contrast: more) {
  :root {
    --text:  #000000;
    --bg:    #ffffff;
    --brand: #0000ee;
  }
  .button { border: 2px solid currentColor; }
}

body {
  background-color: var(--bg);
  color: var(--text);
}
```

Hardcoding colors without media-query variants means users in dark mode or high-contrast mode get an unintended experience.

### Summary

1. **WCAG AA contrast**: 4.5:1 for normal text; 3:1 for large text and UI components.
2. **Never remove `:focus` without a styled replacement** — keyboard users lose all navigation feedback.
3. **Color is not enough** — pair with text labels, icons, patterns, or underlines.
4. **`prefers-color-scheme`** and **`prefers-contrast`** media queries for dark mode and high-contrast variants.

**References:**
- [web.dev — Color and Contrast](https://web.dev/learn/accessibility/color-contrast)
- [MDN — WCAG Color Contrast](https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Understanding_WCAG/Perceivable/Color_contrast)
- [WCAG 2.1 — Success Criterion 1.4.3 (Contrast Minimum)](https://www.w3.org/TR/WCAG21/#contrast-minimum)
- [MDN — prefers-color-scheme](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme)
- [MDN — prefers-contrast](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-contrast)
