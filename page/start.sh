#!/bin/bash
# Prepares a page folder with Hallmark's design system. usage: start.sh <folder> <genre> "<the request in one line>" "<photo subject>" ["<photo subject>" ...]
#   genre: editorial | playful | modern-minimal | atmospheric   THEME=<slug> picks the theme, JOB=<visit|book|buy|sign up|hire|join|attend|subscribe|try|listen> the purpose
set -euo pipefail
to=$1; genre=$2; ask=$3; shift 3
hm=${TMPDIR:-/tmp}/hallmark; pin=04977e15f3dfd6ee4b74c887dac3eb52665d6c92
[ -f "$hm/skills/hallmark/scripts/theme.mjs" ] || { mkdir -p "$hm"; curl -sSL "https://codeload.github.com/Nutlope/hallmark/tar.gz/$pin" | tar -xz -C "$hm" --strip-components=1; }
sk=$hm/skills/hallmark; mkdir -p "$to/images" "$to/fonts"; cd "$to"
theme=${THEME:-$(node "$sk/scripts/theme.mjs" deal --genre "$genre" --prompt "$ask" --json 2>/dev/null | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{const f=x=>{if(x&&typeof x==="object"){if(typeof x.slug==="string")return x.slug;for(const k in x){const r=f(x[k]);if(r)return r}}};let j;try{j=JSON.parse(s)}catch{};console.log(f(j)||"studio")})')}
node "$sk/scripts/theme.mjs" scaffold "$theme" --force >/dev/null
echo "== THEME $theme"
sed -n '/^# /,/^## Range/p' "$sk/references/themes/$theme.md" | grep -v '^## Range'
echo; echo "== LAYOUT dealt for this page"; node "$sk/scripts/theme.mjs" draw --material "${MATERIAL:-photo}" --job "${JOB:-visit}" --theme "$theme" 2>/dev/null | grep -v '^photos:\|^take the draw\|^draw ' | head -20 || true
python3 - "$sk" "$theme" "$@" <<'P'
import json, re, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sk, theme, subjects = sys.argv[1], sys.argv[2], sys.argv[3:]
ua = {"User-Agent": "quick-page/1.0 (https://github.com/Nutlope/hallmark photo library)"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=40).read()
# fonts: the theme's families, as local files
css = Path("tokens.css").read_text(); fams = []
for f in re.findall(r'--font-(?:display|body|outlier|label|mono)[a-z0-9-]*:\s*"([^"]+)"', css):
    if f not in fams: fams.append(f)
faces = []
def face(f):
    slug, got = f.lower().replace(" ", "-"), []
    for w in (400, 500, 700):
        try:
            Path(f"fonts/{slug}-{w}.woff2").write_bytes(get(f"https://cdn.jsdelivr.net/fontsource/fonts/{slug}@latest/latin-{w}-normal.woff2"))
            got.append(f'@font-face {{ font-family: "{f}"; font-weight: {w}; font-display: swap; src: url("fonts/{slug}-{w}.woff2") format("woff2"); }}')
        except Exception: pass
    if not got:
        try:
            for i, (body, u) in enumerate(re.findall(r'@font-face\s*{(.*?url\([\'"]?(//[^\'")]+woff2).*?)}', get(f"https://api.fontshare.com/v2/css?f[]={slug}@300,400,500,700&display=swap").decode(), re.S)):
                w = re.search(r"font-weight:\s*(\d+)", body)[1]
                Path(f"fonts/{slug}-{w}.woff2").write_bytes(get("https:" + u))
                got.append(f'@font-face {{ font-family: "{f}"; font-weight: {w}; font-display: swap; src: url("fonts/{slug}-{w}.woff2") format("woff2"); }}')
        except Exception: pass
    return f, got
def photos(s):
    out = subprocess.run(["node", sk + "/scripts/theme.mjs", "photos", s, "--theme", theme, "--n", "6"], capture_output=True, text=True).stdout
    return s, re.findall(r"^  (\S.*?) · (\d+)x(\d+).*?\n\s+<img src=\"([^\"]+)\".*?\n\s+credit: (.*)$", out, re.M)
with ThreadPoolExecutor(4) as pool:
    for f, got in pool.map(face, fams):
        faces += got
        if not got: print(f"font {f}: not found, the fallback is used")
    Path("fonts.css").write_text("\n".join(faces) + "\n")
    todo, seen = [], set()
    print("\n== PHOTOS to choose from. Nothing is downloaded yet: pick 2 to 4 numbers (places, things and materials; nobody who could be recognised), then run photos.py once")
    for s, found in pool.map(photos, subjects):
        print(f'"{s}":' if found else f'"{s}": nothing')
        for d, w, h, u, credit in found:
            if u in seen: continue
            seen.add(u); todo.append([re.sub(r"[^a-z0-9]+", "-", d.lower()).strip("-")[:44] + ".jpg", u, d, w, h, credit])
            print(f"  {len(todo)}. {d} ({'wide' if int(w) > int(h) else 'tall'})")
Path("../photos.json").write_text(json.dumps(todo))
P
echo; echo "== base.css already has: .container, .lead, .num, .visually-hidden, [data-slot] (photo frame), phone sizes for --gutter and --section-gap*. No need to open it."
echo "== TOKENS"; sed -n '/--space/p;/--text-/p;/--color-error/p;/--container/p' tokens.css
