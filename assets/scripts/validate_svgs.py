"""
Reusable SVG Security & Integrity Validator (Python Standard Library Only).

Validates that a staging or downloaded artifact directory contains:
- Exactly the 6 expected dynamic SVG files (no missing, no extra, no symlinks).
- Valid XML without DOCTYPE/ENTITY declarations.
- Valid SVG root namespace and dimensions (viewBox or width+height).
- No <script>, <foreignObject>, on* event handlers, external href/url(), or @import.
"""

from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

EXPECTED_FILES = {
    "contributions/city-dark.svg",
    "contributions/city-light.svg",
    "contributions/snake-dark.svg",
    "contributions/snake-light.svg",
    "analytics/dashboard-dark.svg",
    "analytics/dashboard-light.svg",
}

MIN_BYTES = 100
MAX_BYTES = 500_000


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1].lower()


def validate_svg_file(path: Path) -> None:
    if path.is_symlink():
        raise ValueError(f"Symlink not allowed: {path}")

    size = path.stat().st_size
    if not (MIN_BYTES < size < MAX_BYTES):
        raise ValueError(f"Invalid file size ({size} bytes) in {path}")

    raw = path.read_text(encoding="utf-8")
    low = raw.lower()

    if "<!doctype" in low or "<!entity" in low:
        raise ValueError(f"DTD/ENTITY declaration not allowed in {path}")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError(f"Malformed XML in {path}: {exc}") from exc

    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError(f"Invalid SVG root element in {path}: {root.tag}")

    vb = root.attrib.get("viewBox", "").strip()
    if vb:
        parts = vb.split()
        if len(parts) != 4:
            raise ValueError(f"Invalid viewBox in {path}: {vb!r}")
        try:
            _, _, vw, vh = [float(x) for x in parts]
        except ValueError as exc:
            raise ValueError(f"Non-numeric viewBox in {path}: {vb!r}") from exc
        if vw <= 0 or vh <= 0:
            raise ValueError(f"Non-positive viewBox dimensions in {path}: {vb!r}")
    else:
        w_raw = root.attrib.get("width", "").strip()
        h_raw = root.attrib.get("height", "").strip()
        if not (w_raw and h_raw):
            raise ValueError(f"Missing viewBox or width/height in {path}")

    for elem in root.iter():
        name = local_name(elem.tag)
        if name in ("script", "foreignobject"):
            raise ValueError(f"Forbidden element <{name}> in {path}")

        for attr, val in elem.attrib.items():
            attr_l = local_name(attr)
            val_l = val.strip().lower()
            if attr_l.startswith("on"):
                raise ValueError(f"Forbidden event handler '{attr_l}' in {path}")
            if attr_l in ("href", "xlink:href") and val_l and not val_l.startswith("#"):
                if re.match(r"^(https?:|javascript:|data:|file:)", val_l):
                    raise ValueError(f"Forbidden external/unsafe href '{val}' in {path}")
            if attr_l == "style" and ("@import" in val_l or re.search(r"url\(\s*['\"]?(?!#)", val_l)):
                raise ValueError(f"Forbidden CSS resource in style attribute of {path}")

        if name == "style" and elem.text:
            css_l = elem.text.lower()
            if "@import" in css_l or re.search(r"url\(\s*['\"]?(?!#)", css_l):
                raise ValueError(f"Forbidden CSS @import or external url() in {path}")


def validate_directory(base_dir: Path) -> None:
    if not base_dir.is_dir():
        raise ValueError(f"Directory does not exist: {base_dir}")

    found: set[str] = set()
    for p in base_dir.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"Symlink not allowed: {p}")
        if p.is_file():
            rel = p.relative_to(base_dir).as_posix()
            found.add(rel)

    missing = EXPECTED_FILES - found
    extra = found - EXPECTED_FILES
    if missing:
        raise ValueError(f"Missing expected SVGs: {sorted(missing)}")
    if extra:
        raise ValueError(f"Unexpected extra files: {sorted(extra)}")

    for rel in sorted(EXPECTED_FILES):
        validate_svg_file(base_dir / rel)


def main() -> None:
    target = Path(sys.argv[1] if len(sys.argv) > 1 else "staging")
    validate_directory(target)
    print(f"Validated all {len(EXPECTED_FILES)} SVGs in {target}")


if __name__ == "__main__":
    main()
