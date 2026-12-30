## Responsive Layout

> "Content is like water — it should fill any container."
> — *Stéphanie Walter*

### Core Concept

Modern CSS layout tools (Flexbox, Grid, `clamp()`, `auto-fit`) can handle most responsive behavior without media queries. Reaching for `@media` first produces fragile, breakpoint-specific styles that break between the defined sizes. The right approach is to let the content determine the layout and add media queries only for the cases intrinsic sizing cannot handle.

### Flexbox for one-dimensional layouts; Grid for two-dimensional

- **Flexbox**: items in a row or column — navigation bars, button groups, centering a single element.
- **Grid**: items in rows *and* columns — page templates, card grids, complex component layouts.

```css
/* ✅ Flexbox: one-dimensional nav */
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
}

/* ✅ Grid: two-dimensional page layout */
.page {
  display: grid;
  grid-template-columns: 250px 1fr 300px;
  gap: 2rem;
}

/* ❌ Floats and manual clearfix — outdated */
.nav__item { float: left; }
.nav::after { content: ""; display: table; clear: both; }
```

### Prefer `auto-fit`/`minmax` and `clamp()` over breakpoint-per-column media queries

`repeat(auto-fit, minmax(min, 1fr))` creates a responsive grid that adds or removes columns as space allows — zero media queries needed.

`clamp(min, preferred, max)` scales a value fluidly between a minimum and maximum — covers most fluid-typography and fluid-spacing needs.

```css
/* ❌ Three breakpoints for a card grid */
.cards { display: grid; grid-template-columns: 1fr; }
@media (min-width: 600px)  { .cards { grid-template-columns: 1fr 1fr; } }
@media (min-width: 900px)  { .cards { grid-template-columns: 1fr 1fr 1fr; } }

/* ✅ Zero media queries needed */
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 2rem;
}

/* ✅ Fluid heading with clamp: 1.5rem → 3rem */
h1 { font-size: clamp(1.5rem, 5vw, 3rem); }

/* ✅ Fluid container */
.container {
  width: clamp(320px, 90vw, 1200px);
  margin-inline: auto;
}
```

### Use relative units; pixels only for borders

`rem` scales with the user's root font-size preference. `em` scales relative to the element's own font size (useful for component padding that should scale with the font). `%` and viewport units for widths. `px` only for borders and shadows that should not scale.

```css
/* ❌ Fixed pixel sizes don't respect user preferences */
body    { font-size: 16px; }
h1      { font-size: 32px; }
.button { padding: 12px 24px; }

/* ✅ Relative units scale correctly */
:root   { font-size: 100%; }          /* inherits browser default (usually 16px) */
h1      { font-size: 2rem; }
.button { padding: 0.75rem 1.5rem; }
.card   { border: 1px solid var(--color-border); } /* px is fine here */
```

### Media queries: mobile-first and content-driven

Write base styles for the smallest viewport and use `min-width` queries to add complexity as space grows. Design breakpoints around the content, not device sizes.

```css
/* ✅ Mobile-first */
.sidebar { display: none; }  /* hidden on small screens */

@media (min-width: 768px) {
  .page    { display: grid; grid-template-columns: 250px 1fr; }
  .sidebar { display: block; }
}

/* ❌ Desktop-first — must override on mobile */
.page { display: grid; grid-template-columns: 250px 1fr; }

@media (max-width: 768px) {
  .page    { display: block; }
  .sidebar { display: none; }
}
```

### Summary

1. **Flexbox** for one-dimensional layouts; **Grid** for two-dimensional.
2. **`auto-fit`/`minmax`** and **`clamp()`** to handle most responsive needs without media queries.
3. **`rem`/`em`/`%`** for scalable sizing; `px` only for borders and decorative details.
4. **Mobile-first media queries** using `min-width`; breakpoints set by content, not device names.

**References:**
- [CSS-Tricks — A Complete Guide to Flexbox](https://css-tricks.com/snippets/css/a-guide-to-flexbox/)
- [MDN — Grid Layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_grid_layout)
- [CSS-Tricks — Responsive Layouts, Fewer Media Queries](https://css-tricks.com/responsive-layouts-fewer-media-queries/)
- [MDN — clamp()](https://developer.mozilla.org/en-US/docs/Web/CSS/clamp)
