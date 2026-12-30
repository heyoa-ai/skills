---
name: quick-poster
description: One strong poster, cover or flyer as a vector file and a picture, in a few minutes. Use for event posters, gig and festival posters, book and album covers, announcements and flyers where the words must be exact.
license: MIT
---

# Quick poster

One idea, drawn once, corrected once. The scripts handle fonts, print texture, fitting words to a box and checking that everything can be read, so your work is the idea and the composition. The way of finding the idea comes from [antialgorithm](https://github.com/mankidev/antialgorithm) by mankidev (MIT).

**Budget: about 8 steps and at most 2 looks at a picture.** Do not search the web, install a browser, build mock-ups of several ideas, or zoom into corners. If something looks wrong twice, take it out.

## 1. Set up (one command)

```bash
rm -rf poster-work && mkdir poster-work && cd poster-work && cp <this folder>/*.py . && python3 -m pip install -q fonttools resvg_py pillow skia-pathops && head -16 kit.py && head -22 poster.py && cat example.py
```

Read this output and nothing else.

## 2. Find the idea

Write these four lines before any code, and keep to them:

1. **Default:** the poster anyone would make for this. (Music festival: crowd silhouettes, stage beams, neon on black. Bake sale: cupcake, pastel bunting.) None of it goes on the poster.
2. **Fact:** the one thing in the brief that is true only here: a place, a material, a sound, a rule, an odd detail.
3. **Lead:** one big thing that shows the fact, and *what happens to the name because of it*. The name should be part of the picture: standing in it, bent by it, cut by it, holding it up, made of it. If you could swap the name without changing the picture, think again.
4. **Method and colours:** how it would have been made, taken from the subject (screen print, cut paper, stencil on concrete, blueprint, thermal receipt, LED board, x-ray), and 2 or 3 colours from the real place, with one that is unexpected. Not black with neon, not cream paper with one accent, unless the subject is exactly that.

## 3. Compose

- **One thing is huge.** The name or the lead takes at least half of the poster and reaches or crosses an edge on purpose. The date and place are the second size. Everything else is small print, in one block. Three sizes, no more.
- **Not centred by habit.** Put the weight on one side, at the bottom, or on a slope, and leave one real empty area.
- **At most 2 fonts** by id from [fontsource.org](https://fontsource.org). Loud: `anton`, `bebas-neue`, `league-gothic`, `archivo-black`, `bowlby-one`, `rubik-mono-one`, `alfa-slab-one`, `big-shoulders-display`. Strange: `climate-crisis`, `bungee`, `monoton`, `syne`, `unbounded`, `nabla`. Hand: `permanent-marker`, `caveat-brush`, `rock-salt`. Old: `abril-fatface`, `playfair-display`, `unifrakturcook`, `rye`. Small print: `archivo`, `oswald`, `barlow-condensed`, `space-mono`, `work-sans`.
- Only facts from the brief. Never make up a date, a price, a line-up, a sponsor or a web address. If the date is missing, leave it out and say so.
- **Draw simply.** Large flat shapes with one texture beat detailed scenes. No people, faces, hands, crowds or instruments built from circles. Show them by what they leave behind, or not at all.

## 4. Draw it in one file

Write `poster_run.py` like `example.py`, the whole poster in one go, then run it. Back to front: ground, big shapes, name, what covers the name, small print, grain.

- `p.words(..., w=, h=)` stretches the name into a box, so it always fits. Say the box you want instead of trying font sizes.
- Let big shapes run past the edge by 10. Things that stop exactly at the edge leave a pale seam.
- Texture has one home: `dots` for print and light, `hatch` for ink and shade, `rough` for cut or stamped edges, `grain` once over all. Two of them, not four.
- Small print is `p.para`, all in one size. `p.words` is for the name and the date line.
- A word that is only texture (an echo, a reflection) gets `must=False`, and no other texture runs across it.
- Say a thing once: no sticker, stamp or stain that repeats what the words already say.
- Every shape must be nameable by someone who has not read your notes. If it needs explaining, leave it out.
- Give small print a calm patch: nothing textured behind it.
- For something the kit does not draw, use `p.raw("<svg parts>")`. A new curve is `stroke([(x,y),...], width)` or `poly([...])` from a small loop.

## 5. Look once, correct once

`finish()` lists words that run off, overlap or cannot be read. Fix all of these first. Then look at `look.png` **once** and ask for everything together:

> Poster for [brief]. What is the first thing you see, and what do you think it is? Can every word be read, also in the small version on the right? Name anything that looks broken, accidental, crowded or unfinished, with its place. What one change would make it stronger?

Make **all** corrections in one edit and run again. Look a second time only if you moved or redrew something large. Then stop: a reviewer asked again will always name something new, and small changes after that make it worse, not better.

## 6. Show it

Give the picture (`final.png`) first, then two sentences: the idea and why it belongs to this event. Mention `final.svg` for printing at any size, and anything that was missing in the brief. Offer one next step, such as a square version for social media.
