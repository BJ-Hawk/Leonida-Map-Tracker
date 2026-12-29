"""Pictures delivered with the marker cards: assets/data/photos/<MapGenie id>.jpg.

    python scripts/make_card_photos.py <list> <folder of the pictures>

<list>: one "<MapGenie id> <file>" per line. Only pictures taken in the game by the mod's surveys, never
MapGenie's or Gamersky's. The top of the picture goes, with the game's compass; 768 x 432 is about twice the
width of a card. A picture already in that shape comes from the card's "Share" button (PHOTOS.md): kept as it is.
"""
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SIZE = (768, 432)
TOP = 0.0625  # of the height: the compass


def picture(src: Path) -> Image.Image:
    im = Image.open(src).convert("RGB")
    if im.size == SIZE:
        return im
    w, h = im.size
    top = round(h * TOP)
    ch = h - top
    cw = min(w, round(ch * SIZE[0] / SIZE[1]))
    left = (w - cw) // 2
    return im.crop((left, top, left + cw, h)).resize(SIZE, Image.LANCZOS)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    known = {m["id"] for m in json.loads((ROOT / "assets/data/mapgenie.json").read_text(encoding="utf-8-sig"))["markers"]}
    out = ROOT / "assets/data/photos"
    out.mkdir(exist_ok=True)
    total = 0
    lines = [l.split() for l in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if l.strip()]
    for mid, name in lines:
        if int(mid) not in known:
            print(f"unknown marker {mid}", file=sys.stderr)
            return 1
        file = out / f"{mid}.jpg"
        picture(Path(sys.argv[2]) / name).save(file, "JPEG", quality=78, optimize=True, progressive=False)
        total += file.stat().st_size
    print(f"{len(lines)} pictures, {total // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
