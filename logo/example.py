# A finished run: three kinds of mark for "North Pier Coffee", a harbour roastery. Read it for how marks are built, never reuse its ideas.
from kit import *
from sheet import Concept, sheet, lockup

name = text("North Pier", "archivo-black", 400, 60, tracking=-1)
tag = text("COFFEE ROASTERS", "archivo", 600, 17, tracking=3.4)

# A symbol: three pier posts, and their reflection cut into waves. One shape, repeated by a rule.
posts = join(*[rect(-60 + i * 48, -80 - i * 26, 24, 80 + i * 26) for i in range(3)])
waves = join(*[rect(-72 + i * 10, 14 + i * 20, 144 - i * 20, 9, 4.5) for i in range(3)])
pier = join(posts, waves)

# B wordmark: the name does the work, with one thing changed. The i stands in water: its foot is cut into two waves.
word = join(text("north", "archivo-black", 400, 78, tracking=-2), move(text("pier", "archivo-black", 400, 78, tracking=-2), 0, 66),
            move(join(rect(0, 0, 214, 7, 3.5), rect(24, 14, 166, 7, 3.5)), 4, 96))

# C seal: words round a ring, the symbol in the middle.
seal = join(ring(0, 0, 130, 7), ring(0, 0, 84, 3), arc_text("NORTH PIER", "archivo-black", 400, 27, r=97, tracking=4),
            arc_text("COFFEE ROASTERS", "archivo", 600, 16, r=97, side="bottom", tracking=3), fit(pier, 90, 100, 0, 0))

sheet("North Pier", "Harbour coffee roastery. Plain, sturdy, early in the morning.", [
    Concept("A", "Posts and tide", "Three pier posts rising, the water repeats them.", pier, lockup(pier, name, tag), colour="#0f3d4c"),
    Concept("B", "Waterline", "The name stands in the water like the pier does.", word, small=join(text("n", "archivo-black", 400, 78), move(join(rect(0, 0, 46, 7, 3.5), rect(8, 14, 30, 7, 3.5)), 3, 10)), colour="#c2452d"),
    Concept("C", "Sack stamp", "A one-ink seal for sacks, cups and lids.", seal, small=pier, colour="#3b2a20"),
], pick="A")
