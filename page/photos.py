# Downloads the photographs you picked from the list that start.sh printed. usage: photos.py <folder> <number> [<number> ...]
# Writes images/ and photos.jpg (all of them side by side, next to the folder) and prints the credits.
import json, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
site = Path(sys.argv[1]); listed = json.loads((site.resolve().parent / "photos.json").read_text()); (site / "images").mkdir(exist_ok=True)
def save(n):
    name, url, what, w, h, credit = listed[int(n) - 1]
    # Wikimedia limits how fast new sizes are made, so wait as long as it asks.
    for wait in (1, 3, 6, 10):
        try: (site / "images" / name).write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "quick-page/1.0 (https://github.com/Nutlope/hallmark photo library)"}), timeout=40).read()); break
        except urllib.error.HTTPError as e: time.sleep(min(15, int(e.headers.get("retry-after") or wait)))
        except Exception: time.sleep(wait)
    else: return f"could not fetch {n}, choose another", None
    return f"{n}. images/{name} · {what} · {w}x{h}\n   credit: {credit}", site / "images" / name
with ThreadPoolExecutor(2) as pool: got = list(pool.map(save, sys.argv[2:]))
print("\n".join(g[0] for g in got))
try:
    from PIL import Image
    pics = [Image.open(g[1]).convert("RGB") for g in got if g[1]]; pics = [p.resize((int(p.width * 420 / p.height), 420)) for p in pics]
    sheet = Image.new("RGB", (sum(p.width + 12 for p in pics), 420), "white"); x = 0
    for p in pics: sheet.paste(p, (x, 0)); x += p.width + 12
    sheet.save(site.resolve().parent / "photos.jpg"); print("photos.jpg shows them side by side, in this order")
except ImportError: pass
