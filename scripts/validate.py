"""Validation suite for generated SVGs, config integrity, and Markdown links."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

from defusedxml import ElementTree as SafeET
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "profile" / "config.json"
AVATAR_SOURCE_PATH = ROOT_DIR / "profile" / "avatar_source.png"
ASSETS_DIR = ROOT_DIR / "assets"
README_PATH = ROOT_DIR / "README.md"

DISALLOWED_TAGS = {"script", "foreignobject", "iframe", "object", "embed"}
EXTERNAL_URL_RE = re.compile(r"https?://", re.IGNORECASE)
AT_IMPORT_RE = re.compile(r"@import\b", re.IGNORECASE)
IMG_SRC_RE = re.compile(r"""(?:!\[[^\]]*\]\(([^)]+)\)|<img[^>]+src=["']([^"']+)["'])""")
HREF_RE = re.compile(r"""<a[^>]+href=["']([^"']+)["']""")
UNSAFE_MD_RE = re.compile(r"""(?:<script\b|<iframe\b|\sstyle=["'])""", re.IGNORECASE)


def strip_ns(tag: str) -> str:
    """Return local XML tag name without namespace prefix."""
    return tag.rsplit("}", 1)[-1].lower()


def validate_svg_file(svg_path: Path) -> list[str]:
    """Validate XML well-formedness and GitHub README SVG compatibility."""
    errors: list[str] = []
    raw = svg_path.read_text(encoding="utf-8")

    try:
        root = SafeET.fromstring(raw)
    except Exception as exc:  # noqa: BLE001
        return [f"{svg_path.relative_to(ROOT_DIR)}: XML parse error: {exc}"]

    if strip_ns(root.tag) != "svg":
        errors.append(f"{svg_path.name}: Root element must be <svg>, got <{root.tag}>")

    if not root.attrib.get("viewBox"):
        errors.append(f"{svg_path.name}: Missing required viewBox attribute")

    for elem in root.iter():
        tag_name = strip_ns(elem.tag)
        if tag_name in DISALLOWED_TAGS:
            errors.append(f"{svg_path.name}: Disallowed SVG element <{tag_name}>")

        for attr_name, attr_val in elem.attrib.items():
            lower_attr = strip_ns(attr_name)
            if lower_attr == "css-class":
                errors.append(f"{svg_path.name}: Invalid attribute 'css-class' (expected 'class')")
            if lower_attr.startswith("on"):
                errors.append(f"{svg_path.name}: Disallowed event handler '{attr_name}'")
            if lower_attr in {"href", "src"} and EXTERNAL_URL_RE.search(attr_val):
                errors.append(
                    f"{svg_path.name}: External subresource blocked inside <img>-embedded SVG: {attr_val}"
                )

        if tag_name == "style" and elem.text:
            if AT_IMPORT_RE.search(elem.text) or EXTERNAL_URL_RE.search(elem.text):
                errors.append(f"{svg_path.name}: External CSS @import/url() is blocked in GitHub SVGs")

    return errors


def validate_config(config_path: Path = CONFIG_PATH) -> list[str]:
    """Verify profile/config.json contains required fields without missing links."""
    errors: list[str] = []
    data = json.loads(config_path.read_text(encoding="utf-8"))

    required_projects = {
        "https://github.com/shahriarrahman027/Oneday_tour_management",
        "https://github.com/shahriarrahman027/PragCare",
        "https://github.com/shahriarrahman027/AI-HMS-Adoption-Prediction",
        "https://github.com/shahriarrahman027/house-price-prediction",
        "https://github.com/shahriarrahman027/Shahriar-Rahman",
        "https://github.com/Synity-Soft/SynitySoft-Website",
        "https://github.com/Synity-Soft/-Haalkhata-",
    }
    actual_projects = {p["url"] for p in data.get("projects", [])}
    if len(data.get("projects", [])) != 7 or actual_projects != required_projects:
        errors.append("config.json: Must contain the exact 7 featured project URLs")

    experience = data.get("experience", [])
    if len(experience) != 2 or {e.get("organization") for e in experience} != {"SynitySoft", "Haalkhata"}:
        errors.append("config.json: Must contain exact SynitySoft and Haalkhata experience entries")

    contacts = data.get("contacts", [])
    if len(contacts) != 4 or {c.get("id") for c in contacts} != {"github", "linkedin", "email", "portfolio"}:
        errors.append("config.json: Must contain all 4 contact entries (github, linkedin, email, portfolio)")

    for contact in contacts:
        url = contact.get("url", "")
        if not (url.startswith("https://") or url.startswith("mailto:")):
            errors.append(f"config.json: Invalid contact URL '{url}'")

    tech = data.get("tech_stack", {})
    if "used_in_projects" not in tech or "currently_exploring" not in tech:
        errors.append("config.json: Must separate 'used_in_projects' and 'currently_exploring'")

    if not AVATAR_SOURCE_PATH.exists():
        errors.append("profile/avatar_source.png: Missing source photograph for pixel portrait")
    else:
        try:
            with Image.open(AVATAR_SOURCE_PATH) as im:
                im.verify()
        except Exception as exc:  # noqa: BLE001
            errors.append(f"profile/avatar_source.png: Invalid image file: {exc}")

    return errors


def validate_markdown_file(md_path: Path) -> list[str]:
    """Verify relative image paths, anchor URLs, and GitHub HTML safety in Markdown."""
    errors: list[str] = []
    if not md_path.exists():
        return [f"{md_path.name}: File does not exist"]

    content = md_path.read_text(encoding="utf-8")
    label = md_path.name

    if UNSAFE_MD_RE.search(content):
        errors.append(f"{label}: Contains HTML stripped by GitHub (<script>, <iframe>, or style=)")

    for md_src, html_src in IMG_SRC_RE.findall(content):
        src = (md_src or html_src).strip()
        if not src or EXTERNAL_URL_RE.match(src):
            continue
        resolved = ROOT_DIR / src
        if not resolved.exists():
            errors.append(f"{label}: Missing referenced local asset '{src}'")

    for href in HREF_RE.findall(content):
        if not (href.startswith("https://") or href.startswith("mailto:")):
            errors.append(f"{label}: Non-HTTPS/mailto href '{href}'")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate profile config, SVGs, and Markdown.")
    parser.add_argument(
        "--check-readme",
        action="store_true",
        help="Validate relative image paths inside README.md.",
    )
    parser.add_argument(
        "--markdown",
        type=Path,
        help="Validate relative image paths and links inside a specific Markdown file (e.g., PREVIEW.md).",
    )
    args = parser.parse_args()

    errors: list[str] = []
    errors.extend(validate_config())

    svg_files = sorted(ASSETS_DIR.rglob("*.svg"))
    if not svg_files:
        errors.append("No SVG files found in assets/")
    for svg_file in svg_files:
        errors.extend(validate_svg_file(svg_file))

    if args.check_readme:
        errors.extend(validate_markdown_file(README_PATH))

    if args.markdown:
        md_path = args.markdown if args.markdown.is_absolute() else ROOT_DIR / args.markdown
        errors.extend(validate_markdown_file(md_path))

    if errors:
        print("Validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"Validation PASSED ({len(svg_files)} SVG file(s) checked, config OK).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
