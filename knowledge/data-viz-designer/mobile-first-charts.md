# Mobile-first visuals for travelers (derived from MDN responsive guidance + WCAG)

- Travelers use phones: design at ~360–400px wide first, enhance at `@media (width >= 600px)`.
- Viewport meta required; never disable zoom. Charts must survive 200% zoom without clipping → size SVG with `viewBox` + `width:100%; height:auto`, and use `max-width:100%` for images.
- Prefer compact components over big charts on mobile: price chip, amenity icon row with text labels (Showers, Towels, Lockers, Sauna), small horizontal bars for city comparison.
- City comparison: horizontal bar chart (labels fit on narrow screens), sorted by value, with numbers printed on bars.
- Text in charts: rem units; never vw-only sizes.
- Every chart gets a text equivalent (caption or table) — also satisfies SC 1.4.1.

## Sources
- https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design
- https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Viewport_meta_element
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
