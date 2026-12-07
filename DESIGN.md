---
name: arn0ld87 profile README
description: A GitHub profile drawn as a transit network map, three lines for three kinds of visitor.
colors:
  light-ground: "#FFFFFF"
  light-ink: "#111827"
  light-ink2: "#4B5565"
  light-l1: "#0B63CE"
  light-l2: "#00875F"
  light-l3: "#C8500A"
  light-on-line: "#FFFFFF"
  dark-ground: "#0D1117"
  dark-ink: "#EEF0F5"
  dark-ink2: "#A3A9B8"
  dark-l1: "#4D9BFF"
  dark-l2: "#2BC48A"
  dark-l3: "#FF8552"
  dark-on-line: "#0D1117"
  notice: "#FFD400"
  notice-ink: "#111827"
  case: "#070B14"
typography:
  display:
    fontFamily: "Fira Sans"
    fontSize: "54px"
    fontWeight: 600
  display-narrow:
    fontFamily: "Fira Sans"
    fontSize: "46px"
    fontWeight: 600
    lineHeight: 1.04
  headline:
    fontFamily: "Fira Sans"
    fontSize: "44px"
    fontWeight: 600
    fontFeature: "tnum"
  headline-narrow:
    fontFamily: "Fira Sans"
    fontSize: "36px"
    fontWeight: 600
    fontFeature: "tnum"
  title:
    fontFamily: "Fira Sans"
    fontSize: "22px"
    fontWeight: 600
  title-narrow:
    fontFamily: "Fira Sans"
    fontSize: "17px"
    fontWeight: 600
  body:
    fontFamily: "Fira Sans"
    fontSize: "22px"
    fontWeight: 500
  body-narrow:
    fontFamily: "Fira Sans"
    fontSize: "17px"
    fontWeight: 500
    lineHeight: 1.41
  label:
    fontFamily: "Fira Sans"
    fontSize: "20px"
    fontWeight: 500
  label-narrow:
    fontFamily: "Fira Sans"
    fontSize: "16px"
    fontWeight: 500
rounded:
  terminus: "2px"
  plate: "6px"
  badge: "8px"
  badge-narrow: "7.2px"
  case-narrow: "12px"
  case: "14px"
  line-bend: "18px"
  portrait: "28px"
spacing:
  plate-pad-narrow: "12px"
  plate-pad: "14px"
  label-gap-narrow: "20px"
  label-gap: "24px"
  notice-inset-narrow: "20px"
  notice-inset: "28px"
components:
  line-badge-1:
    backgroundColor: "{colors.light-l1}"
    textColor: "{colors.light-on-line}"
    rounded: "{rounded.badge}"
    size: "40px"
  line-badge-2:
    backgroundColor: "{colors.light-l2}"
    textColor: "{colors.light-on-line}"
    rounded: "{rounded.badge}"
    size: "40px"
  line-badge-3:
    backgroundColor: "{colors.light-l3}"
    textColor: "{colors.light-on-line}"
    rounded: "{rounded.badge}"
    size: "40px"
  line-badge-1-dark:
    backgroundColor: "{colors.dark-l1}"
    textColor: "{colors.dark-on-line}"
    rounded: "{rounded.badge}"
    size: "40px"
  station:
    backgroundColor: "{colors.light-ground}"
    size: "15px"
  interchange:
    backgroundColor: "{colors.light-ground}"
    width: "22px"
    height: "36px"
  notice-plate:
    backgroundColor: "{colors.notice}"
    textColor: "{colors.notice-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.plate}"
    padding: "0 14px"
    height: "40px"
  figures-plate:
    backgroundColor: "{colors.notice}"
    textColor: "{colors.notice-ink}"
    rounded: "{rounded.case}"
    padding: "{spacing.notice-inset}"
    height: "172px"
  photo-case:
    backgroundColor: "{colors.case}"
    rounded: "{rounded.case}"
---

# Design System: arn0ld87 profile README

All sizes in this file are SVG user units of the composition they belong to (880 wide or 400 wide), not CSS pixels. The token values are the constants in `assets/build.py`; that file is the source of truth and this document describes it.

## Overview

**Creative North Star: "Liniennetz"**

The profile is a transit network map drawn straight on the page ground: paper by day, night network in dark theme. Three lines stand for three kinds of visitor (employers, self-hosters, learners), every repository is a station, the person stands at the interchange Leipzig, and each line ends at a terminus that is the visitor's next step. Each README section opens with the strip map of its line; the activity figures hang on one yellow notice plate.

The system is wayfinding, so it is exact and flat: solid strokes, ringed stations, numbered badges, sentence-case type. Its liveliness comes from the three line colours and the single yellow plate, not from effects. It was chosen against two things: the dark hacker dashboard with badge wall and stat cards, and the bullet-list bio.

**Key Characteristics:**
- Line strokes at 0, 45 and 90 degrees only, 10 units wide, round caps, filleted bends.
- Three line colours, two inks, one yellow. Nothing else is coloured except the photos.
- No surface behind the map. The graphics sit on GitHub's own canvas colour.
- All text inside the graphics is outlined paths; all body text is real Markdown.
- Every graphic is composed twice, for the wide and the narrow column.

### Platform constraints (verified on github.com)

- GitHub strips `style`, `class` and `<script>` from README HTML. Layout tools are Markdown, `<picture>`, `<img>`, `align`, `width` and `<br clear>`.
- SVGs load as images. They cannot fetch web fonts or any external reference, so text is shaped with HarfBuzz and written as outlines, and photos are embedded as base64 JPEG. CSS and animation inside the SVG file do run.
- `<picture>` with `<source media>` works for both `prefers-color-scheme` and `max-width`.
- An `<a>` wrapped around a `<picture>` keeps its `href`.

### Generation

- `.venv/bin/python assets/build.py` writes all 19 SVGs. `--fetch` refreshes the figures first (needs `gh`), `--preview` writes a contact sheet to `assets/_render/`. Dependencies: `assets/requirements.txt` (fontTools, uharfbuzz).
- Figures: `assets/data/stats.json`. Contributions are read from the public profile calendar (API total as fallback), commits, pull requests, issues and repositories from the GraphQL API. The build also rewrites the figures in the README alt text.
- Fonts: Fira Sans SemiBold and Medium under the SIL OFL; files and `OFL.txt` in `assets/fonts/`.
- Rasters: `assets/src/README.md` lists the three JPEG crops with their ffmpeg commands. The originals (`assets/alex-hero-figure.png`, `assets/alex-avatar.jpg`) were already in the repository and are the owner's own images.

## Colors

Signal colours on a neutral ground, each in a day and a night value; the yellow is the only colour that ignores the theme.

### Primary
- **Linie 1 blue** (`light-l1` / `dark-l1`): Infrastruktur. The straight backbone of the map and the strip of section 1.
- **Linie 2 green** (`light-l2` / `dark-l2`): Lokal statt Cloud. The diagonal line and the strip of section 2.
- **Linie 3 vermilion** (`light-l3` / `dark-l3`): Lernen. The vertical line and the strip of section 3.

### Secondary
- **Notice yellow** (`notice`) with **notice ink** (`notice-ink`): the plate "Offen für Angebote" and the figures plate. Identical in both themes; a notice does not change with the time of day.

### Neutral
- **Ground** (`light-ground` / `dark-ground`): GitHub's own canvas colours. Used only as the fill of station rings and interchanges, so they punch a hole in the line. Never painted as a background.
- **Ink** (`light-ink` / `dark-ink`): name, station names, destinations, station outlines.
- **Second ink** (`light-ink2` / `dark-ink2`): the role line under the name, nothing else.
- **On-line** (`light-on-line` / `dark-on-line`): the numeral on a line badge. White by day, ground-dark at night.
- **Case** (`case`): backing behind the photos, matched to the photo's own black.

### Named Rules
**The Line Colour Rule.** A line colour means that line and its audience. It is never used for emphasis, decoration or a different category.

**The One Yellow Rule.** Yellow appears only as a notice plate with black type: once in the hero, once for the figures.

**The Checked Contrast Rule.** `check_contrast` runs on every build and fails it below 4.5:1 for text and badge numerals and 3:1 for line strokes against the ground. A new colour value ships only if the build passes. The lowest current pair is 4.5:1 (white on Linie 2 green, light theme).

## Typography

**Display Font:** Fira Sans SemiBold (600), outlined
**Body Font:** Fira Sans Medium (500), outlined
**Page text:** GitHub's own Markdown rendering, not controlled here

**Character:** A signage sans, set in sentence case with its default spacing. Two weights carry the whole hierarchy: SemiBold for names, destinations, figures and plates, Medium for stations and captions.

### Hierarchy
- **Display** (600, 54; narrow 46 on two lines, 48 leading): the name.
- **Headline** (600, 44; narrow 36, tabular figures): the numbers on the figures plate.
- **Title** (600, 22; narrow 17, strip terminus 20/17, plate heading 22/19, plate 20/17): destinations, termini, plate text.
- **Body** (500, 22; narrow 17 on 24 leading, second ink): the role line under the name.
- **Label** (500, 21 in the hero, 20 in strips and plate; narrow 16, date 15): station names and figure captions. In the narrow strips the names are turned 45 degrees upward.

### Named Rules
**The Minimum Size Rule.** No text below 20 units in an 880-wide composition and none below 15 in a 400-wide one. In a 324 px phone column 15 units is 12.2 px; the floor is 11 px rendered.

**The Outline Rule.** Text in a graphic is always shaped by `Face.draw` and written as a path. No `<text>` element, no `font-family`, no embedded font.

**The Sentence Case Rule.** Names and labels are written as they are spelled (`homelab`, `Skill-Archiv`). No uppercase, no added letter-spacing.

## Layout

Every graphic exists as two compositions, not one scaled drawing.

| Graphic | Wide | Narrow | Themes |
|---|---|---|---|
| Hero map (`netz-*`) | 880 x 512 | 400 x 644 | light, dark |
| Line strips (`linie-N-*`) | 880 x 76 | 400 x 144 to 168 | light, dark |
| Figures plate (`betrieb-*`) | 880 x 172 | 400 x 344 | one, same in both |
| Portrait (`portrait.svg`) | 240 x 240, shown at 112 px | same | one |

- **Switching:** `<picture>` serves the narrow file at `(max-width: 600px)` and the dark file at `(prefers-color-scheme: dark)`; the source order is narrow-dark, narrow, dark, then the light wide `<img>` fallback. Images are `width="100%"`.
- **Wide hero:** name and role top left, map below, photo case full height on the right (x 668 to 880). Line 1 runs straight to its badge beside the case, with the yellow plate under its terminus.
- **Narrow hero:** name on two lines, role on two lines, plate, a small photo case top right, then the same network redrawn in portrait proportions.
- **Strips:** badge at the left, stations evenly spaced, a terminus bar and the terminus name at the right. Wide: names centred under the stations. Narrow: names slanted above the line, terminus name below; the height follows the longest name.
- **Figures plate:** five figures in a row at 170-unit pitch (wide) or a two-column grid at 188 by 76 (narrow), under a heading and a 2-unit rule.
- **Page:** hero linked to the contact page, three sentences of Markdown, then one section per line (strip, repository list, "Endstation" link), the figures, the contribution snake, and the contact section with the portrait floated right.
- **Label offsets:** station names sit 24 units from the line centre (narrow 20).

## Elevation & Depth

Flat. No shadows, no blur, no gradients, no layering by tone. Order is the only depth: lines 2 and 3 are drawn first, line 1 on top, stations and interchanges above the lines, badges above everything.

**The Complete Map Rule.** Motion happens once: on load the hero lines draw in over 1.1 s (`cubic-bezier(.22,1,.36,1)`, lines 2 and 3 delayed by 0.12 s and 0.24 s) on top of a static copy of themselves at 35% opacity. Stations, names and badges never move, so every frame shows the whole map. `prefers-reduced-motion` switches the animation off. Strips, plate and portrait are static. The contribution snake is the output of an existing third-party workflow (`.github/workflows/snake.yml`), kept at the owner's request; it is the only looping element and is not part of this system.

## Shapes

- **Lines:** polylines at 0, 45 and 90 degrees, stroke 10, round caps and joins, bends filleted at 18 (14 on the tight double bend of line 3).
- **Stations:** circles, radius 7.5 (narrow 7), ground fill, ink outline 4.
- **Interchanges:** upright pills 22 by 36, fully rounded, ground fill, ink outline 4, spanning the lines they join.
- **Line badge, the signature:** a square with a 20% corner radius (40 units, radius 8; narrow 36), filled with the line colour, numeral at 65% of the badge size.
- **Plates:** rounded rectangles, radius 6 for the small plate, 14 (narrow 12) for the figures plate.
- **Photo case:** clipped rectangle, radius 14 (narrow 12; portrait 28 of 240).
- **Terminus bar:** 8 by 28 (narrow 26), radius 2, in the line colour.

No borders around graphics, no dividers except the one rule on the figures plate.

## Components

### Line (`route`)
A coloured stroke through a list of points. In the hero it takes a class (`a`, `b`, `c`) and is emitted twice: the faint static copy and the drawing copy. In strips it is a single static stroke.

### Station and interchange (`station`, `interchange`)
A station is one repository or topic and always carries a name in ink. An interchange marks where lines meet (Leipzig, Blog).

### Line badge (`badge`)
Marks the terminus of a line in the hero and the start of its strip. The same number, colour and section heading ("Linie 1: Infrastruktur") tie map, strip and Markdown together.

### Notice plate (`plate`)
Yellow, black SemiBold type, height twice the type size, horizontal padding 14 (narrow 12). One per hero.

### Figures plate (`stats_wide`, `stats_narrow`)
The yellow notice at full column width: heading, date, rule, five figures with captions, all in notice ink. Figures use tabular numerals and German thousands separators.

### Photo case (`photo_case`)
A clipped, dark-backed frame holding an embedded JPEG crop: the full figure in the hero, the portrait in the contact section. The photo is the only place where other colours appear.

### Strip map (`strip_wide`, `strip_narrow`)
Badge, line, stations, terminus bar, terminus name. The whole image is one link to the line's terminus (contact anchor, repository list, blog).

### Markdown around the graphics
German, first person, no direct address pronoun in running text, sentence case. Repository names are bold links followed by a colon and one or two plain sentences. Every section ends with "Endstation:" and one link. Every image has an alt text that names the line, its stations and its terminus; the figures plate's alt text carries the numbers and the date.

## Do's and Don'ts

### Do:
- **Do** change graphics in `assets/build.py` and rebuild; never edit an SVG by hand.
- **Do** build every new graphic as a wide and a narrow composition, and in both themes if it uses ink or line colours.
- **Do** take colours from `THEMES`, `NOTICE`, `NOTICE_INK` and `CASE`, and let `check_contrast` cover any pair you add.
- **Do** keep text at or above 20 units (880 wide) and 15 units (400 wide).
- **Do** give every image an alt text that carries the same information as the graphic.
- **Do** keep any content readable without animation and with `prefers-reduced-motion`.
- **Do** record the source and the command for every raster in `assets/src/README.md`.

### Don't:
- **Don't** add a fourth line colour or any other accent. A new line needs a new audience and a new section, not just a new hue.
- **Don't** add cards, panels or backgrounds behind content. The two yellow plates and the photo cases are the only filled surfaces.
- **Don't** add shields-style badges, tech-logo rows or third-party stat, streak or trophy images. The rounded-square line badge is the only badge. The snake is the one agreed exception.
- **Don't** set uppercase, letter-spaced labels above headings or anywhere else.
- **Don't** use glows, shadows or gradients.
- **Don't** draw a line at any angle other than 0, 45 or 90 degrees.
- **Don't** add a second animation or anything that loops.
- **Don't** reference external fonts, images or stylesheets from an SVG, and do not rely on `style` or `class` in the README.
- **Don't** theme the yellow plate; it is the same file in light and dark.
