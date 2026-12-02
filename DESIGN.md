---
name: Isaac Chansky
description: A typography-first single page set on paper.
colors:
  paper: "#EDEDE5"
  ink: "#0B140B"
  rule: "rgba(11, 20, 11, 0.16)"
  moss: "#437047"
typography:
  display:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "clamp(2.75rem, calc(1.2rem + 5.8vw), 6rem)"
    fontWeight: 800
    lineHeight: 0.95
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "clamp(2.25rem, calc(1.3rem + 3.6vw), 4.5rem)"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "clamp(1.5rem, calc(1rem + 2vw), 2.5rem)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-0.025em"
  label:
    fontFamily: "Archivo, Helvetica Neue, Arial, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 800
    letterSpacing: "-0.01em"
  body:
    fontFamily: "IBM Plex Mono, ui-monospace, Menlo, monospace"
    fontSize: "clamp(0.9375rem, calc(0.88rem + 0.25vw), 1.0625rem)"
    fontWeight: 400
    lineHeight: 1.65
  small:
    fontFamily: "IBM Plex Mono, ui-monospace, Menlo, monospace"
    fontSize: "0.875rem"
    fontWeight: 400
rounded:
  focus: "2px"
spacing:
  gutter: "clamp(1.25rem, 5vw, 4rem)"
  container: "84rem"
components:
  list-row:
    textColor: "{colors.ink}"
    typography: "{typography.title}"
    padding: "clamp(1.25rem, 2.5vw, 2rem) 0"
  section-heading:
    textColor: "{colors.ink}"
    typography: "{typography.label}"
  mail-link:
    textColor: "{colors.ink}"
    typography: "{typography.body}"
  footer:
    textColor: "{colors.ink}"
    typography: "{typography.small}"
---

# Design System: Isaac Chansky

## Overview

**Creative North Star: "A Sheet of Type on Paper"**

One light page, set like a printed sheet: heavy Archivo headlines over a monospaced text face, near-black ink on warm paper. Content is carried by type, hairline rules and order, never by cards, images or decoration. Density is low: one large statement, two plain lists, a closing invitation.

Color is almost absent. Everything is ink on paper; the one hue, moss, exists only as the line under links, and that line is the site's one gesture: it rises to strike through the text on hover and focus.

**Key Characteristics:**
- Two-value page (paper, ink) plus moss for link lines only.
- Two faces with fixed jobs: Archivo 800 for headings and names, IBM Plex Mono 400 for everything else.
- Hairline ink rules, no containers, no shadows, square corners.
- One motion: the underline rising to a strike-through.

## Colors

Warm paper and green-black ink, with one muted green reserved for link lines.

### Primary
- **Moss** (`moss`): link underlines and their strike-through state only. 2px under ordinary links, 3px under list names.

### Neutral
- **Paper** (`paper`): the page ground everywhere; selection text and scrollbar track.
- **Ink** (`ink`): all text, display and body alike; focus outlines, selection background, scrollbar thumb, form accent.
- **Rule** (`rule`): ink at 16% for hairlines between list rows and above the footer.

### Named Rules
**The Moss Is a Line Rule.** Moss draws link underlines and nothing else: never text, fills, borders or rules.

**The Ink Only Rule.** Every glyph on the page is ink. Hierarchy comes from face, weight and size, not color.

## Typography

**Display Font:** Archivo 800 (with Helvetica Neue, Arial, sans-serif)
**Body Font:** IBM Plex Mono 400 (with ui-monospace, Menlo, monospace)

**Character:** A dense, wide-shouldered grotesque at its heaviest weight against an even, typewritten mono; the contrast is the pairing.

### Hierarchy
- **Display** (800, 2.75–6rem fluid, 0.95): the opening statement only. Max 13ch, balanced wrap.
- **Headline** (800, 2.25–4.5rem fluid, 1): the closing statement and the 404 heading. Max 14ch, balanced.
- **Title** (800, 1.5–2.5rem fluid, 1.1): project and client names in list rows.
- **Label** (800, 1.125rem; the header name at 1.0625rem): list section headings in sentence case, and the name in the header.
- **Body** (400, 0.9375–1.0625rem fluid, 1.65): paragraphs, descriptions, header email, closing email (enlarged to 1.125–1.625rem). Measure 44–58ch.
- **Small** (400, 0.875rem): list hosts and footer.

### Named Rules
**The Two Jobs Rule.** Archivo appears only at 800 and only for headings and names; every other word is Plex Mono at 400. No other weights are loaded.

**The Negative Tracking Rule.** Archivo tightens as it grows (-0.01em at label size to -0.035em at display); mono keeps default spacing.

## Layout

Single column in a centered container (max `spacing.container`) with a fluid side gutter (`spacing.gutter`). Sections are separated by generous fluid block padding (roughly 3–10rem), not by dividers. The intro paragraph indents off the statement's left edge at wide sizes (up to 30%) and returns flush at 52rem and below.

List rows are a three-column baseline grid (name 5fr, description 6fr, host 2fr; 2.5rem column gap). At 52rem and below they stack to one column with the host left-aligned. Header is name left, email right, wrapping when tight.

## Elevation & Depth

Flat. No shadows, no tonal bands. Separation is space first, hairline rule second.

**The Flat Sheet Rule.** Nothing lifts off the paper; there is one surface.

## Shapes

Square everywhere. Structure is 1px horizontal hairlines in `rule`. The only curve is the 2px radius on the focus outline.

## Components

### Link (signature)
Every link is ink text with a moss line at the baseline (2px, 0.12em below the text, wrapping per line). On hover and focus the line slides up until its centre exactly bisects a lowercase o, striking through the text. The stop is measured per font from the bottom of the padding box (descent + o centre + 0.12em padding): `--o-mid: 0.653em` for IBM Plex Mono, `0.5935em` for Archivo, with `line-height: normal` on the link so the box is the font's own height even inside flex and grid. The move takes 0.4s over 0.4s on the system ease (`cubic-bezier(0.16, 1, 0.3, 1)`). Reduced motion drops the transition.

### List Row
A whole-row link between hairline rules (one above the list, one below each row). Archivo title-size name carrying the 3px moss line, mono description, small mono host right-aligned. Hovering or focusing anywhere on the row strikes through the name only.

### Header
Archivo name at left, mono email at right; both carry the standard link line.

### Closing Mail Link
The call to action: the email in enlarged mono with the standard link line. The 404 page reuses it for its single link home.

### Footer
Small mono over a hairline rule: GitHub link at left, copyright at right.

### Focus
Links show keyboard focus exactly as they show hover: the moss line rises to the strike-through, with no outline. Any other focusable element gets a 2px ink outline at 4px offset, 2px radius.

## Do's and Don'ts

### Do:
- **Do** set every surface on paper with ink text; reach for moss only as a link line.
- **Do** let lists of named, linked work carry content: one link per row, separated by hairline rules.
- **Do** use the one ease (`cubic-bezier(0.16, 1, 0.3, 1)`) for state changes and drop transitions under reduced motion.
- **Do** cap measure: statements at 13–14ch, paragraphs at 44–58ch.

### Don't:
- **Don't** add cards, photos, icons, shadows, tonal bands or rounded containers. The only images are the exploded-diagram illustrations below.
- **Don't** set text, fills or rules in moss.
- **Don't** use Archivo below 800 or for running text, or Plex Mono for headings.
- **Don't** replace the rising underline with a color or opacity hover.

## Illustration

Each list row may carry one exploded-diagram illustration, after the blueprint "exploded view" convention: the product pulled apart into its layers, stacked back along a shallow oblique axis.

- **Form:** layers stand in vertical planes and step back up and to the right (panel width runs 18° down-right, depth runs 14° up-right), which spreads the stack into a 16:9 frame. The front layer is what the user starts with; each layer behind it is what the product adds.
- **Frames:** every layer is framed. A layer is either one rounded slab or a bento of a few rounded tiles with a 6-unit gutter; alternate the two so the stack doesn't read as a row of identical cards. Frames hide what is behind them through SVG masks.
- **Guides:** four dashed alignment lines join the layer corners and run 28 units past the front and back layers. Each guide is split at every layer depth, so a segment passes in front of the frames behind it and is hidden only by the frames in front of it.
- **Ink:** strokes only, no fills, transparent ground, so the image works on any background. The file draws in black; the page sets the stroke to `ink`.
- **Stroke weights (viewBox about 616 × 347):** frame edge 1.5, slab thickness edge and drawn objects 1, emphasis bars 2.4, hairlines 0.6, guides 0.6 dashed `1.5 2.5`.
- **Minimal marks, no text.** Headlines are bars, body copy is a few hairlines, people are a head circle over a shoulder arc, reference sources are a globe, time is an arrowed axis with ticks and nodes.
- **Placement:** inline SVG, so its lines can animate. Add `<span class="list__art">{% include art/<name>.svg %}</span>` as the last child of the row link and `class="has-art"` on the `li`. On desktop it sits in the first column under the name (max 30rem, 16:9) and the description spans both grid rows; at 52rem and below it drops to full width after the row's text.
- **Rest and hover:** at rest the whole drawing shows at 28% opacity. On row hover or keyboard focus an ink copy draws itself in over it, 0.9s per layer (`--draw`) on `cubic-bezier(0.65, 0, 0.35, 1)`, each layer starting 0.1s (`--stagger`) after the one in front of it starts. The dotted guides draw left to right, dash by dash: each guide segment draws alongside the frame it runs into. Leaving the row erases the ink copy the same way. Reduced motion turns transitions off, so the ink copy appears and disappears without animating.
- **Source:** `_tools/explode.py` draws every illustration. A scene is a list of `Panel`s (depth, offset in the shared plane, size, corner radius) with marks in panel-local coordinates; the renderer sorts by depth, masks, pads the viewBox to 16:9, prefixes ids with the scene name, and emits a pale base group plus a duplicated ink copy (real markup, since transitions inside `<use>` are unreliable in Safari). Drawn paths carry `pathLength="1"`; each layer group and guide segment carries `--i`, its depth rank, which the CSS turns into a delay. Guide dashes are separate subpaths so they draw in order. Run `python3 _tools/explode.py backstory _includes/art/backstory.svg`.

Backstory (`_includes/art/backstory.svg`), front to back: the news article (one frame); the reference layer (bento: text, globe, info box); the timeline (one frame); the people (bento: one large portrait, two small).
