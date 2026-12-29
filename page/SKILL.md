---
name: quick-page
description: A designed one-page website in about ten minutes, for a small business, product, event, person or project, as plain HTML that opens anywhere. Use when someone asks for a landing page, website, home page or link page and has no existing design.
license: MIT
---

# Quick page

One page, written once, corrected once. A script brings the design system, fonts and photographs, so your work is the content and the composition. The design system is [Hallmark](https://github.com/Nutlope/hallmark) by its contributors (MIT); use it directly for redesigns, app screens and longer projects.

**Budget: about 12 steps and at most 3 looks at a picture.** Do not read Hallmark's own instructions or reference files, run its linter, install or start a browser, search the web for pictures, or hand the page to a reviewer. This file replaces all of that.

## 1. Decide

Do not ask anything if you know what the page is for. One sentence each:

- **Job**: the one thing a visitor should do (book, visit, buy, sign up, attend, hire).
- **Signature**: the strongest real thing in the request, shown big on the first screen: the place, the product, the price, the opening hours, a sentence.
- **Theme**, by feel:
  - quiet, handmade, stay, food: `atelier` `loom` `garden` `solstice` (light), `hedgerow` `spore` `kiln` (dark)
  - printed, direct, local, event: `broadside` `carnival` `formwork` `newsprint` `piste` `editorial`
  - friendly, family, playful: `sticker` `hum` `squeeze` `halftone` `werkstatt`
  - product, software, service: `coral` `cobalt` `ink` `grid` `studio` (light), `rim` `console` `midnight` (dark)
  - fashion, culture, portfolio: `specimen` `manifesto` `darkroom` `riso` `terrazzo`

## 2. Prepare (one command)

```bash
THEME=garden JOB=visit bash <this folder>/start.sh site editorial "the request in one line" "bread oven" "flour hands" "shop front"
```

3 to 5 photo subjects, each one or two plain words for a thing or a material ("beach", "wooden table"), never a place name. It prints the theme, a dealt layout, the tokens, and a numbered list of photographs. For software and services with nothing to photograph use `MATERIAL=words` and no subjects.

Choose 2 to 4 by their descriptions and fetch them:

```bash
python3 <this folder>/photos.py site 3 8 12
```

You may look at `photos.jpg` once, to check mood and crop. **Then the choice is final**: no second theme, no second search, no trying out other pictures. If only one photograph fits, use one, and let the words and the price list carry the rest. The user's own pictures always win.

## 3. Write the whole page

Write `site/index.html` and `site/styles.css` in one step. In the head, in this order: `fonts.css`, `tokens.css`, `base.css`, `styles.css`.

**First screen** (must fit 1280 × 800 and a phone): a headline of 7 words or fewer, one sentence, one main action, and the signature. Name and 2 to 4 links on top.

**Then 4 to 6 sections**, each showing something the request gave you, each with a different shape: a price list as a ruled table, hours beside a picture, one large sentence, two uneven columns, a row of steps only if there really are steps. End with how to do the job (address, email, times) and a footer with the photo credits. Up to 450 words in all.

Rules that keep it from looking generated:

- Colours, fonts, sizes and spaces only from the tokens. Wrap content in `.container`. `grid-template-columns` with `minmax(0, 1fr)`.
- Mostly left aligned. No row of three equal cards, no card in a card, no icons or emoji as decoration, no small label above headings, no gradient backgrounds, no pills or dots as ornament.
- Photographs: `<figure data-slot="hero" style="aspect-ratio: 4/3"><img src="images/..." alt="..." width height></figure>`. Big ones, 2 to 4 in all. `data-slot` brings the theme's colour treatment. If text must sit on a photograph, put a solid panel behind it.
- One style for the main button, at least 44 px high. Links look like links.
- **Never invent** facts: reviews, numbers, names, prices, addresses. If something needed is missing, use `<span class="fill">your phone number</span>` with a dashed underline, two at most, and list them when you hand over, not on the page. Do not write notes to the user into the page.
- Library photographs show a mood, not the user's real place. Do not caption them as if they did, and use none with a face: visitors would take a stranger for the owner. Something that clearly belongs to another trade, country or time is worse than no photograph.
- Phone, under 40rem: one column, order stays sensible, tables stay readable.

## 4. Look once, correct once

Take one review picture of `site/index.html`. In HEYOA: the `page_screenshot` tool with `mode: review`, one picture with desktop and phone together and a list of the faults a script can find. Do not take separate pictures of the first screen or the phone. Elsewhere: your own screenshot tool at 1280 and 390 px.

Fix the listed faults first, all in one edit. Then look at the picture **once** and ask for everything together:

> Desktop and phone view of a page for [brief]. Is it clear within three seconds what this is and what to do? Name every place where something overlaps, is cut off, is hard to read, leaves an empty hole, or repeats the shape of the section before it. Which section is weakest, and what one change would lift it?

Make all corrections in one edit and take a second picture. Look at it only to confirm. A third round is allowed for something broken, never for taste. A reviewer asked again will always name something new; that is not a reason to continue.

## 5. Hand over

Say in two or three sentences what the page does and where it is (`site/index.html`; the folder works on any web host). List what is still theirs to fill in, and which photographs are stand-ins. Offer one next step: putting it online, or swapping in their own pictures.
