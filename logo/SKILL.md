---
name: quick-logo
description: Three logo concepts for a business, product or project in a few minutes, on one sheet, with clean vector files. Use when someone asks for a logo, wordmark, monogram, seal, app icon or brand mark.
license: MIT
---

# Quick logo

Three different ideas, drawn once, corrected once, shown on one sheet. The scripts do the letters, circles, sizes, sheet and files, so your work is the ideas. Built on the method of [logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) by kaankiziltug (MIT); go there for critique, redesign and full brand systems.

**Budget: about 8 steps and at most 2 looks at a picture.** Do not search the web, install a browser, study reference logos or draw variants of one shape to compare. A third correction never paid off: simplify the idea instead.

## 1. Set up (one command)

```bash
rm -rf logo-work && mkdir logo-work && cd logo-work && cp <this folder>/*.py . && python3 -m pip install -q fonttools resvg_py pillow skia-pathops && cat kit.py | head -16 && cat example.py
```

`kit.py` draws, `sheet.py` lays out and exports, `example.py` is a finished run for another business. Read these two outputs and nothing else.

## 2. Decide before you draw

If the name and what they do are known, do not ask anything. Write down, in your head or in one short note:

- **Three words** the brand should feel like, and the **clichés** of its trade (bakery: wheat ear, rolling pin, chef hat; dogs: paw, bone; law: scales, gavel, column; homes: roof; tech: hexagon, node graph, swoosh). The symbol in A is none of them. Look instead at what happens in the work: the lead, the muddy boot, the key, the letter through the door, the first sip.
- **Three ideas of different kinds.** Each fits in one sentence and belongs to this name only:
  - **A symbol**: one object from their world, or two things in one shape, or a letter that is also an object. Build it from *one shape repeated by a rule*: 3 to 7 parts.
  - **B wordmark**: the name in one well-chosen face with *one* thing changed: a letter cut, joined, swapped for a shape, or stood on something. Change a whole letter or the line under the word. Its `small` must still be the whole idea, not a letter beside a loose line. Do not hang small drops or dots on a letter, they always look like a mistake.
  - **C** whichever suits them: a seal for things that get stamped or printed, a monogram for a long name, a badge for a club.
- **Two fonts** from [fontsource.org](https://fontsource.org) by id. Character first: `fraunces`, `dm-serif-display`, `playfair-display`, `abril-fatface`, `young-serif`, `gloock` (warm, old); `archivo-black`, `anton`, `bebas-neue`, `oswald`, `league-gothic` (loud, working); `syne`, `unbounded`, `space-grotesk`, `bricolage-grotesque`, `familjen-grotesk` (new, odd); `outfit`, `sora`, `manrope`, `jost` (calm, geometric); `caveat-brush`, `pacifico`, `lobster` (hand). Seals and taglines: `oswald`, `archivo`, `barlow-condensed`.

## 3. Draw all three in one file

Write `concepts.py` like `example.py`: all three concepts, black, in one go. Then `python3 concepts.py`.

How to draw things that work:

- **Plants**: one `leaf` or `half_leaf`, turned 25 to 40°, mirrored with `flip`, stacked in 3 to 4 pairs with a clear gap, on a `rect` stem. `join(*[join(move(turn(leaf(46,18),32),5,-i*30), move(turn(leaf(46,18),-32),-5,-i*30)) for i in range(4)])`
- **Suns, flowers, gears**: `around(move(shape, 0, -distance), n)`.
- **Water, fields, hills, sound**: 3 rounded `rect`s or `stroke`s whose length or height changes evenly.
- **Buildings, tools, cups, boats**: 2 to 4 plain blocks from the side, no perspective.
- **Animals, people, hands**: avoid, unless a profile of 3 to 5 shapes does it.
- **Letter as object**: `text("J", ...)` large, then cover or extend one part with a shape in the same thickness.
- **A hole**: `cut(circle(0,0,50), leaf(...), stroke(...))` takes shapes out cleanly, also where they overlap. `ring` and `arc_band` have theirs already. White on top of black is not a hole.
- The two things in one shape must both be recognised without the caption. If only you can see the second one, draw the first one well.
- An app icon is the mark on its `colour` tile, which the sheet draws.
- Every gap and every thin part is at least 1/20 of the height of the mark. Same thickness everywhere. Angles from 0, 15, 30, 45, 60, 90.
- Words in a seal: the outer ring is about 1.35 × the radius of the words, and the ring line never touches them. Keep the top line under 14 letters.

`sheet()` shows each concept large, with its lockup, at 64, 32 and 16 px, and white on one brand `colour` that you choose for each. It writes `logos/concepts.png` and an SVG for each mark, letters already as shapes.

## 4. Look once, correct once

Fix whatever the script prints first. Then look at `logos/concepts.png` **once** and ask for everything together:

> Logo sheet for [name], [what they do]. For A, B and C: what does the symbol look like at first glance, in three words? Name anything that touches, collides, sits off centre, is misread as another letter or object, or vanishes at 16 px. Which is strongest?

Make **all** corrections in one edit and run again. If a symbol was misread, do not adjust it, replace it with a simpler shape from the list above. Look a second time only if you changed a shape. Then stop and show it. Do not make zoomed pictures of details: a detail that needs a zoom is taken out.

## 5. Show it

Give the picture `logos/concepts.png` first, then for each concept its name and one sentence, your recommendation with the reason, and one honest weakness. Say that the files are vector SVGs in `logos/`, and that a trademark search is still theirs to do. End with one question: which direction, and shall you add a full set of colours, spacing rules and icon files for it?

The full palette, icons and guidelines come after they choose. Then use the original skill's `export_variants.py`.
