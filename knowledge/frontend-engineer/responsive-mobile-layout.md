# Responsive, mobile-first layout

- Always: `<meta name="viewport" content="width=device-width, initial-scale=1">` — without it mobile browsers render at a ~980px virtual width and media queries don't fire. (MDN: `width=device-width` is the key; `initial-scale=1` is common, mostly harmless.)
- **Never** `user-scalable=no` or `maximum-scale=1` — blocks zoom for low-vision users; WCAG requires 2× scaling (5× best practice).
- Mobile-first: single column base styles, enhance with `@media (width >= 600px)` (or `min-width`); prefer rem-based breakpoints.
- Card grid: `display:grid; grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr)); gap: 1rem;` (flex/grid are responsive by default).
- Media: `img, picture, video { max-width: 100%; }`; `srcset`/`sizes` for large images.
- Type: `font-size: calc(1rem + 1vw)` style is ok; **never viewport units alone** (breaks zoom).
- Avoid horizontal overflow (long URLs in gym cards: `overflow-wrap: anywhere`).
- Tap targets and contrast: see knowledge/data-viz-designer/ notes.

## Sources
- https://developer.mozilla.org/en-US/docs/Web/HTML/Guides/Viewport_meta_element
- https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Responsive_Design
