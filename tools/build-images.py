"""Makes the small WebP copies the site loads. Run after adding images: python tools/build-images.py
Originals in assets/images are never changed; up-to-date copies are skipped."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "assets" / "images"
OUT = ROOT / "web"
SIZES = {"full": (1600, 82), "card": (760, 78), "thumb": (260, 70)}


def convert(src):
    made = 0
    for size, (width, quality) in SIZES.items():
        out = OUT / size / (src.relative_to(ROOT).as_posix() + ".webp")
        if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(src) as im:
            im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
            if im.width > width:
                im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
            im.save(out, "WEBP", quality=quality, method=4)
        made += 1
    return made


if __name__ == "__main__":
    skip = {"profile.jpg", "profile.webp", "favicon.png", "og.jpg"}
    files = [p for p in ROOT.rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"} and OUT not in p.parents and p.name not in skip]
    with ProcessPoolExecutor(4) as pool:
        print(len(files), "images,", sum(pool.map(convert, files)), "copies written")
