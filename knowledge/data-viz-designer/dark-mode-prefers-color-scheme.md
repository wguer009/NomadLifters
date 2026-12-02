# Dark mode with prefers-color-scheme

```css
:root { color-scheme: light dark;
  --bg:#ffffff; --fg:#1a1a1a; --chip-bg:#e8f0fe; --chip-fg:#0b3d91; --accent:#0a6a5c; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#121212; --fg:#eaeaea; --chip-bg:#1f2a44; --chip-fg:#c9dcff; --accent:#5fd3bf; }
}
body { background: var(--bg); color: var(--fg); }
```
- Values: `light` (also = no preference) and `dark`; from OS/browser setting. Baseline widely available since Jan 2020.
- `color-scheme` property / `<meta name="color-scheme" content="light dark">` tells the browser to theme form controls & scrollbars too.
- JS: `matchMedia("(prefers-color-scheme: dark)")` with `.matches` and a `change` listener — use this to recolour canvas/SVG charts drawn in JS. (Not shown on MDN's page; standard matchMedia API.)
- Embedded SVG/iframes follow the parent element's `color-scheme`.
- Define every chart colour as a CSS custom property and re-check contrast ratios for **both** palettes (see color-contrast-wcag.md). Hex values above are placeholders, not verified ratios.

## Sources
- https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme
