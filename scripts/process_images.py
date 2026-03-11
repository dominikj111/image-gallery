#!/usr/bin/env python3
"""
process_images.py — Image processing pipeline for Stepanka's Gallery
---------------------------------------------------------------------
Scans a directory of raw drawings (JPG/PNG), resizes them, generates
thumbnails, and writes a metadata.json consumed by the React app.

Usage:
    python3 scripts/process_images.py
    python3 scripts/process_images.py --input ./raw_images --output ./public/images
    python3 scripts/process_images.py --input ./raw_images --output ./public/images --skip-existing --verbose

Requirements:
    pip install Pillow
"""

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

# Load custom labels from sibling _image_utils (graceful fallback if not present)
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from _image_utils import load_custom_labels, CUSTOM_LABELS_FILE
except ImportError:
    def load_custom_labels():  # type: ignore[misc]
        return {}
    CUSTOM_LABELS_FILE = Path(__file__).resolve().parent.parent / "custom_labels.json"

# ── Pillow availability check ──────────────────────────────────────────────
try:
    from PIL import Image, ExifTags, ImageFile
    # Allow loading truncated/partially-corrupted image files instead of crashing
    ImageFile.LOAD_TRUNCATED_IMAGES = True
except ImportError:
    print("ERROR: Pillow is not installed. Run:  pip install Pillow", file=sys.stderr)
    sys.exit(1)

# ── Constants ──────────────────────────────────────────────────────────────
SUPPORTED_EXT = {".jpg", ".jpeg", ".png"}
MAX_FULL_PX   = 1920        # longest edge for full-res output
THUMB_BOX     = (400, 300)  # bounding box for thumbnails
JPEG_QUALITY  = 88
THUMB_QUALITY = 80

# EXIF date tags (DateTimeOriginal preferred, DateTime fallback)
EXIF_DATE_TAGS = {36867, 306}   # 0x9003, 0x0132
EXIF_DATE_FMT  = "%Y:%m:%d %H:%M:%S"


# ── Helpers ────────────────────────────────────────────────────────────────

def slugify(text: str) -> str:
    """Convert filename stem to a URL-friendly slug."""
    text = text.lower()
    text = re.sub(r"[_\s]+", "-", text)
    text = re.sub(r"[^a-z0-9\-]", "", text)
    text = re.sub(r"-{2,}", "-", text).strip("-")
    return text or "image"


def title_from_stem(stem: str) -> str:
    """Convert filename stem to a readable title."""
    title = re.sub(r"[-_]+", " ", stem)
    # Strip leading date prefix like "2024-03-10 " or "20240310-"
    title = re.sub(r"^\d{4}[-\s]?\d{2}[-\s]?\d{2}[-\s]*", "", title)
    return title.strip().title() or stem


_FILENAME_DATE_RE = re.compile(r"(\d{4})(\d{2})(\d{2})[_\-\s]?(\d{2})(\d{2})(\d{2})")


def get_image_date(img: Image.Image, filepath: Path) -> tuple[str, str]:
    """Extract date: 1) EXIF  2) filename pattern  3) file mtime.

    Returns (date_iso, source) where source is 'exif', 'filename', or 'mtime'.
    """
    # 1. EXIF DateTimeOriginal / DateTime
    try:
        exif_data = img._getexif()  # type: ignore[attr-defined]
        if exif_data:
            for tag_id, value in exif_data.items():
                if tag_id in EXIF_DATE_TAGS and isinstance(value, str):
                    try:
                        dt = datetime.strptime(value, EXIF_DATE_FMT)
                        return dt.date().isoformat(), "exif"
                    except ValueError:
                        continue
    except Exception:
        pass
    # 2. Filename pattern: YYYYMMDD_HHMMSS  (common on Android / iPhone)
    m = _FILENAME_DATE_RE.search(filepath.stem)
    if m:
        year, month, day = int(m.group(1)), int(m.group(2)), int(m.group(3))
        try:
            return datetime(year, month, day).date().isoformat(), "filename"
        except ValueError:
            pass  # invalid date digits — fall through
    # 3. File mtime (least reliable after a copy)
    mtime = filepath.stat().st_mtime
    return datetime.fromtimestamp(mtime).date().isoformat(), "mtime"


def resize_image(img: Image.Image, max_px: int) -> Image.Image:
    """Resize so the longest edge is at most max_px, preserving aspect ratio."""
    w, h = img.size
    if max(w, h) <= max_px:
        return img
    scale = max_px / max(w, h)
    new_size = (round(w * scale), round(h * scale))
    return img.resize(new_size, Image.LANCZOS)


def make_thumbnail(img: Image.Image, box: tuple[int, int]) -> Image.Image:
    """Fit image into box, preserving aspect ratio (thumbnail copy)."""
    thumb = img.copy()
    thumb.thumbnail(box, Image.LANCZOS)
    return thumb


def save_image(img: Image.Image, dest: Path, quality: int) -> None:
    """Save image in its original format (JPEG or PNG)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fmt = dest.suffix.lower()
    if fmt in (".jpg", ".jpeg"):
        # Strip EXIF from output to reduce file size
        rgb = img.convert("RGB")
        rgb.save(dest, format="JPEG", quality=quality, optimize=True)
    else:
        img.save(dest, format="PNG", optimize=True)


# ── Main ───────────────────────────────────────────────────────────────────

def process(input_dir: Path, output_dir: Path, skip_existing: bool, verbose: bool) -> None:
    full_dir  = output_dir / "full"
    thumb_dir = output_dir / "thumbs"
    full_dir.mkdir(parents=True, exist_ok=True)
    thumb_dir.mkdir(parents=True, exist_ok=True)

    # Collect image files
    candidates = sorted(
        p for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXT
    )

    if not candidates:
        print(f"No images found in {input_dir}")
        return

    custom_labels = load_custom_labels()
    if custom_labels:
        print(f"  Loaded {len(custom_labels)} custom label(s) from {CUSTOM_LABELS_FILE.name}")

    records = []
    seen_slugs: dict[str, int] = {}
    skipped: list[str] = []

    total = len(candidates)
    for i, filepath in enumerate(candidates):
        stem     = filepath.stem
        out_name = filepath.name  # keep original filename in output

        full_dest  = full_dir / out_name
        thumb_dest = thumb_dir / out_name

        pct    = int((i + 1) / total * 100)
        prefix = f"[{pct:3d}%] ({i + 1}/{total})"

        try:
            if skip_existing and full_dest.exists() and thumb_dest.exists():
                if verbose:
                    print(f"{prefix}  skip: {out_name}")
                # Still read metadata for the manifest
                with Image.open(full_dest) as img:
                    w, h = img.size
                    date, date_src = get_image_date(img, filepath)
                if date_src == "mtime":
                    print(f"  WARNING: {out_name} — date from file mtime (may be incorrect after copy)", file=sys.stderr)
            else:
                print(f"{prefix}  {out_name}")
                with Image.open(filepath) as img:
                    img.load()
                    date, date_src = get_image_date(img, filepath)
                    if date_src == "mtime":
                        print(f"  WARNING: {out_name} — date from file mtime (may be incorrect after copy)", file=sys.stderr)
                    full_img = resize_image(img, MAX_FULL_PX)
                    w, h = full_img.size
                    save_image(full_img, full_dest, JPEG_QUALITY)
                    thumb_img = make_thumbnail(full_img, THUMB_BOX)
                    save_image(thumb_img, thumb_dest, THUMB_QUALITY)
        except Exception as exc:
            print(f"  WARNING: skipping {out_name} — {exc}", file=sys.stderr)
            skipped.append(out_name)
            continue

        # Build stable unique ID
        base_slug = slugify(stem)
        count = seen_slugs.get(base_slug, 0)
        seen_slugs[base_slug] = count + 1
        uid = f"{base_slug}-{count + 1:03d}" if count > 0 else base_slug

        records.append({
            "id":        uid,
            "filename":  out_name,
            "thumbnail": f"thumbs/{out_name}",
            "title":     None,  # assigned after sorting (order-based default)
            "date":      date,
            "order":     0,     # assigned below after sorting
            "width":     w,
            "height":    h,
        })

    if skipped:
        print(f"\nSkipped {len(skipped)} file(s) due to errors:")
        for name in skipped:
            print(f"  - {name}")

    # Sort by date ascending, then assign order + title
    records.sort(key=lambda r: r["date"])
    for i, rec in enumerate(records):
        rec["order"] = i + 1
        # Use custom label if set, otherwise default to zero-padded order number
        rec["title"] = custom_labels.get(rec["filename"], f"{i + 1:06d}")

    manifest = {
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "images":    records,
    }

    # Write to output_dir/metadata.json  AND  public/metadata.json (app root)
    output_meta   = output_dir / "metadata.json"
    public_root   = output_dir.parent  # e.g. public/
    public_meta   = public_root / "metadata.json"

    manifest_json = json.dumps(manifest, indent=2, ensure_ascii=False)
    output_meta.write_text(manifest_json, encoding="utf-8")
    public_meta.write_text(manifest_json, encoding="utf-8")

    print(f"\nDone! Processed {len(records)} image(s).")
    print(f"  Full images : {full_dir}")
    print(f"  Thumbnails  : {thumb_dir}")
    print(f"  Manifest    : {output_meta}")
    print(f"  Manifest    : {public_meta}  (app root copy)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Process raw drawings for Stepanka's Gallery."
    )
    parser.add_argument(
        "--input", "-i",
        default="./raw_images",
        help="Directory containing raw JPG/PNG images (default: ./raw_images)",
    )
    parser.add_argument(
        "--output", "-o",
        default="./public/images",
        help="Output directory for processed images (default: ./public/images)",
    )
    parser.add_argument(
        "--skip-existing",
        action="store_true",
        help="Skip images that have already been processed (full + thumb exist)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print each file as it is processed",
    )
    args = parser.parse_args()

    input_dir  = Path(args.input).resolve()
    output_dir = Path(args.output).resolve()

    if not input_dir.exists():
        print(f"ERROR: Input directory not found: {input_dir}", file=sys.stderr)
        sys.exit(1)

    print(f"Input  : {input_dir}")
    print(f"Output : {output_dir}")
    print()

    process(input_dir, output_dir, args.skip_existing, args.verbose)


if __name__ == "__main__":
    main()
