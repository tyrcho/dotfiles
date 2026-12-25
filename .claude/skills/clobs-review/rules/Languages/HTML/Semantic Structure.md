## Semantic Structure

> "The goal of semantic HTML is to communicate meaning, not just presentation."
> — *MDN Web Docs*

### Core Concept

Browsers, search engines, and assistive technologies all parse HTML to understand page structure. Generic `<div>` and `<span>` elements convey no meaning. Semantic elements (`<article>`, `<nav>`, `<main>`, `<header>`, `<footer>`, `<section>`, `<aside>`) tell parsers what role each region plays — improving accessibility, SEO, and maintainability without any additional CSS or JavaScript.

### Semantic elements over generic divs

Use the element whose name matches the content's purpose. Reserve `<div>` and `<span>` for purely presentational wrappers that carry no semantic meaning.

```html
<!-- ❌ Generic soup — no meaning for screen readers or search engines -->
<div class="article">
  <div class="header"><div class="title">Blog Post</div></div>
  <div class="body">Content here</div>
  <div class="nav"><div class="link">Home</div></div>
</div>

<!-- ✅ Semantically correct -->
<article>
  <header><h2>Blog Post</h2></header>
  <p>Content here</p>
</article>
<nav>
  <ul><li><a href="/">Home</a></li></ul>
</nav>
```

Quick element guide:

| Element | Use for |
|---|---|
| `<main>` | Primary page content — one per page |
| `<article>` | Self-contained content (blog post, news item) |
| `<section>` | Thematic grouping within a page or article |
| `<nav>` | Navigation links |
| `<header>` | Introductory content for its parent element |
| `<footer>` | Footer content for its parent element |
| `<aside>` | Tangentially related content (sidebars, callouts) |

### One `<h1>` per page; no skipped heading levels

Screen reader users navigate by heading. Skipping levels (h1 → h3) or faking headings with styled `<p>` tags breaks that navigation.

```html
<!-- ❌ Skipped level and fake heading -->
<h1>Page Title</h1>
<h3>Section</h3>  <!-- h2 was skipped -->
<p class="subheading">Subsection</p>  <!-- looks like a heading, isn't one -->

<!-- ✅ Sequential, meaningful hierarchy -->
<h1>Page Title</h1>
<h2>Section</h2>
<h3>Subsection</h3>
```

### Landmark elements and `<main>`

Every page should have one `<main>` element wrapping the primary content. Assistive technologies expose landmark elements as navigation shortcuts. Don't add redundant `role` attributes to elements that already carry that role implicitly.

```html
<!-- ❌ role= duplicates what the element already provides -->
<nav role="navigation">...</nav>
<main role="main">...</main>

<!-- ✅ Implicit roles, no redundant attribute -->
<header>
  <h1>Site Title</h1>
</header>
<nav aria-label="Primary">
  <ul><li><a href="/">Home</a></li></ul>
</nav>
<main>
  <section aria-labelledby="section-title">
    <h2 id="section-title">About Us</h2>
  </section>
</main>
<footer>...</footer>
```

### Images require meaningful `alt` text

Every `<img>` needs `alt`. Decorative images (spacers, dividers) get `alt=""` to tell screen readers to skip them. Informative images need a concise description of what they convey, not their file name.

```html
<!-- ❌ Missing alt, or meaningless alt -->
<img src="product.jpg">
<img src="product.jpg" alt="image">
<img src="product.jpg" alt="product.jpg">

<!-- ✅ Meaningful description -->
<img src="product.jpg" alt="Blue wireless headphones with over-ear cushions">

<!-- ✅ Decorative image — empty alt tells AT to skip it -->
<img src="divider.svg" alt="">

<!-- ✅ Complex image with extended description -->
<figure>
  <img src="chart.png" alt="Q3 revenue by region" aria-describedby="chart-desc">
  <figcaption id="chart-desc">North America: $2.5 M; Europe: $1.8 M; Asia: $3.2 M</figcaption>
</figure>
```

### Summary

1. **Semantic elements** over `<div>`: `<article>`, `<section>`, `<nav>`, `<header>`, `<footer>`, `<aside>`, `<main>`.
2. **One `<h1>`** per page; heading levels must be sequential (no skipping).
3. **Landmark elements** define page regions; don't duplicate their implicit ARIA roles.
4. **`alt` text on every `<img>`**: meaningful description for informative images, empty string for decorative ones.

**References:**
- [MDN — HTML: A good basis for accessibility](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility/HTML)
- [web.dev — Semantic HTML](https://web.dev/learn/html/semantic-html/)
- [W3C WAI — Images Tutorial](https://www.w3.org/WAI/tutorials/images/)
- [MDN — Document and website structure](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content/Structuring_documents)
