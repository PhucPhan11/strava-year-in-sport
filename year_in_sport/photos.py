"""Resize the year's photos for the web page."""
from pathlib import Path

from PIL import Image, ImageOps

LONG_SIDE = 1080


def prepare(year_dir: Path, media: list[str], out_dir: Path) -> list[str]:
    """Return paths (relative to the report folder) of resized JPEGs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    result = []
    for rel in media:
        src = year_dir / rel
        if src.suffix.lower() not in (".jpg", ".jpeg", ".png") or not src.exists():
            continue
        dst = out_dir / (src.stem + ".jpg")
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            with Image.open(src) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.thumbnail((LONG_SIDE, LONG_SIDE))
                im.save(dst, "JPEG", quality=80, optimize=True)
        result.append(f"{out_dir.name}/{dst.name}")
    return result
