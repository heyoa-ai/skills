"""Drawing kit: every shape and every letter becomes an SVG path, so nothing depends on installed fonts.
Needs fonttools (pip install fonttools). Angles in degrees, y grows downwards.

  from kit import *
  text("Juniper", "fraunces", 700, 60)          letters as one path, baseline at 0,0
  arc_text("PORTLAND", "oswald", 600, 20, r=90) letters round a circle at 0,0 (side="top" or "bottom")
  circle(cx,cy,r) ring(cx,cy,r,thick) rect(x,y,w,h,r=0) poly([(x,y),...]) line(x1,y1,x2,y2,w) stroke([(x,y),...],w)
  leaf(length,width,sharp=.5) half_leaf(length,width) drop(length,width) arc_band(cx,cy,r,thick,a0,a1) star(n,r1,r2)
  move(d,x,y) turn(d,angle,cx=0,cy=0) scale(d,k,ky=None) flip(d,cx=0)   move, turn, resize, mirror
  fan(d,n,a0,a1) around(d,n)  copies turned evenly;  row(d,n,dx,dy)  copies in a row
  cut(d,hole1,hole2,...)  the shape with other shapes taken out (pip install skia-pathops)
  box(d) -> x0,y0,x1,y1    fit(d,w,h,cx=0,cy=0) scaled into a box and centred    join(d1,d2,...)
"""
import math, os, re, urllib.request
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.svgLib.path import parse_path

CACHE = Path(os.environ.get("TMPDIR", "/tmp")) / "kit-fonts"
_fonts = {}


def font(family, weight=700, italic=False):
    """Any open family on fontsource.org, by its id: "fraunces", "dm-serif-display", "archivo-black"."""
    key = f"{family.lower().replace(' ', '-')}-{weight}{'-italic' if italic else ''}"
    if key not in _fonts:
        CACHE.mkdir(parents=True, exist_ok=True)
        file = CACHE / f"{key}.ttf"
        if not file.exists():
            slug, style = key.rsplit(f"-{weight}", 1)[0], "italic" if italic else "normal"
            tried = [weight] + [w for w in (700, 400, 600, 800, 900, 500, 300) if w != weight]
            for w in tried:
                try:
                    url = f"https://cdn.jsdelivr.net/fontsource/fonts/{slug}@latest/latin-{w}-{style}.ttf"
                    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kit"}), timeout=20).read()
                    file.write_bytes(data)
                    if w != weight: print(f"{slug} has no weight {weight}, used {w}")
                    break
                except urllib.error.HTTPError:
                    continue
            else:
                raise SystemExit(f"No font called {slug}. Pick another id from fontsource.org, for example fraunces, oswald, archivo-black.")
        _fonts[key] = TTFont(file)
    return _fonts[key]


def _transform(d, m):
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    parse_path(d, TransformPen(pen, m))
    return pen.getCommands()


def _kerning(face):
    pairs = {}
    try:
        for table in face["GPOS"].table.LookupList.Lookup:
            for sub in table.SubTable:
                sub = getattr(sub, "ExtSubTable", sub)
                if getattr(sub, "LookupType", 0) != 2: continue
                first = sub.Coverage.glyphs
                if sub.Format == 1:
                    for g, s in zip(first, sub.PairSet):
                        for r in s.PairValueRecord:
                            if r.Value1: pairs.setdefault((g, r.SecondGlyph), getattr(r.Value1, "XAdvance", 0) or 0)
                else:
                    c1, c2 = sub.ClassDef1.classDefs, sub.ClassDef2.classDefs
                    pairs.setdefault("classes", []).append((set(first), c1, c2, sub.Class1Record))
    except (KeyError, AttributeError):
        pass
    return pairs


def _kern(pairs, a, b):
    if (a, b) in pairs: return pairs[(a, b)]
    for first, c1, c2, records in pairs.get("classes", []):
        if a in first:
            v = records[c1.get(a, 0)].Class2Record[c2.get(b, 0)].Value1
            if v and getattr(v, "XAdvance", 0): return v.XAdvance
    return 0


def _glyphs(s, family, weight, size, tracking, italic):
    face = font(family, weight, italic); cmap, glyphs, k = face.getBestCmap(), face.getGlyphSet(), size / face["head"].unitsPerEm
    if not hasattr(face, "_pairs"): face._pairs = _kerning(face)
    x, last, out = 0, None, []
    for ch in s:
        g = cmap.get(ord(ch))
        if g is None: raise SystemExit(f'{family} has no "{ch}"')
        if last: x += _kern(face._pairs, last, g) * k + tracking
        out.append((glyphs[g], x, glyphs[g].width * k)); x += glyphs[g].width * k; last = g
    return out, x, k


def text(s, family, weight=700, size=48, tracking=0, anchor="start", italic=False):
    out, width, k = _glyphs(s, family, weight, size, tracking, italic)
    dx = {"start": 0, "middle": -width / 2, "end": -width}[anchor]
    pen = SVGPathPen(font(family, weight, italic).getGlyphSet(), ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for glyph, x, _ in out: glyph.draw(TransformPen(pen, (k, 0, 0, -k, x + dx, 0)))
    return pen.getCommands()


def arc_text(s, family, weight=700, size=20, r=100, side="top", tracking=2, italic=False):
    out, width, k = _glyphs(s, family, weight, size, tracking, italic)
    cap = size * .7; radius = r if side == "top" else r + cap
    if width / radius > math.radians(300): raise SystemExit(f'"{s}" is too long for this circle: smaller size or larger r')
    pen = SVGPathPen(font(family, weight, italic).getGlyphSet(), ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for glyph, x, w in out:
        a = (x + w / 2 - width / 2) / radius
        px, py = radius * math.sin(a), -radius * math.cos(a) if side == "top" else radius * math.cos(a)
        t = a if side == "top" else -a
        c, n = math.cos(t), math.sin(t)
        # glyph space (y up) -> centre on its advance -> turn -> place
        glyph.draw(TransformPen(pen, (k * c, k * n, k * n, -k * c, px - w / 2 * c, py - w / 2 * n)))
    return pen.getCommands()


f_ = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
def join(*d): return " ".join(x if isinstance(x, str) else join(*x) for x in d if x)
def poly(p):
    # Every shape runs clockwise. Two shapes that run opposite ways would leave a hole where they overlap.
    p = list(p)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0: p.reverse()
    return "M" + "L".join(f"{f_(x)} {f_(y)}" for x, y in p) + "Z"
def rect(x, y, w, h, r=0):
    if not r: return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
    r = min(r, w / 2, h / 2); c = r * .4477
    F = f_
    return (f"M{F(x+r)} {F(y)}L{F(x+w-r)} {F(y)}C{F(x+w-c)} {F(y)} {F(x+w)} {F(y+c)} {F(x+w)} {F(y+r)}L{F(x+w)} {F(y+h-r)}C{F(x+w)} {F(y+h-c)} {F(x+w-c)} {F(y+h)} {F(x+w-r)} {F(y+h)}"
            f"L{F(x+r)} {F(y+h)}C{F(x+c)} {F(y+h)} {F(x)} {F(y+h-c)} {F(x)} {F(y+h-r)}L{F(x)} {F(y+r)}C{F(x)} {F(y+c)} {F(x+c)} {F(y)} {F(x+r)} {F(y)}Z")
def circle(cx, cy, r): return rect(cx - r, cy - r, 2 * r, 2 * r, r)
def _back(d):
    """The same outline drawn the other way round, so it cuts a hole."""
    from fontTools.pens.reverseContourPen import ReverseContourPen
    pen = SVGPathPen(None, ntos=f_); parse_path(d, ReverseContourPen(pen)); return pen.getCommands()
def ring(cx, cy, r, thick): return circle(cx, cy, r) + _back(circle(cx, cy, r - thick))
def arc_band(cx, cy, r, thick, a0, a1, steps=48):
    """Part of a ring from angle a0 to a1. 0 is up, clockwise."""
    at = lambda rr, a: (cx + rr * math.sin(math.radians(a)), cy - rr * math.cos(math.radians(a)))
    s = [a0 + (a1 - a0) * i / steps for i in range(steps + 1)]
    return poly([at(r, a) for a in s] + [at(r - thick, a) for a in reversed(s)])
def line(x1, y1, x2, y2, w):
    a = math.atan2(y2 - y1, x2 - x1); dx, dy = -math.sin(a) * w / 2, math.cos(a) * w / 2
    return poly([(x1 + dx, y1 + dy), (x2 + dx, y2 + dy), (x2 - dx, y2 - dy), (x1 - dx, y1 - dy)])
def stroke(points, w, ends=None):
    """A line of even width through points; ends=(w0,w1) tapers it."""
    left, right, n = [], [], len(points)
    for i, (x, y) in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(n - 1, i + 1)]; t = math.atan2(b[1] - a[1], b[0] - a[0])
        h = (w if not ends else ends[0] + (ends[1] - ends[0]) * i / (n - 1)) / 2
        left.append((x - math.sin(t) * h, y + math.cos(t) * h)); right.append((x + math.sin(t) * h, y - math.cos(t) * h))
    return poly(left + right[::-1])
def leaf(length, width, sharp=.5):
    """Pointed at both ends, standing on 0,0 and growing up. sharp 0 is a lens, 1 is slim at the tips."""
    a, w = length * (.18 + .22 * sharp), width * .68
    return f"M0 0C{f_(-w)} {f_(-a)} {f_(-w)} {f_(a-length)} 0 {f_(-length)}C{f_(w)} {f_(a-length)} {f_(w)} {f_(-a)} 0 0Z"
def half_leaf(length, width):
    a, w = length * .25, width * 1.33
    return f"M0 {f_(-length)}C{f_(w)} {f_(a-length)} {f_(w)} {f_(-a)} 0 0Z"
def drop(length, width):
    r = width / 2; k = r * 1.3333
    return f"M0 {f_(-length)}C{f_(r*.25)} {f_(-length*.7)} {f_(r)} {f_(-r*1.7)} {f_(r)} {f_(-r)}C{f_(r)} {f_(r-k*.75-r*.25)} {f_(r*.55)} 0 0 0C{f_(-r*.55)} 0 {f_(-r)} {f_(r-k*.75-r*.25)} {f_(-r)} {f_(-r)}C{f_(-r)} {f_(-r*1.7)} {f_(-r*.25)} {f_(-length*.7)} 0 {f_(-length)}Z"
def star(n, r1, r2): return poly([((r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / n), -(r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n)) for i in range(2 * n)])
def move(d, x, y=0): return _transform(d, (1, 0, 0, 1, x, y))
def scale(d, k, ky=None):
    ky = k if ky is None else ky; d = _transform(d, (k, 0, 0, ky, 0, 0))
    return _back(d) if k * ky < 0 else d
def flip(d, cx=0): return _back(_transform(d, (-1, 0, 0, 1, 2 * cx, 0)))
def turn(d, a, cx=0, cy=0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return _transform(d, (c, s, -s, c, cx - cx * c + cy * s, cy - cx * s - cy * c))
def fan(d, n, a0, a1): return join(*[turn(d, a0 + (a1 - a0) * i / max(1, n - 1)) for i in range(n)])
def around(d, n): return join(*[turn(d, 360 * i / n) for i in range(n)])
def cut(d, *holes):
    """The shape with the other shapes taken out of it, clean where the holes overlap each other."""
    try: import pathops
    except ImportError: raise SystemExit("cut needs one more package: pip install skia-pathops")
    a, b, out = pathops.Path(), pathops.Path(), pathops.Path()
    parse_path(d, a.getPen(glyphSet=None)); parse_path(join(*holes), b.getPen(glyphSet=None))
    pathops.op(a, b, pathops.PathOp.DIFFERENCE, fix_winding=True).draw(out.getPen(glyphSet=None))
    pen = SVGPathPen(None, ntos=f_); out.draw(pen); d = pen.getCommands()
    return d
def row(d, n, dx, dy=0): return join(*[move(d, dx * i, dy * i) for i in range(n)])
def box(d):
    pen = BoundsPen(None); parse_path(d, pen); return pen.bounds or (0, 0, 0, 0)
def fit(d, w, h, cx=0, cy=0):
    x0, y0, x1, y1 = box(d); k = min(w / max(x1 - x0, .01), h / max(y1 - y0, .01))
    return _transform(d, (k, 0, 0, k, cx - k * (x0 + x1) / 2, cy - k * (y0 + y1) / 2))
