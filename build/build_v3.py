"""Build both single-file website entry points and the adjacent social preview.
Run python build/build_v3.py from the repository. Requires Pillow.
"""
import base64
import io
import json
import re
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"


def data_uri(image_bytes, mime):
    return f"data:{mime};base64," + base64.b64encode(image_bytes).decode("ascii")


def embed_photo(match):
    path, width, quality, fractions = match.group(1).split("|")
    with Image.open(ROOT / path) as source:
        photo = ImageOps.exif_transpose(source).convert("RGB")
    left, top, right, bottom = map(float, fractions.split(","))
    photo = photo.crop((int(left * photo.width), int(top * photo.height),
                        int(right * photo.width), int(bottom * photo.height)))
    if photo.width > int(width):
        height = round(photo.height * int(width) / photo.width)
        photo = photo.resize((int(width), height), Image.Resampling.LANCZOS)
    output = io.BytesIO()
    photo.save(output, "WEBP", quality=int(quality), method=6)
    return data_uri(output.getvalue(), "image/webp")


def main():
    page = (BUILD / "index-v3.template.html").read_text(encoding="utf-8")
    for key, uri in json.loads((BUILD / "base64-assets.json").read_text()).items():
        page = page.replace(f"__{key}__", uri)
    page = re.sub(r"\{\{IMG ([^}]+)\}\}", embed_photo, page)
    if "{{IMG" in page or re.search(r"__[A-Z_]+__", page):
        raise ValueError("Unresolved asset token in template")
    source = ROOT / "brand-assets/project-rock-climbing-gym/project-rock-05-overhead-steel-stud-framing.jpg"
    with Image.open(source) as original:
        photo = ImageOps.exif_transpose(original).convert("RGB")
        preview = ImageOps.fit(photo, (1200, 630), method=Image.Resampling.LANCZOS)
        preview.save(ROOT / "og-image.jpg", quality=84, optimize=True)
    for name in ("index-v3.html", "index.html"):
        (ROOT / name).write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
