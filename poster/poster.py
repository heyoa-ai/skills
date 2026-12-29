"""A poster as layers of paths. The canvas is always covered, words are shapes, and finish() checks the result.

  from kit import *
  from poster import Poster
  p = Poster(400, 600, ground="#0d1b2a")
  p.put(path, "#e63946", opacity=1, clip=path)          a filled shape
  p.words("UNDERPASS", "anton", 400, x=20, y=20, w=360, fill="#fff")      as wide as w; or h= for a height, or both to stretch into the box
      align="left|middle|right" inside w; angle= turns it; slant= leans it; must=False for words that are only texture
  p.para("Two nights, 12 and 13 June", "inter", 600, 14, x=20, y=560, w=200, fill="#fff")       small print, wraps; every line the same size; \\n starts a new line
  p.dots(region, "#fff", step=8, size=lambda u,v: u)     halftone; size 0..1 by place, u,v from 0 to 1 across the region
  p.hatch(region, "#000", step=6, width=1.5, angle=45, wobble=.5)
  p.grain(.12)                                          paper or sensor grain over everything, once, near the end
  rough(path, 1.2)                                      broken, hand-cut or badly printed edge
  p.finish("final.svg")
"""
import math, random, re
from pathlib import Path
from kit import *
from kit import _transform
from fontTools.pens.basePen import BasePen

random.seed(7)


class _Points(BasePen):
    def __init__(self): super().__init__(None); self.runs = []
    def _moveTo(self, p): self.runs.append([p])
    def _lineTo(self, p): self.runs[-1].append(p)
    def _curveToOne(self, a, b, c):
        x0, y0 = self.runs[-1][-1]; n = max(3, min(24, int((math.dist((x0, y0), a) + math.dist(a, b) + math.dist(b, c)) / 5)))
        for i in range(1, n + 1):
            t = i / n; u = 1 - t
            self.runs[-1].append((u**3*x0 + 3*u*u*t*a[0] + 3*u*t*t*b[0] + t**3*c[0], u**3*y0 + 3*u*u*t*a[1] + 3*u*t*t*b[1] + t**3*c[1]))


def points(d):
    pen = _Points(); parse_path(d, pen); return pen.runs


def rough(d, amount=1.2, step=6):
    out = []
    for run in points(d):
        pts, new = run + [run[0]], []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.dist((x0, y0), (x1, y1)) / step))
            for i in range(n): new.append((x0 + (x1 - x0) * i / n + random.gauss(0, amount / 2), y0 + (y1 - y0) * i / n + random.gauss(0, amount / 2)))
        if len(new) > 2: out.append(poly(new))
    return " ".join(out)


def inside(runs, x, y):
    hit = 0
    for run in runs:
        for (x0, y0), (x1, y1) in zip(run, run[1:] + run[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: hit += 1 if y1 > y0 else -1
    return hit != 0


class Poster:
    def __init__(self, w=400, h=600, ground="#111", title=""):
        self.title = title; self.w, self.h, self.parts, self.defs, self.said, self.n = w, h, [f'<rect width="{w}" height="{h}" fill="{ground}"/>'], [], [], 0

    def raw(self, svg): self.parts.append(svg)

    def _clip(self, clip):
        if not clip: return ""
        self.n += 1; self.defs.append(f'<clipPath id="c{self.n}"><path d="{clip}"/></clipPath>'); return f' clip-path="url(#c{self.n})"'

    def put(self, d, fill, opacity=1, clip=None):
        self.parts.append(f'<path d="{d}" fill="{fill}"{f" opacity=\"{opacity}\"" if opacity != 1 else ""}{self._clip(clip)}/>'); return d

    def words(self, s, family, weight=700, x=0, y=0, w=None, h=None, fill="#fff", align="left", tracking=0, angle=0, slant=0, must=True, edge=0, clip=None, draw=True):
        d = text(s, family, weight, 100, tracking); b = box(d); bw, bh = b[2] - b[0], b[3] - b[1]
        kx = w / bw if w else h / bh; ky = h / bh if h else kx
        if w and h and not .6 < kx / ky < 1.7: print(f'"{s}": stretched {kx / ky:.1f} times. Pick a wider or narrower font for this box')
        d = _transform(d, (kx, 0, -math.tan(math.radians(slant)) * ky, ky, x - b[0] * kx, y - b[1] * ky))
        if not w and align != "left": got = box(d); d = move(d, -(got[2] - got[0]) * (.5 if align == "middle" else 1))
        if angle: got = box(d); d = turn(d, angle, (got[0] + got[2]) / 2, (got[1] + got[3]) / 2)
        if edge: d = rough(d, edge, 5)
        if must: self.said.append((s, d, fill, len(self.parts)))
        if draw: self.put(d, fill, clip=clip)
        return d

    def para(self, s, family, weight=500, size=14, x=0, y=0, w=300, fill="#fff", align="left", leading=1.35, tracking=0):
        lines, now = [], ""
        for word in s.replace("\n", " \n ").split(" "):
            if word == "\n": lines.append(now); now = ""; continue
            trial = (now + " " + word).strip()
            if box(text(trial, family, weight, size, tracking))[2] > w and now: lines.append(now); now = word
            else: now = trial
        for i, l in enumerate(lines + [now]):
            d = text(l, family, weight, size, tracking); long = box(d)[2]
            d = move(d, x + {"left": 0, "middle": (w - long) / 2, "right": w - long}[align], y + size * .75 + i * size * leading)
            self.said.append((l, d, fill, len(self.parts))); self.put(d, fill)
        return y + (len(lines) + 1) * size * leading

    def dots(self, region, fill, step=8, size=lambda u, v: .5, angle=20, shape=None, opacity=1):
        runs, (x0, y0, x1, y1), out = points(region), box(region), []
        c, s, cx, cy = math.cos(math.radians(angle)), math.sin(math.radians(angle)), (x0 + x1) / 2, (y0 + y1) / 2
        step = max(step, math.sqrt((x1 - x0) * (y1 - y0) / 2500)); reach = int(math.hypot(x1 - x0, y1 - y0) / step / 2) + 1
        for i in range(-reach, reach + 1):
            for j in range(-reach, reach + 1):
                x, y = cx + (i * c - j * s) * step, cy + (i * s + j * c) * step
                if x0 <= x <= x1 and y0 <= y <= y1 and inside(runs, x, y):
                    r = max(0, min(1, size((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)))) * step * .62
                    if r > .35: out.append(move(shape(r), x, y) if shape else f"M{x-r:.2f} {y:.2f}a{r:.2f} {r:.2f} 0 1 0 {2*r:.2f} 0a{r:.2f} {r:.2f} 0 1 0 {-2*r:.2f} 0Z")
        return self.put(" ".join(out), fill, opacity)

    def hatch(self, region, fill, step=6, width=1.5, angle=45, wobble=.5, opacity=1):
        x0, y0, x1, y1 = box(region); cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, math.hypot(x1 - x0, y1 - y0) / 2; lines, t = [], -r
        step = max(step, r / 80)
        while t < r:
            lines.append(turn(stroke([(-r + 2 * r * k / 12, t + random.gauss(0, wobble)) for k in range(13)], width * random.uniform(1 - wobble * .4, 1 + wobble * .4)), angle)); t += step * random.uniform(1 - wobble * .3, 1 + wobble * .3)
        self.put(move(" ".join(lines), cx, cy), fill, opacity, clip=region)

    def grain(self, strength=.12, size=.8):
        self.defs.append(f'<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{size}" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  1.6 0 0 0 -.55"/></filter>')
        self.parts.append(f'<rect width="{self.w}" height="{self.h}" filter="url(#grain)" opacity="{strength}"/>')

    def svg(self, parts=None, extra=""):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}"><title>{self.title or (self.said[0][0] if self.said else "Poster")}</title>'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.parts if parts is None else parts)}{extra}</svg>')

    def finish(self, file="final.svg"):
        Path(file).write_text(self.svg()); wrong = []
        for i, (s, d, fill, at) in enumerate(self.said):
            b = box(d); edge = min(b[0], b[1], self.w - b[2], self.h - b[3])
            big = b[3] - b[1] > self.h * .08
            if big and edge > -.06 * (b[3] - b[1]): pass          # large words may touch or cross the edge a little
            elif edge < 0: wrong.append(f'"{s}" runs off the poster by {-edge:.0f}')
            elif edge < self.w * .025: wrong.append(f'"{s}" is only {edge:.0f} from the edge')
            if (b[3] - b[1]) < self.h * .011: wrong.append(f'"{s}" is too small to read')
            for t, e, *_ in self.said[i + 1:]:
                c = box(e)
                if min(b[2], c[2]) - max(b[0], c[0]) > 1 and min(b[3], c[3]) - max(b[1], c[1]) > 1: wrong.append(f'"{s}" and "{t}" overlap')
        try:
            import io, resvg_py
            from PIL import Image, ImageChops, ImageStat
            shot = lambda svg, k=2: Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, zoom=k)))).convert("RGB")
            light = lambda c: sum(w * ((v / 255 / 12.92) if v / 255 <= .03928 else ((v / 255 + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), c))
            full = shot(self.svg())
            for s, d, fill, at in self.said:
                b = [int(v * 2) for v in box(d)]; b = (max(0, b[0]), max(0, b[1]), min(self.w * 2, b[2] + 1), min(self.h * 2, b[3] + 1))
                if b[2] <= b[0] or b[3] <= b[1]: continue
                mask = shot(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}"><rect width="100%" height="100%"/><path d="{d}" fill="#fff"/></svg>').convert("L").crop(b)
                part = full.crop(b); on = ImageStat.Stat(part, mask.point(lambda v: 255 if v > 200 else 0)); off = ImageStat.Stat(part, mask.point(lambda v: 255 if v < 40 else 0))
                if not on.count[0] or not off.count[0]: continue
                a, z = sorted((light(on.mean), light(off.mean))); ratio = (z + .05) / (a + .05)
                if ratio < (2.5 if d and box(d)[3] - box(d)[1] > self.h * .08 else 3.5): wrong.append(f'"{s}" is hard to read, contrast {ratio:.1f}. Something covers it or its colour is too close to what is behind')
            full.save(str(Path(file).with_suffix(".png")))
            small = full.resize((max(1, self.w // 4), self.h // 4)); side = Image.new("RGB", (self.w * 2 + 40 + small.width, self.h * 2), "#888"); side.paste(full, (0, 0)); side.paste(small, (self.w * 2 + 20, 20)); side.save("look.png")
            print("look.png shows the poster and its small size")
        except ImportError:
            print("no resvg_py here: make the picture with your screenshot tool")
        kb = Path(file).stat().st_size // 1024
        if kb > 900: wrong.append(f"{kb} KB is heavy: larger step in dots or hatch, or less rough()")
        print("\n".join(wrong) or f"no faults, {kb} KB")
        if wrong: print("Fix these before you look at the picture."); return
        note = Path(".looks"); n = int(note.read_text()) + 1 if note.exists() else 1; note.write_text(str(n))
        print({1: "Look at look.png once now, ask for everything together, and make all corrections in one edit.",
               2: "Second clean version. Look once more only if something large moved, then show it."}.get(n, "This is version %d. Stop here and show it; asking again always finds something new, not something better." % n))
