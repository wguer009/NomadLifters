# Accessible colour contrast (WCAG)

| Content | AA | AAA |
|---|---|---|
| Normal text | **4.5:1** | 7:1 |
| Large text (≥ 18pt, or ≥ 14pt bold ≈ 24px / 18.66px bold) | **3:1** | 4.5:1 |
| UI components & graphical objects (SC 1.4.11) | **3:1** | — |
Exempt: incidental text (disabled controls, logos, decoration). Aim for AAA where possible, AA minimum.

## SC 1.4.1 Use of Color (Level A)
Colour must not be the **only** visual means of conveying information. Pair colour with text, icon, shape or pattern. Failures: required/error fields by colour only (F81), links only by colour (F73), colour-coded charts without a text alternative (F13).

## Apply to Nomad Lifters badges/charts
- Price chips: show the number ("$15 day pass"), colour is secondary. "Unknown price" uses text + dashed outline, not just grey.
- Source labels (NLTK / spaCy / both): text label + distinct icon/shape, colour only as reinforcement.
- Sentiment (VADER): label "Positive / Mixed / Negative" in words; don't rely on green/red (common colour-vision deficiency pair).
- Vibe-word clouds: font size encodes frequency; ensure smallest words still meet 4.5:1 against background; provide the top words as a plain list too.
- Bars/lines and chart axes vs background ≥ 3:1. Check both light and dark themes.
- Tools: WebAIM Contrast Checker (webaim.org/resources/contrastchecker/), Firefox Accessibility Inspector.

## Sources
- https://developer.mozilla.org/en-US/docs/Web/Accessibility/Guides/Understanding_WCAG/Perceivable/Color_contrast
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
