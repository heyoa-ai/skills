# A finished run for another brief: "Salt Line, a cold-water swimming race on 4 October, Crane Beach". Read how it is built, never reuse its idea.
# Default: a wave and a swimmer's silhouette. Instead: the tide gauge on the pier. The name stands in the water, and the water covers its feet.
from kit import *
from poster import *

p = Poster(400, 600, ground="#e8503a")
sea = rough(poly([(-10, 372), (90, 366), (210, 377), (320, 368), (410, 374), (410, 610), (-10, 610)]), 1.4)

# the lead: a gauge that fills the height, its marks closer the deeper you go
for i in range(17): p.put(rough(rect(26, 40 + i * 33, 60 if i % 4 == 0 else 30, 9 if i % 4 == 0 else 5), .9), "#1c1b2e")
name = p.words("SALT", "anton", 400, x=112, y=44, w=262, h=164, fill="#fff4e0", edge=.8)
p.words("LINE", "anton", 400, x=112, y=226, w=262, h=164, fill="#fff4e0", edge=.8)
p.put(sea, "#1c1b2e", .93)
p.dots(sea, "#e8503a", step=9, size=lambda u, v: .75 * (1 - v) ** 2.2, angle=12)
p.put(rect(100, 442, 282, 130), "#1c1b2e")
p.words("SUNDAY 4 OCTOBER", "anton", 400, x=112, y=456, w=250, fill="#fff4e0")
p.para("A cold-water swimming race. 1,500 metres along the pier at Crane Beach.", "archivo", 600, 15, x=112, y=502, w=262, fill="#ffb8a8")
p.grain(.1)
p.finish("final.svg")
