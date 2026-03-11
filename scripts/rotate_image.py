#!/usr/bin/env python3
"""
rotate_image.py — Rotate an image in-place across all three image directories.
-------------------------------------------------------------------------------
Accepts the image title as shown in the app (e.g. "092608 184524",
"Img 7377 Copy"), a plain filename (e.g. "unicorn-rainbow.jpg"),
or a glob pattern (e.g. "*.jpg").

Rotates in raw_images/, public/images/full/, and public/images/thumbs/.
Any directory that does not contain the file is silently skipped.

Usage:
    python3 scripts/rotate_image.py "092608 184524" --rotate left
    python3 scripts/rotate_image.py "Img 7377 Copy" --rotate right
    python3 scripts/rotate_image.py unicorn-rainbow.jpg --rotate 180
    python3 scripts/rotate_image.py "*.jpg" --rotate left   # glob pattern

Rotation values:
    left   →  90° counter-clockwise
    right  →  90° clockwise
    180    →  upside-down

Requirements:
    pip install Pillow
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageFile
    ImageFile.LOAD_TRUNCATED_IMAGES = True
except ImportError:
    print("ERROR: Pillow is not installed. Run:  pip install Pillow", file=sys.stderr)
    sys.exit(1)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _image_utils import PROJECT_ROOT, IMAGE_DIRS, find_files_by_title

ROTATION_MAP = {
    "left":  90,   # PIL rotate positive = CCW
    "right": -90,  # PIL rotate negative = CW
    "180":   180,
}

JPEG_QUALITY = 88


def rotate_file(path: Path, degrees: int) -> None:
    """Rotate image at `path` by `degrees` (positive = CCW) and save in place."""
    with Image.open(path) as img:
        rotated = img.rotate(degrees, expand=True)
        fmt = path.suffix.lower()
        if fmt in (".jpg", ".jpeg"):
            rotated = rotated.convert("RGB")
            rotated.save(path, format="JPEG", quality=JPEG_QUALITY, optimize=True)
        else:
            rotated.save(path, format="PNG", optimize=True)


def resolve_targets(pattern: str, directory: Path) -> list[Path]:
    """Glob, exact filename, or app-title match."""
    if not directory.exists():
        return []
    if "*" in pattern or "?" in pattern:
        return sorted(directory.glob(pattern))
    exact = directory / pattern
    if exact.exists():
        return [exact]
    return find_files_by_title(pattern, directory)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rotate image(s) in raw_images/, full/, and thumbs/ directories."
    )
    parser.add_argument(
        "target",
        help=(
            "Image title as shown in the app (e.g. '092608 184524'), "
            "a filename (e.g. unicorn.jpg), or a glob pattern (e.g. '*.jpg')"
        ),
    )
    parser.add_argument(
        "--rotate", "-r",
        required=True,
        choices=["left", "right", "180"],
        help="Rotation direction: left (90° CCW), right (90° CW), or 180°",
    )
    args = parser.parse_args()

    degrees = ROTATION_MAP[args.rotate]
    pattern = args.target
    total_rotated = 0

    for directory in IMAGE_DIRS:
        targets = resolve_targets(pattern, directory)
        for filepath in targets:
            try:
                rotate_file(filepath, degrees)
                print(f"  rotated  {filepath.relative_to(PROJECT_ROOT)}")
                total_rotated += 1
            except Exception as exc:
                print(f"  ERROR    {filepath.relative_to(PROJECT_ROOT)} — {exc}", file=sys.stderr)

    if total_rotated == 0:
        print(f"\nNo files matched '{pattern}' in any image directory.", file=sys.stderr)
        print("Searched:", file=sys.stderr)
        for d in IMAGE_DIRS:
            print(f"  {d}", file=sys.stderr)
        sys.exit(1)

    print(f"\nDone. Rotated {total_rotated} file(s).")


if __name__ == "__main__":
    main()
