"""Make the web-sized and thumbnail copies of the images the site uses.

Run it from anywhere after adding or replacing a photo (needs Python 3 and Pillow):

    python -I tools/make_images.py           # only images that are new or changed
    python -I tools/make_images.py --force   # remake everything

It finds every assets/img/<name> mentioned in _projects/, the pages (index.html,
projects/, publications/, 404.html), _layouts/, _includes/, _data/projects.yml and
_config.yml, and writes:

    assets/img/web/<name>    longest side at most 1600 px, for figures on the pages
    assets/img/thumb/<name>  shortest side at most 200 px, for the small list thumbnails

JPEGs are saved at quality 82 (thumbnails 78), progressive. PNGs stay PNG, except
that an opaque PNG (a photo or screenshot without transparency) whose web copy would
be over 300 KB gets a JPEG web copy instead, assets/img/web/<name>.jpg; its file name
is recorded as web_file in _data/images.yml, which _includes/image-src.html reads.
Each copy is rotated upright (EXIF orientation), converted to sRGB and saved
without metadata. The originals in assets/img/ are never changed and keep their URLs.

It also writes _data/images.yml with the pixel size of every original and copy;
_includes/figure.html reads it to set width and height. Copies of images that
nothing mentions any more are deleted. If a page asks for name.jpg and only
name.jpeg exists (or the other way round), that file is used.
"""
import argparse
import io
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageCms, ImageOps
except ImportError:
    sys.exit("Pillow is missing: run  python -m pip install Pillow")

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
WEB, THUMB = IMG / "web", IMG / "thumb"
DATA = ROOT / "_data" / "images.yml"

WEB_MAX = 1600     # longest side of a web copy
THUMB_MIN = 200    # shortest side of a thumbnail
JPEG_Q, THUMB_Q = 82, 78
PNG_AS_JPEG = 300 * 1024  # an opaque PNG whose web copy would be bigger gets a JPEG web copy
EXTS = (".jpg", ".jpeg", ".png")

SCAN = ["_projects/*.md", "*.html", "projects/*.html", "publications/*.html",
        "_layouts/*.html", "_includes/*.html", "_data/projects.yml", "_config.yml"]
REF = re.compile(r"assets/img/([A-Za-z0-9_./-]+?\.(?:jpe?g|png))\b", re.I)


def referenced():
    """Names (relative to assets/img) of the existing images the site mentions."""
    names = set()
    for pattern in SCAN:
        for f in ROOT.glob(pattern):
            for m in REF.finditer(f.read_text(encoding="utf-8", errors="replace")):
                name = m.group(1)
                if name.startswith(("web/", "thumb/")):
                    continue
                if not (IMG / name).is_file():
                    stem, ext = name.rsplit(".", 1)
                    other = {"jpg": "jpeg", "jpeg": "jpg"}.get(ext.lower())
                    if other and (IMG / f"{stem}.{other}").is_file():
                        name = f"{stem}.{other}"
                    else:
                        print(f"  missing: assets/img/{name} (mentioned in {f.relative_to(ROOT).as_posix()})")
                        continue
                names.add(name)
    return sorted(names)


def load(path):
    """Open an image upright, in sRGB, as RGB or RGBA."""
    im = Image.open(path)
    im.seek(0)  # first frame of an MPO (some phone cameras)
    im = ImageOps.exif_transpose(im)
    icc = im.info.get("icc_profile")
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if ("A" in im.getbands() or "transparency" in im.info) else "RGB")
    if icc:
        try:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            dst = ImageCms.createProfile("sRGB")
            im = ImageCms.profileToProfile(im, src, dst, outputMode=im.mode)
        except Exception:
            pass  # a broken profile: keep the pixels as they are
    if im.mode == "RGBA" and im.getchannel("A").getextrema() == (255, 255):
        im = im.convert("RGB")  # no transparency in use
    return im


def save(im, out, quality, small=False):
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() == ".png":
        if small:  # thumbnails: a 256-colour palette is plenty
            im = im.quantize(256, method=Image.Quantize.FASTOCTREE if im.mode == "RGBA" else Image.Quantize.MEDIANCUT)
        im.save(out, "PNG", optimize=True)
    else:
        im.convert("RGB").save(out, "JPEG", quality=quality, optimize=True, progressive=True)


def save_web(im, name):
    """Write the web copy of `name` and return its file name (relative to assets/img/web)."""
    if name.lower().endswith(".png") and im.mode == "RGB":
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        if buf.tell() > PNG_AS_JPEG:  # a photo or screenshot: as a JPEG it is several times smaller
            save(im, WEB / (name + ".jpg"), JPEG_Q)
            return name + ".jpg"
        (WEB / name).parent.mkdir(parents=True, exist_ok=True)
        (WEB / name).write_bytes(buf.getvalue())
        return name
    save(im, WEB / name, JPEG_Q)
    return name


def size_of(path):
    with Image.open(path) as im:
        return list(im.size)


def make(name, force):
    src = IMG / name
    thumb = THUMB / name
    webs = [p for p in (WEB / name, WEB / (name + ".jpg")) if p.is_file()]  # the PNG or JPEG web copy
    stale = force or len(webs) != 1 or not thumb.exists() or any(
        p.stat().st_mtime < src.stat().st_mtime for p in webs + [thumb])
    if stale:
        for p in webs:
            p.unlink()
        im = load(src)
        w, h = im.size
        if max(w, h) > WEB_MAX:
            s = WEB_MAX / max(w, h)
            web_file = save_web(im.resize((round(w * s), round(h * s)), Image.LANCZOS), name)
        else:
            web_file = save_web(im, name)
        if min(w, h) > THUMB_MIN:
            s = THUMB_MIN / min(w, h)
            save(im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS), thumb, THUMB_Q, small=True)
        else:
            save(im, thumb, THUMB_Q, small=True)
        print(f"  made {name}")
    else:
        web_file = webs[0].relative_to(WEB).as_posix()
    with Image.open(src) as im:
        orig = list(ImageOps.exif_transpose(im).size)
    info = {"orig": orig, "web": size_of(WEB / web_file), "thumb": size_of(thumb)}
    if web_file != name:
        info["web_file"] = web_file
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true", help="remake every copy")
    force = ap.parse_args().force

    names = referenced()
    info = {n: make(n, force) for n in names}

    keep = {WEB: {d.get("web_file", n) for n, d in info.items()}, THUMB: set(info)}
    for folder in (WEB, THUMB):  # remove copies nothing uses any more
        if folder.is_dir():
            for f in sorted(folder.rglob("*")):
                if f.is_file() and f.relative_to(folder).as_posix() not in keep[folder]:
                    f.unlink()
                    print(f"  removed {f.relative_to(ROOT).as_posix()}")

    lines = ["# Written by tools/make_images.py: the pixel size [width, height] of every image the site",
             "# uses (orig: assets/img/<name>, web: assets/img/web/<name>, thumb: assets/img/thumb/<name>).",
             "# web_file: the web copy's file name when it differs (a JPEG copy of a large opaque PNG).",
             "# Do not edit by hand; run the script again after adding or changing an image."]
    for n, d in info.items():
        extra = f', web_file: "{d["web_file"]}"' if "web_file" in d else ""
        lines.append(f'"{n}": {{orig: [{d["orig"][0]}, {d["orig"][1]}], '
                     f'web: [{d["web"][0]}, {d["web"][1]}], thumb: [{d["thumb"][0]}, {d["thumb"][1]}]{extra}}}')
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text("\n".join(lines) + "\n", encoding="utf-8")

    total = sum(f.stat().st_size for d in (WEB, THUMB) if d.is_dir() for f in d.rglob("*") if f.is_file())
    print(f"{len(info)} images; copies total {total / 1e6:.1f} MB; sizes in {DATA.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
