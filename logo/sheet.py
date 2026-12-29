"""Puts finished concepts on one sheet and writes the logo files. Use it from concepts.py:

  from kit import *
  from sheet import Concept, sheet
  a = Concept("A", "The Stamp", "One sentence about the idea.", mark=d1, lockup=d2)      # paths from kit, black on white
  sheet("Juniper & Rye", "Small sourdough bakery, Portland", [a, b, c], pick="A")

mark: the symbol alone, or the wordmark when it stands alone. lockup: symbol and name together (optional).
small: a simpler drawing for 32 px and less. A wordmark needs one: its first letter with the same change in it.
colour: one brand colour, dark enough for white on top. It is only used on the small tile.
"""
import re
from dataclasses import dataclass
from pathlib import Path
from kit import box, fit, move, rect, text, join


@dataclass
class Concept:
    key: str
    name: str
    idea: str
    mark: str
    lockup: str = ""
    small: str = ""
    colour: str = "#111"


def wrap(s, width, size):
    lines, now = [], ""
    for word in s.split():
        trial = (now + " " + word).strip()
        b = box(text(trial, "inter", 400, size))
        if b[2] > width and now: lines.append(now); now = word
        else: now = trial
    return lines + [now]


def file(path, d, pad=.06):
    x0, y0, x1, y1 = box(d); p = max(x1 - x0, y1 - y0) * pad; w, h = x1 - x0 + 2 * p, y1 - y0 + 2 * p
    Path(path).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}"><path d="{move(d, p - x0, p - y0)}"/></svg>\n')


def thin(d, px):
    """Can the drawing still be read at px pixels? Counts what the pixels keep, needs resvg_py and Pillow."""
    try:
        import io, resvg_py
        from PIL import Image, ImageChops
    except ImportError:
        return 0
    def shot(size):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="{size}" height="{size}"><rect width="100" height="100" fill="#fff"/><path d="{fit(d, 96, 96, 50, 50)}"/></svg>'
        return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("L")
    big, little = shot(320), shot(px).resize((320, 320), Image.BICUBIC)
    lost = ImageChops.difference(big, little).point(lambda v: 255 if v > 110 else 0)
    ink = sum(big.point(lambda v: 1 if v < 128 else 0).getdata())
    return sum(1 for v in lost.getdata() if v) / max(1, ink)


def sheet(title, brief, concepts, pick="A", out="logos"):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    W, pad, gap = 1500, 50, 24; n = len(concepts); cw = (W - 2 * pad - (n - 1) * gap) / n; H, top = 860, 140
    g, warn = [], []
    put = lambda d, fill="#111": g.append(f'<path d="{d}" fill="{fill}"/>')
    put(move(text(title, "inter", 700, 34), pad, 62)); put(move(text(brief, "inter", 400, 18), pad, 98), "#666")
    for i, c in enumerate(concepts):
        x, mid = pad + i * (cw + gap), pad + i * (cw + gap) + cw / 2
        chosen = c.key == pick
        g.append(f'<rect x="{x}" y="{top}" width="{cw}" height="{H - top - pad}" rx="14" fill="#fff" stroke="{"#111" if chosen else "#ddd"}" stroke-width="{3 if chosen else 1.5}"/>')
        put(fit(c.mark, cw - 110, 230, mid, top + 155))
        if c.lockup: put(fit(c.lockup, cw - 120, 70, mid, top + 335))
        at = x + 34
        for px in (64, 32, 16):
            put(fit(c.small if c.small and px < 64 else c.mark, px, px, at + px / 2, top + 440)); put(move(text(f"{px} px", "inter", 400, 11), at, top + 495), "#999"); at += px + 34
        g.append(f'<rect x="{x + cw - 134}" y="{top + 405}" width="100" height="70" rx="8" fill="{c.colour}"/>'); put(fit(c.small or c.mark, 76, 50, x + cw - 84, top + 440), "#fff")
        put(move(text(f"{c.key} · {c.name}", "inter", 700, 21), x + 34, top + 552))
        if chosen: put(move(text("Recommended", "inter", 600, 13), x + 34, top + 574), "#0a7a4b")
        for j, l in enumerate(wrap(c.idea, cw - 70, 15)): put(move(text(l, "inter", 400, 15), x + 34, top + 600 + j * 21), "#555")
        b = box(c.mark)
        if (b[2] - b[0]) < 2.2 * (b[3] - b[1]) and thin(c.small or c.mark, 32) > .3: warn.append(f'{c.key}: too fine for 32 px. Fewer or thicker parts, or give small= a simpler drawing (a wordmark may ignore this)')
        if (b[2] - b[0]) >= 2.2 * (b[3] - b[1]) and not c.small: warn.append(f'{c.key}: a wordmark cannot be read at 32 px. Give small= its first letter, with the same change in it')
        file(out / f"{c.key.lower()}-mark.svg", c.mark)
        if c.lockup: file(out / f"{c.key.lower()}-lockup.svg", c.lockup)
        if c.small: file(out / f"{c.key.lower()}-small.svg", c.small)
    Path(out / "concepts.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="#f6f6f4"/>{"".join(g)}</svg>')
    try:
        import resvg_py
        (out / "concepts.png").write_bytes(bytes(resvg_py.svg_to_bytes(svg_path=str(out / "concepts.svg"))))
    except ImportError:
        print("no resvg_py here: make concepts.png from concepts.svg with your screenshot tool")
    print("wrote", ", ".join(sorted(p.name for p in out.glob("*.*")))); print("\n".join(warn) or "small sizes hold")
    if warn: print("Fix these before you look at the picture."); return
    note = Path(".looks"); n = int(note.read_text()) + 1 if note.exists() else 1; note.write_text(str(n))
    print({1: "Look at logos/concepts.png once now, ask for everything together, and make all corrections in one edit.",
           2: "Second clean version. Look once more only if a shape changed, then show it."}.get(n, f"This is version {n}. Stop here and show it. If one detail still looks wrong, remove that detail."))


def lockup(mark, name, tagline="", stacked=False):
    """mark beside or above the name. name and tagline are paths from text()."""
    n = box(name); h = n[3] - n[1]
    words = move(name, -n[0], -n[1])
    if tagline:
        t = box(tagline); words = join(words, move(tagline, -t[0] + (((n[2] - n[0]) - (t[2] - t[0])) / 2 if stacked else 0), h - t[1] + h * .32))
    b = box(words)
    if stacked:
        m = (b[2] - b[0]) * .55; return join(fit(mark, m, m, (b[0] + b[2]) / 2, -m / 2 - h * .45), words)
    m = (b[3] - b[1]) * 1.35; mb = box(mark); wide = m * (mb[2] - mb[0]) / (mb[3] - mb[1])
    return join(fit(mark, wide, m, -wide / 2 - h * .45, (b[1] + b[3]) / 2), words)
