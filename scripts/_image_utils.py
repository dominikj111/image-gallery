"""
_image_utils.py — Shared helpers for image management scripts.
"""

import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR   = PROJECT_ROOT / "raw_images"
FULL_DIR  = PROJECT_ROOT / "public" / "images" / "full"
THUMB_DIR = PROJECT_ROOT / "public" / "images" / "thumbs"

IMAGE_DIRS = [RAW_DIR, FULL_DIR, THUMB_DIR]

# Both copies of the manifest kept in sync by process_images.py
METADATA_FILES = [
    PROJECT_ROOT / "public" / "metadata.json",
    PROJECT_ROOT / "public" / "images" / "metadata.json",
]

# Persistent custom labels: filename → display title (tracked in git)
CUSTOM_LABELS_FILE = PROJECT_ROOT / "custom_labels.json"

SUPPORTED_EXT = {".jpg", ".jpeg", ".png"}

_DATE_PREFIX_RE = re.compile(r"^\d{4}[-\s]?\d{2}[-\s]?\d{2}[-\s]*")


def title_from_stem(stem: str) -> str:
    """Derive a title from a filename stem (used as fallback only)."""
    title = re.sub(r"[-_]+", " ", stem)
    title = _DATE_PREFIX_RE.sub("", title)
    return title.strip().title() or stem


# ── Custom labels ──────────────────────────────────────────────────────────────

def load_custom_labels() -> dict[str, str]:
    """Load filename → title mapping from custom_labels.json."""
    if not CUSTOM_LABELS_FILE.exists():
        return {}
    try:
        return json.loads(CUSTOM_LABELS_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_custom_labels(labels: dict[str, str]) -> None:
    CUSTOM_LABELS_FILE.write_text(
        json.dumps(labels, indent=2, ensure_ascii=False, sort_keys=True),
        encoding="utf-8",
    )


# ── Metadata ───────────────────────────────────────────────────────────────────

def load_metadata(path: Path) -> dict | None:
    """Load metadata.json, return None if missing or invalid."""
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def save_metadata(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


# ── File resolution ────────────────────────────────────────────────────────────

def _filename_from_metadata(target: str) -> str | None:
    """
    Look up a filename by matching `target` against metadata title or filename.
    Supports plain integers ("1" → "000001"), 6-digit numbers ("000042"),
    and custom labels ("Stars").
    """
    stripped = target.strip()
    # Normalize plain integer → zero-padded 6-digit label  ("1" → "000001")
    if stripped.isdigit():
        stripped = f"{int(stripped):06d}"
    needle = stripped.lower()
    for meta_path in METADATA_FILES:
        data = load_metadata(meta_path)
        if not data:
            continue
        for img in data.get("images", []):
            if (
                img.get("title", "").lower() == needle
                or img.get("filename", "").lower() == needle
                or Path(img.get("filename", "")).stem.lower() == needle
            ):
                return img["filename"]
    return None


def find_files_by_title(title_query: str, directory: Path) -> list[Path]:
    """Return files whose derived title matches title_query (case-insensitive)."""
    needle = title_query.strip().lower()
    return sorted(
        p for p in directory.iterdir()
        if p.is_file()
        and p.suffix.lower() in SUPPORTED_EXT
        and title_from_stem(p.stem).lower() == needle
    ) if directory.exists() else []


def resolve_file(target: str, directory: Path) -> Path | None:
    """
    Find a single file in directory by:
      1. Exact filename           (e.g. "20200613_092608.jpg")
      2. Metadata title / order   (e.g. "000042" or "Stars")
      3. title_from_stem fallback (used before metadata.json exists)
    Returns None if not found or ambiguous.
    """
    if not directory.exists():
        return None

    # 1. Exact filename
    exact = directory / target
    if exact.exists():
        return exact

    # 2. Metadata-based lookup (title or 6-digit number)
    filename = _filename_from_metadata(target)
    if filename:
        path = directory / filename
        if path.exists():
            return path

    # 3. Stem-based fallback (no metadata yet)
    matches = find_files_by_title(target, directory)
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        print(f"  Ambiguous: '{target}' matches multiple files in {directory}:")
        for m in matches:
            print(f"    {m.name}")
    return None
