#!/usr/bin/env python3
"""
relabel_image.py — Set a persistent display title for an image.
---------------------------------------------------------------
Writes the custom title to custom_labels.json (tracked in git) so it
survives re-runs of process_images.py.  Also updates metadata.json
immediately so the change is visible without a rebuild.

Usage:
    python3 scripts/relabel_image.py "000042" "Stars"
    python3 scripts/relabel_image.py "000001" "My First Drawing"
    python3 scripts/relabel_image.py unicorn-rainbow.jpg "Unicorn Rainbow"
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _image_utils import (
    IMAGE_DIRS, METADATA_FILES, CUSTOM_LABELS_FILE,
    resolve_file, load_custom_labels, save_custom_labels,
    load_metadata, save_metadata,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Set a persistent display title for an image."
    )
    parser.add_argument(
        "target",
        help="Current title / 6-digit number (e.g. '000042') or filename",
    )
    parser.add_argument(
        "new_title",
        help="New display title (e.g. 'Stars')",
    )
    args = parser.parse_args()

    new_title = args.new_title.strip()

    # Resolve canonical filename from any image directory
    canonical_name: str | None = None
    for directory in IMAGE_DIRS:
        path = resolve_file(args.target, directory)
        if path:
            canonical_name = path.name
            break

    if canonical_name is None:
        print(f"ERROR: No image found matching '{args.target}'.", file=sys.stderr)
        print("Tip: use the 6-digit number shown in the app (e.g. '000042') or the filename.",
              file=sys.stderr)
        sys.exit(1)

    # Write to custom_labels.json (persistent, tracked in git)
    labels = load_custom_labels()
    old_label = labels.get(canonical_name, "(default number)")
    labels[canonical_name] = new_title
    save_custom_labels(labels)
    print(f"  saved    {canonical_name}: '{old_label}'  →  '{new_title}'")
    print(f"           in {CUSTOM_LABELS_FILE}")

    # Also patch metadata.json immediately (no rebuild needed)
    updated_meta = False
    for meta_path in METADATA_FILES:
        data = load_metadata(meta_path)
        if data is None:
            continue
        for img in data["images"]:
            if img.get("filename") == canonical_name:
                img["title"] = new_title
                updated_meta = True
        if updated_meta:
            save_metadata(data, meta_path)
            print(f"  updated  {meta_path}")

    print("\nDone. Reload the page to see the new title.")
    print("The label is saved in custom_labels.json and will survive re-runs of process_images.py.")


if __name__ == "__main__":
    main()
