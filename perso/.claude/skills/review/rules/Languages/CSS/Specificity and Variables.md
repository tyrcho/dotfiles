## Specificity and Variables

> "Specificity is a weight that is applied to a given CSS declaration. When specificity is high, overriding is hard."
> — *MDN Web Docs*

### Core Concept

Specificity wars are the main reason CSS codebases become unmaintainable. Each override raises the bar for the next override, and the codebase accumulates `!important` declarations that only begetting more `!important`. The solution is to keep specificity low from the start and use CSS custom properties to share values without repeating them.

### Keep specificity low; avoid `!important`

The specificity of a selector is determined by how many IDs, classes, and element types it contains. Low-specificity selectors (one or two classes) are easy to override with context. High-specificity selectors (`#id .class element`) can only be overridden with even higher specificity — or `!important`.

```css
/* ❌ Specificity escalation */
.button { background: blue; }
.card .button { background: navy; }          /* Overrides above */
#page .card .button { background: darkblue; } /* Overrides above */
#page .card .button.primary { background: black !important; } /* Final boss */

/* ✅ Flat, overridable */
.button { background: blue; }
.button--navy { background: navy; }
.button--dark { background: darkblue; }
```

When `!important` is genuinely necessary (utility classes, forced dark mode overrides), add a comment explaining why:

```css
/* Required to override third-party widget styles */
.notification { display: none !important; }
```

### CSS custom properties for values that recur

Custom properties (CSS variables) centralize values so a color or spacing unit is defined once and referenced everywhere. A single change in `:root` propagates to all uses.

```css
/* ❌ Same value repeated — one designer decision requires 12 edits */
.button { background-color: #0066cc; }
.link   { color: #0066cc; }
.badge  { border-color: #0066cc; }

/* ✅ Defined once, referenced everywhere */
:root {
  --color-brand:    #0066cc;
  --spacing-sm:     0.5rem;
  --spacing-md:     1rem;
  --border-radius:  4px;
}

.button { background-color: var(--color-brand); }
.link   { color: var(--color-brand); }
.badge  { border-color: var(--color-brand); }
```

Scope variables to the component when the value is local to that component:

```css
.card {
  --card-padding: 2rem;
  padding: var(--card-padding);
}
.card--compact { --card-padding: 1rem; }
```

### Use cascade layers for intentional override points

`@layer` establishes an explicit priority order among groups of styles. Styles in a higher-priority layer win regardless of specificity within a lower layer — no specificity escalation needed.

```css
@layer reset, base, components, utilities;

@layer reset {
  * { box-sizing: border-box; margin: 0; padding: 0; }
}

@layer components {
  .button { background: var(--color-brand); padding: var(--spacing-md); }
}

@layer utilities {
  /* Utility classes override components by layer order, not by specificity */
  .p-0 { padding: 0; }
}
```

Without layers, overriding component styles with utilities requires higher specificity or `!important`. With layers, the layer order does the work.

### Summary

1. **Keep selectors to one or two classes** — low specificity stays overridable.
2. **No `!important`** without a comment; treat each use as a code smell to track.
3. **CSS custom properties** for every recurring color, spacing value, and radius — one source of truth.
4. **Cascade `@layer`** to control override priority by intent, not by specificity arms-racing.

**References:**
- [MDN — CSS Specificity](https://developer.mozilla.org/en-US/docs/Web/CSS/Specificity)
- [MDN — CSS Custom Properties](https://developer.mozilla.org/en-US/docs/Web/CSS/Using_CSS_custom_properties)
- [Smashing Magazine — CSS Cascade Layers vs BEM](https://www.smashingmagazine.com/2025/06/css-cascade-layers-bem-utility-classes-specificity-control/)
- [MDN — @layer](https://developer.mozilla.org/en-US/docs/Web/CSS/@layer)
