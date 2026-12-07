---
name: Курсова 2026 · coursework archive
description: A finished child-psychology coursework laid out on a clean page of a squared Ukrainian exercise book.
colors:
  paper: "#f4f6f8"
  grid: "rgba(110, 138, 190, 0.17)"
  card: "#ffffff"
  ink: "#1b2340"
  ink-soft: "#4d5a80"
  blue-ink: "#1d2b8f"
  blue-wash: "rgba(29, 43, 143, 0.1)"
  red-pencil: "#c8333b"
  margin-rule: "rgba(216, 67, 74, 0.55)"
  hairline: "rgba(27, 35, 64, 0.12)"
  hairline-strong: "rgba(27, 35, 64, 0.3)"
  paper-dark: "#0e1220"
  grid-dark: "rgba(140, 160, 230, 0.075)"
  card-dark: "#151a2b"
  ink-dark: "#e4e8f3"
  ink-soft-dark: "#98a2c0"
  blue-ink-dark: "#a3b3ff"
  blue-wash-dark: "rgba(163, 179, 255, 0.12)"
  red-pencil-dark: "#ff7d83"
  margin-rule-dark: "rgba(255, 125, 131, 0.32)"
  hairline-dark: "rgba(228, 232, 243, 0.1)"
  hairline-strong-dark: "rgba(228, 232, 243, 0.28)"
typography:
  display:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "clamp(36px, 4.6vw, 58px)"
    fontWeight: 560
    lineHeight: 1.04
    letterSpacing: "-0.025em"
    fontVariation: '"opsz" 72'
  figure:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "clamp(72px, 8vw, 104px)"
    fontWeight: 600
    lineHeight: 0.95
    letterSpacing: "-0.04em"
    fontFeature: '"tnum"'
  headline:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "clamp(28px, 3vw, 38px)"
    fontWeight: 560
    lineHeight: 1.1
    letterSpacing: "-0.025em"
    fontVariation: '"opsz" 48'
  title:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "20px"
    fontWeight: 560
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  row-title:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "clamp(22px, 2.4vw, 30px)"
    fontWeight: 520
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  lede:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 400
    lineHeight: 1.55
  body:
    fontFamily: "Allo, Golos Text, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0.01em"
    fontFeature: '"tnum"'
rounded:
  bar: "4px"
  inner: "10.67px"
  card: "16px"
  pill: "999px"
  ring: "50%"
spacing:
  cell: "24px"
  xs: "8px"
  sm: "12px"
  md: "24px"
  lg: "48px"
  xl: "72px"
  section: "96px"
  card-pad: "24px"
  card-gap: "24px"
  gutter: "168px"
components:
  button-primary:
    backgroundColor: "{colors.blue-ink}"
    textColor: "{colors.paper}"
    typography: "{typography.body}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "48px"
  button-secondary:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "48px"
  chip-button:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.pill}"
    padding: "0 10px"
    height: "32px"
  card:
    backgroundColor: "{colors.card}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "{spacing.card-pad}"
  origin-ring:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.ring}"
    size: "48px"
  origin-ring-ai:
    backgroundColor: "transparent"
    textColor: "{colors.blue-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.ring}"
    size: "48px"
  nav-link:
    textColor: "{colors.ink-soft}"
    typography: "{typography.body}"
---

# Design System: Курсова 2026 · coursework archive

## Overview

**Creative North Star: "The Squared Exercise Book"**

The site is a clean page of a Ukrainian school exercise book in squares: a cool white-blue sheet ruled with a 24px pale-blue grid, one red margin line down the left, headings written in blue ink, and the teacher's red pencil kept for the few places where something deserves a mark. Everything a reader needs (the question, the method, the corpus, the results) sits to the right of that margin rule, the way a student writes inside the lines. Numbers, codes and page references are set in mono, like figures copied neatly into the cells.

Density is calm and academic, not dashboard-tight: one generous column of text (58–68ch), white squircle cards with hairline borders for the few things that are objects (the key finding, a material's origin, a dataset), and charts drawn straight onto the grid with no card around them. The child-media subject never becomes cartoon styling; the warmth comes from the notebook, not from illustration. At night the sheet turns night-navy, the grid dims to a whisper, the ink softens and the red pencil turns coral.

The world rejects the generic white academic project page and the cream editorial look; its material is the squared notebook and nothing else.

**Key Characteristics:**
- 24px square grid as the page ground, with charts and tables snapping to it.
- One red margin rule at a fixed gutter; page references live to its left.
- Blue ink for headings, the primary action and data marks; near-navy ink for reading.
- Red pencil for marks only: the hand-drawn ring, threshold lines, zero/low values, wavy underlines, current-position ticks.
- Origin encoded by ring line-style: solid human, dotted hybrid, dashed (and blue) AI.
- Allo for all text, JetBrains Mono for codes, figures and labels.
- Squircle white cards on hairlines; no drop shadows.
- Bilingual by toggle (uk default, en), both languages present in the markup.

## Colors

A cool, low-chroma paper-and-ink palette with exactly two inks: blue for writing, red for marking.

### Primary
- **Blue Ink** (`blue-ink` / `blue-ink-dark`): headings h1 and h2, the primary button fill, solid chart bars and columns, the AI origin ring, selection highlight, focus outline, the high value in tables, the active material in the corpus rail. It is the student's pen: it writes, it never corrects.
- **Blue Wash** (`blue-wash` / `blue-wash-dark`): the translucent tint behind the video "screen" tile and the light hatch strokes in the parents' columns.

### Secondary
- **Red Pencil** (`red-pencil` / `red-pencil-dark`): the teacher's correction colour. It draws the ring around the 0 / 22 figure, the dashed threshold and chance lines in charts, zero and low values, wavy underlines on a surprising outcome, the inline `0 %` mark in prose, the "reveal" action in the test-yourself mode, the 4px dot under the current nav item and the underline of the selected citation tab.
- **Margin Rule** (`margin-rule` / `margin-rule-dark`): the translucent red of the single 2px vertical margin line. It is a separate, softer value so the rule reads as printed, not as a mark.

### Neutral
- **Squared Paper** (`paper` / `paper-dark`): page background, text on blue fills, the knock-out behind column value labels.
- **Grid Blue** (`grid` / `grid-dark`): the 1px lines of the 24px squares on the page, inside chart tracks and column areas, and at 12px inside the video screen tile.
- **Card White** (`card` / `card-dark`): squircle cards, the secondary button, the toggle track.
- **Notebook Ink** (`ink` / `ink-dark`): body text, h3, the human origin ring, table figures.
- **Faded Ink** (`ink-soft` / `ink-soft-dark`): secondary prose, nav links at rest, mono labels, counters, margin notes, the blind-mode ring.
- **Hairline** (`hairline` / `hairline-dark`) and **Hairline Strong** (`hairline-strong` / `hairline-strong-dark`): every divider, card border and chart axis. Strong is for axes, chart top rules, button borders and hover borders.

### Named Rules
**The Two Inks Rule.** Blue writes, red marks. Blue may fill (bars, the primary button, the active rail code); red never fills an area, never colours a heading and never becomes a button background.

**The Red Pencil Rule.** Red is a stroke or a small sign: the margin rule, a hand-drawn ring, a dashed threshold, a zero or low value, a wavy underline, a 4px current-position dot or a 2px tab underline. If a red element is wider than a line, it is wrong.

## Typography

**Display Font:** Allo (with Golos Text, system-ui)
**Body Font:** Allo (with Golos Text, system-ui)
**Label/Mono Font:** JetBrains Mono (with ui-monospace)

**Character:** One variable grotesque with full Cyrillic carries everything, written lowercase-leaning and slightly tight like careful handwriting set in type; the mono is the squared-paper arithmetic, reserved for codes, figures, counters and references.

### Hierarchy
- **Display** (560, clamp(36px, 4.6vw, 58px), 1.04, opsz 72): page titles in blue ink, balanced wrapping.
- **Figure** (600, clamp(72px, 8vw, 104px), 0.95, tabular): the one key number in the finding card, in blue ink, circled in red.
- **Headline** (560, clamp(28px, 3vw, 38px), 1.1, opsz 48): section titles in blue ink.
- **Title** (560, 20px, 1.3): h3 in notebook ink; chart titles, conclusions, card headings.
- **Row title** (520, clamp(22px, 2.4vw, 30px), 1.2): the large link rows that lead to the paper, literature and data.
- **Lede** (400, 19px, 1.55, max 58ch): the paragraph under a title; 17px on phones.
- **Body** (400, 17px, 1.6): reading text, max 68ch; long tale text runs at 19px/1.75 within 64ch.
- **Label** (400, 12px mono, 1.5, +0.01em, tabular): codes, bylines under titles, captions, table headers, counters, margin notes. Never uppercase.

### Named Rules
**The Mono Is Arithmetic Rule.** JetBrains Mono appears only where something is counted, coded or cited: material codes, percentages, page references, list counters, table heads, the byline under a title. Prose and headings never switch to mono.

**The Lowercase Hand Rule.** Titles and actions are written in sentence or lower case ("до результатів", "pdf"); no uppercase tracking anywhere.

## Layout

The page is a sheet, not a centred column. The body background draws a 24px square grid (offset −1px so lines fall on cell edges); a 2px red margin rule runs the full page height at `--gutter` from the left (168px, 96px under 1100px, 28px under 600px). All content wraps start 24px to the right of the rule (14px on phones), with a 48px right padding (16px on phones) and a max width of 1180px plus the gutter. Nothing but margin notes crosses to the left of the rule.

Rhythm is built on the 24px cell: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 72 / 96px, and nothing in between (4 only inside label stacks). Every inner page opens the same way: the «на головну» crumb (or the corpus rail on material pages) 24px below the top, then the page head with 48px above and below (32px on phones), then sections of 48px top and 72px bottom, then the footer 72px away. A heading sits 48px above the content it introduces. Spacing lives in the stylesheet only; the generator writes no inline margins or paddings. Sections are 96px tall-padded (64px on phones) and separated by a single hairline. The hero is a 7fr / 4fr grid with a 72px gap, bottom-aligned, collapsing to one column under 1100px. Card grids run in 3, 2 or 1 columns (corpus items 3→2→1; recommendations, datasets and two-up blocks 2→1 under 860px). Charts align to the grid: bar rows are 48px (two cells), tracks are 24px with 24px vertical grid lines, column areas carry horizontal 24px lines from the baseline.

Breakpoints: 1100px (gutter shrinks, hero stacks, margin notes hide, origin card unsticks), 860px (nav collapses into a menu button, two-up grids stack, facts go 2-up), 600px (gutter 28px, body 16px, column charts turn into horizontal bars).

### Named Rules
**The Inside-the-Lines Rule.** Content lives right of the red margin rule. The only things allowed in the margin are margin notes: a chapter or page reference from the paper (e.g. "розд. III · с. 23"), mono 12px, right-aligned against the rule, hidden under 1100px. A margin note is a citation, never a category label or a heading kicker.

**The Snap-to-Cell Rule.** Chart geometry is a multiple of the 24px cell: row heights, track heights and gridline spacing. A chart that floats off the grid breaks the notebook.

## Elevation & Depth

Flat. There are no drop shadows anywhere in the build. Depth comes from three things only: hairline borders (cards, dividers, axes), the white card sitting on the grey-blue squared paper, and the sticky header, which is 82% paper over a 10px backdrop blur with a hairline beneath. Inset 1.5px outlines (`box-shadow: inset`) appear only as the stroke of hatched chart marks and legend swatches; they draw an edge, not a lift.

### Named Rules
**The Paper Doesn't Float Rule.** Cards lie on the page. Hover is shown by a darker hairline and at most a 1–2px nudge, never by a shadow.

## Shapes

Two families of form. Containers are squircles, and radius is one knob: `--r-card` (16px) for every container (cards, corpus tiles, the material sheet, the AI note) and `--r-inner` (two thirds of it) for anything nested inside a card (the video screen tile, the sheet's video block, the code segments), both multiplied by 1.5 where the browser supports `corner-shape: squircle` so the visible curvature stays similar. Every element with the 1.5x radius is listed in the one `corner-shape` rule; that radius without the squircle shape reads too round. Controls are full pills (999px): buttons, chip buttons, the copy button, the toggle track, the skip link. Origin codes are perfect circles. Chart bars end in a 4px rounded cap on their growing end only, flat at the axis.

Line style carries meaning. The origin ring is solid for human-made material, dotted (2px) for hybrid and dashed (and blue) for AI. In charts, hatching (−45°, 3px stroke / 3–4px gap) marks the second series: AI in the bar chart, parents in the paired columns; the dashed red line marks chance or a threshold. Dashed hairlines also mark a "limits" card and the note under the key finding.

### Named Rules
**The Ring Speaks Origin Rule.** Solid ring = human, dotted ring = hybrid, dashed blue ring = AI, at every scale (32, 48, 112px). In test-yourself mode every ring drops to solid faded ink until the reader reveals it.

**The Hatch Needs a Key Rule.** Hatching means "the other series" in a given chart, and its meaning is set per chart. Every hatched chart carries a legend or key naming what the hatch is.

## Components

### Buttons
- **Shape:** full pill (999px), 48px tall, 22px side padding, 10px gap to a 16px stroked inline SVG icon.
- **Primary:** blue ink fill, paper-coloured text, Allo 500 16px. One per action group ("до результатів", "дивитися", "завантажити pdf").
- **Secondary:** card white with a strong hairline border, notebook ink text.
- **Hover / Focus:** secondary darkens its border to ink and lifts 1px (0.2s, cubic-bezier(0.2, 0.8, 0.2, 1)); primary brightens 8%. Focus is a 2px blue outline at 3px offset site-wide.
- **Inline meta:** a mono count can ride inside a button ("52 с.") at 70% opacity.

### Chips (header tools)
- **Style:** 32px pill, transparent, hairline border, mono 500 12px. Used for the uk/en switch (the active language in ink, the other in faded ink) and the sun/moon theme toggle.
- **State:** hover strengthens the border only.

### Cards / Containers
- **Corner Style:** squircle `--r-card` 16px (×1.5 with corner-shape support); nested boxes use `--r-inner`.
- **Background:** card white on squared paper.
- **Shadow Strategy:** none; see Elevation & Depth.
- **Border:** 1px hairline; the "limits" card switches to a dashed strong hairline on transparent.
- **Internal Padding:** one value, `--pad`: 24px (one cell) for every card, tile and the material sheet; 16px on phones. Cards in a grid sit `--gap` apart (24px, 16px on phones).

### Navigation
- **Header:** sticky 64px bar, mono brand label left, Allo 15px links right in faded ink, ink on hover; the current page gets a 4px red dot 8px below its label. Then the language and theme chips.
- **Mobile:** under 860px the links collapse behind a menu chip into a full-width stacked list on paper, 17px, separated by hairlines.
- **Corpus rail:** on material pages, a wrapping row of 32px origin rings for all 15 materials, split into videos and tales by a 1px rule; the current one is filled blue.

### Origin Ring (signature)
A circle with the material code (V1–V6, T1–T9) in mono at its centre. 48px with a 1.5px stroke in lists (the landing corpus and the hub tiles alike), 112px (72px on phones) beside a material title, 32px in the rail and legend. Line style encodes origin per The Ring Speaks Origin Rule.

### Finding Card (signature)
The one card in the hero: the key figure ("0 / 22") at figure size in blue ink, circled by a hand-drawn red SVG ring with a round-capped 2.2px non-scaling stroke, a mono caption, one sentence, and a mono source note above a dashed hairline citing section and page.

### Grid Charts (signature)
Charts sit on the grid with no card: a strong hairline on top, 24px padding, a title and key in the head. Horizontal bar rows (name / track / mono value), paired educator/parent columns 240px tall (vertical bars become horizontal under 600px), a dashed red threshold or chance line, values in mono 11–13px knocked out on paper. Tables use mono right-aligned figures, blue for the high value and red for the low.

### Test-Yourself Toggle
A 40×24 pill switch with a 16px knob that turns blue when on. On, it hides every origin label, neutralises every ring and adds a red underlined "reveal" link per item.

### Link Rows
Full-width rows separated by hairlines: a large row title, a faded description, and a 20px arrow. On hover the row slides 12px right and turns blue (0.3s).

### Language and theme
Every text node exists in both languages as sibling spans marked `data-l="uk"` / `data-l="en"`; the root `data-lang` hides the other. Theme follows the system unless the reader picks one (`data-theme` on the root), and both themes are full token sets.

### Motion
Entrances only, and only as ink: bars grow from the axis (1.1s, cubic-bezier(0.16, 1, 0.3, 1), 90ms stagger), columns rise (1s, 70ms stagger), the red ring draws itself (1.2s, cubic-bezier(0.65, 0, 0.35, 1), 0.4s delay). All three run only under `prefers-reduced-motion: no-preference` and only when the element enters view; without them, everything is already drawn.

## Do's and Don'ts

### Do:
- **Do** keep the 24px grid as the page ground in both themes and snap chart rows, tracks and gridlines to it.
- **Do** keep one red margin rule at the gutter (168 / 96 / 28px) and place all content to its right.
- **Do** write headings and the primary action in blue ink; read in notebook ink.
- **Do** use red only as a stroke or small sign: margin rule, hand-drawn ring, dashed threshold, zero/low value, wavy underline, current-position dot or tab underline.
- **Do** encode origin with ring line-style (solid human, dotted hybrid, dashed blue AI) and explain it with a ring legend where the corpus is first listed.
- **Do** give every hatched chart a key that names the hatched series.
- **Do** set codes, figures, counters and page references in JetBrains Mono 12px; set everything else in Allo.
- **Do** put margin notes only for chapter or page references, right-aligned against the rule, hidden under 1100px.
- **Do** ship every string in both uk and en spans and every colour in both themes.
- **Do** gate entrance animations behind `prefers-reduced-motion: no-preference` and keep content visible without them.

### Don't:
- **Don't** fill an area, a heading or a button with red.
- **Don't** put drop shadows on cards or buttons; depth is hairlines and the white card on paper.
- **Don't** wrap charts in cards; they are drawn on the page.
- **Don't** use mono for prose or headings, or set any label in uppercase with tracking.
- **Don't** place category labels or kickers above headings; the margin holds only page references.
- **Don't** turn the child-media subject into cartoon styling, illustration or playful colour.
- **Don't** drift toward a generic white academic project page or a cream editorial page.
