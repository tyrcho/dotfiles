## Naming and Selectors

> "There are only two hard things in computer science: cache invalidation and naming things."
> — *Phil Karlton*

### Core Concept

CSS naming is project-wide documentation. A consistent naming convention means a new team member can predict what a class does from its name. Selector depth and specificity determine how easy styles are to override — shallow, low-specificity selectors are cheap to maintain; deep chains tied to the HTML structure break whenever the markup changes.

### Use BEM or a consistent naming convention

BEM (Block, Element, Modifier) is the most widely adopted convention and works well for component-based architectures. The convention matters less than the consistency — pick one and apply it everywhere.

- **Block**: standalone component (`.card`, `.button`, `.nav`)
- **Element**: part of a block (`.card__title`, `.button__icon`)
- **Modifier**: variant or state (`.card--featured`, `.button--disabled`)

```css
/* ❌ Inconsistent — reader can't infer relationships */
.card-title { }
.cardContent { }
.card_active { }
.featured-card { }

/* ✅ BEM — structure is visible in the name */
.card { }
.card__title { }
.card__content { }
.card--featured { }
.card--disabled { }
```

```html
<article class="card card--featured">
  <h2 class="card__title">Featured</h2>
  <div class="card__content">…</div>
</article>
```

### Classes over IDs for styling

IDs have a specificity of `(1, 0, 0)` — higher than any number of classes. A style applied via ID cannot be overridden with a class without resorting to `!important`. Use IDs only for JavaScript hooks and unique anchor targets.

```css
/* ❌ ID selector — can't override without !important */
#submit-button {
  background-color: blue;
  padding: 0.75rem 1.5rem;
}

/* ✅ Class — reusable and overridable */
.button--primary {
  background-color: blue;
  padding: 0.75rem 1.5rem;
}
```

```html
<!-- The id is still present for JavaScript / anchor purposes -->
<button id="submit" class="button button--primary">Submit</button>
```

### Keep selector depth ≤ 3 levels

Every level of nesting increases specificity and ties the style to a specific HTML structure. When the structure changes, the selector breaks. Flat, component-scoped selectors are easier to move and reuse.

```css
/* ❌ Deep — breaks when HTML structure changes */
.page .container .sidebar .card .title {
  font-size: 1.25rem;
}

/* ❌ Type selectors add fragility */
div.page div.container div.sidebar div.card span.title { }

/* ✅ Component-scoped, shallow */
.card__title {
  font-size: 1.25rem;
}

/* ✅ Or with CSS nesting (max 2–3 levels) */
.card {
  padding: 1rem;

  > .card__title {
    font-size: 1.25rem;
  }
}
```

When using utility-first CSS (Tailwind), the class-per-property model makes this moot — these rules apply to hand-authored CSS.

### Summary

1. **BEM (or equivalent)** applied consistently across the project — block, element, modifier naming.
2. **Classes for styling**; IDs only for JS hooks and anchor targets.
3. **Selector depth ≤ 3 levels** — flat component classes beat deep HTML-coupled chains.

**References:**
- [BEM Methodology](https://getbem.com/introduction/)
- [MDN — CSS Specificity](https://developer.mozilla.org/en-US/docs/Web/CSS/Specificity)
- [Smashing Magazine — BEM and CSS Architecture](https://www.smashingmagazine.com/2018/06/bem-for-beginners/)
- [MDN — CSS Nesting](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_nesting/Using_CSS_nesting)
