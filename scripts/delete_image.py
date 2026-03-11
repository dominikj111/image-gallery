#!/usr/bin/env python3
"""
delete_image.py — Delete an image by its app title or filename.
----------------------------------------------------------------
Removes the file from raw_images/, public/images/full/, and
public/images/thumbs/, then removes its entry from metadata.json.

Usage:
    python3 scripts/delete_image.py "Img 7377 Copy"
    python3 scripts/delete_image.py unicorn-rainbow.jpg
    python3 scripts/delete_image.py "Img 7377 Copy" --yes   # skip confirmation
"""

import argparse
import sys
from pathlib import Path

# Allow importing sibling helpers
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _image_utils import (
    IMAGE_DIRS, METADATA_FILES,
    resolve_file, load_metadata, save_metadata,
    load_custom_labels, save_custom_labels,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Delete an image by its app title or filename."
    )
    parser.add_argument(
        "target",
        help="Image title as shown in the app (e.g. 'Img 7377 Copy') or filename",
    )
    parser.add_argument(
        "--yes", "-y",
        action="store_true",
        help="Skip confirmation prompt",
    )
    args = parser.parse_args()

    # Locate the file in at least one directory to learn the canonical filename
    canonical_name: str | None = None
    found_paths: list[Path] = []

    for directory in IMAGE_DIRS:
        path = resolve_file(args.target, directory)
        if path:
            if canonical_name is None:
                canonical_name = path.name
            found_paths.append(path)

    if not found_paths:
        print(f"ERROR: No image matching '{args.target}' found in any image directory.",
              file=sys.stderr)
        sys.exit(1)

    print(f"Will delete: {canonical_name}")
    for p in found_paths:
        print(f"  {p}")

    if not args.yes:
        answer = input("\nAre you sure? [y/N] ").strip().lower()
        if answer != "y":
            print("Aborted.")
            sys.exit(0)

    # Delete files
    deleted = 0
    for p in found_paths:
        try:
            p.unlink()
            print(f"  deleted  {p}")
            deleted += 1
        except OSError as exc:
            print(f"  ERROR    {p} — {exc}", file=sys.stderr)

    # Remove from metadata.json
    for meta_path in METADATA_FILES:
        data = load_metadata(meta_path)
        if data is None:
            continue
        before = len(data.get("images", []))
        data["images"] = [
            img for img in data["images"]
            if img.get("filename") != canonical_name
        ]
        after = len(data["images"])
        if after < before:
            # Re-assign order numbers
            for i, img in enumerate(data["images"]):
                img["order"] = i + 1
            save_metadata(data, meta_path)
            print(f"  updated  {meta_path}")

    # Remove from custom_labels.json
    labels = load_custom_labels()
    if canonical_name in labels:
        del labels[canonical_name]
        save_custom_labels(labels)
        print(f"  removed  custom label for {canonical_name}")

    print(f"\nDone. Deleted {deleted} file(s).")


if __name__ == "__main__":
    main()
