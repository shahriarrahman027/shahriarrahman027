"""SVG and profile asset generator for shahriarrahman027's GitHub dashboard."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
from typing import Any, Callable


ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "profile" / "config.json"
ASSETS_DIR = ROOT_DIR / "assets"


@dataclass(frozen=True)
class Theme:
    """Design-system palette and typography tokens."""

    bg_primary: str
    bg_secondary: str
    bg_card: str
    accent: str
    accent_muted: str
    accent_soft: str
    text_primary: str
    text_muted: str
    text_subtle: str
    border: str
    grid_dot: str
    font_sans: str
    font_mono: str

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Theme":
        return cls(**data)


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    """Load profile configuration JSON."""
    return json.loads(path.read_text(encoding="utf-8"))


def svg_attrs(attrs: dict[str, Any]) -> str:
    """Format XML attributes cleanly, converting underscores to hyphens."""
    parts: list[str] = []
    for key, value in attrs.items():
        if value is None:
            continue
        attr_name = key.replace("_", "-")
        parts.append(f'{attr_name}="{escape(str(value), quote=True)}"')
    return " ".join(parts)


def el(tag: str, content: str = "", **attrs: Any) -> str:
    """Build an XML/SVG element."""
    attr_str = svg_attrs(attrs)
    open_tag = f"<{tag} {attr_str}>" if attr_str else f"<{tag}>"
    if content == "":
        return f"<{tag} {attr_str} />" if attr_str else f"<{tag} />"
    return f"{open_tag}{content}</{tag}>"


def text_el(
    x: int | float,
    y: int | float,
    value: str,
    *,
    fill: str,
    font_family: str,
    font_size: int | float,
    font_weight: int | str = 400,
    letter_spacing: str | None = None,
    text_anchor: str | None = None,
    css_class: str | None = None,
) -> str:
    """Build an escaped SVG <text> node."""
    attrs: dict[str, Any] = {
        "x": x,
        "y": y,
        "fill": fill,
        "font_family": font_family,
        "font_size": font_size,
        "font_weight": font_weight,
        "letter_spacing": letter_spacing,
        "text_anchor": text_anchor,
        "class": css_class,
    }
    return el("text", escape(value), **attrs)


def corner_brackets(
    x: float,
    y: float,
    w: float,
    h: float,
    size: float,
    stroke: str,
    stroke_width: float = 1.5,
) -> list[str]:
    """Return four L-shaped tactical corner markers inside a frame."""
    x2 = x + w
    y2 = y + h
    paths = [
        f"M {x} {y + size} L {x} {y} L {x + size} {y}",
        f"M {x2 - size} {y} L {x2} {y} L {x2} {y + size}",
        f"M {x} {y2 - size} L {x} {y2} L {x + size} {y2}",
        f"M {x2 - size} {y2} L {x2} {y2} L {x2} {y2 - size}",
    ]
    return [
        el(
            "path",
            d=d,
            fill="none",
            stroke=stroke,
            stroke_width=stroke_width,
            stroke_linecap="square",
        )
        for d in paths
    ]


def dot_matrix(
    x_start: int,
    y_start: int,
    cols: int,
    rows: int,
    step_x: int,
    step_y: int,
    fill: str,
    radius: float = 1.0,
) -> list[str]:
    """Render a subtle engineering dot matrix background."""
    dots: list[str] = []
    for row in range(rows):
        cy = y_start + row * step_y
        for col in range(cols):
            cx = x_start + col * step_x
            dots.append(el("circle", cx=cx, cy=cy, r=radius, fill=fill))
    return dots


def svg_document(
    width: int,
    height: int,
    title: str,
    desc: str,
    styles: str,
    body: list[str],
) -> str:
    """Wrap elements in a self-contained SVG document safe for GitHub README."""
    joined_body = "\n  ".join(body)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{escape(title, quote=True)}">\n'
        f"  <title>{escape(title)}</title>\n"
        f"  <desc>{escape(desc)}</desc>\n"
        f"  <style>\n{styles}\n  </style>\n"
        f"  {joined_body}\n"
        f"</svg>\n"
    )


def render_header(config: dict[str, Any]) -> str:
    """Generate Milestone 1: Animated Identity Header (assets/header.svg)."""
    t = Theme.from_dict(config["theme"])
    identity = config["identity"]

    width, height = 760, 224
    styles = f"""
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    @keyframes ringExpand {{
      0% {{ transform: scale(0.85); opacity: 0.85; }}
      100% {{ transform: scale(2.1); opacity: 0; }}
    }}
    @keyframes drawRule {{
      0% {{ stroke-dashoffset: 420; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes scanSweep {{
      0% {{ transform: translateX(0px); opacity: 0.25; }}
      50% {{ opacity: 1; }}
      100% {{ transform: translateX(176px); opacity: 0.25; }}
    }}
    @keyframes cursorBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes pxWaveA {{
      0%, 100% {{ fill: {t.border}; }}
      25% {{ fill: {t.accent_muted}; }}
      50% {{ fill: {t.accent}; }}
      75% {{ fill: {t.accent_muted}; }}
    }}
    @keyframes pxWaveB {{
      0%, 100% {{ fill: {t.accent_muted}; }}
      35% {{ fill: {t.border}; }}
      70% {{ fill: {t.accent}; }}
    }}
    @keyframes pxWaveC {{
      0%, 100% {{ fill: {t.grid_dot}; }}
      40% {{ fill: {t.accent_muted}; }}
      60% {{ fill: {t.text_primary}; }}
      80% {{ fill: {t.border}; }}
    }}
    .status-dot {{
      animation: pulseDot 2.4s ease-in-out infinite;
    }}
    .status-ring {{
      transform-box: fill-box;
      transform-origin: center;
      animation: ringExpand 2.4s cubic-bezier(0.2, 0.7, 0.4, 1) infinite;
    }}
    .accent-rule {{
      stroke-dasharray: 420;
      animation: drawRule 1.4s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .scan-bar {{
      animation: scanSweep 4.8s ease-in-out infinite alternate;
    }}
    .cursor-blink {{
      animation: cursorBlink 1.1s steps(1, end) infinite;
    }}
    .px-a {{ animation: pxWaveA 3.6s steps(1, end) infinite; }}
    .px-b {{ animation: pxWaveB 4.2s steps(1, end) infinite; }}
    .px-c {{ animation: pxWaveC 5.0s steps(1, end) infinite; }}
    """.strip()

    elements: list[str] = []

    # Primary panel canvas and subtle engineering dot grid
    elements.append(
        el(
            "rect",
            x=1,
            y=1,
            width=width - 2,
            height=height - 2,
            rx=10,
            fill=t.bg_primary,
            stroke=t.border,
            stroke_width=1.2,
        )
    )
    elements.extend(dot_matrix(28, 56, 26, 7, 28, 20, t.grid_dot, radius=0.9))

    # Top bar container
    elements.append(
        el(
            "rect",
            x=2,
            y=2,
            width=width - 4,
            height=36,
            rx=9,
            fill=t.bg_secondary,
        )
    )
    elements.append(
        el(
            "rect",
            x=2,
            y=26,
            width=width - 4,
            height=12,
            fill=t.bg_secondary,
        )
    )
    elements.append(
        el(
            "line",
            x1=1,
            y1=38,
            x2=width - 1,
            y2=38,
            stroke=t.border,
            stroke_width=1,
        )
    )

    # Top-center avatar docking marker (connects visually to live avatar in README)
    elements.append(
        el(
            "rect",
            x=348,
            y=1,
            width=64,
            height=3,
            fill=t.accent,
        )
    )

    # Status beacon + top bar telemetry text
    elements.append(
        el(
            "circle",
            cx=26,
            cy=20,
            r=4.2,
            fill="none",
            stroke=t.accent,
            stroke_width=1.1,
            css_class="status-ring",
        )
    )
    elements.append(
        el(
            "circle",
            cx=26,
            cy=20,
            r=3.4,
            fill=t.accent,
            css_class="status-dot",
        )
    )
    elements.append(
        text_el(
            40,
            24,
            identity["system_tag"],
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=10.5,
            font_weight=500,
            letter_spacing="0.08em",
        )
    )
    elements.append(
        text_el(
            width - 24,
            24,
            f"{identity['short_affiliation']}  //  AI · ML · WRITING · FILM",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=10,
            font_weight=500,
            letter_spacing="0.07em",
            text_anchor="end",
        )
    )

    # Tactical crimson + zinc corner accents inside main hero zone
    elements.extend(corner_brackets(14, 48, width - 28, 134, 8, t.border, 1.1))
    elements.extend(corner_brackets(14, 48, 18, 18, 6, t.accent, 1.4)[:1])

    # Left hero identity block
    elements.append(el("rect", x=28, y=62, width=7, height=7, fill=t.accent))
    elements.append(
        text_el(
            43,
            69,
            "OPERATOR IDENTITY",
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=10,
            font_weight=600,
            letter_spacing="0.16em",
        )
    )
    elements.append(
        text_el(
            26,
            117,
            identity["display_name"],
            fill=t.text_primary,
            font_family=t.font_sans,
            font_size=46,
            font_weight=800,
            letter_spacing="0.10em",
        )
    )
    elements.append(
        text_el(
            29,
            135,
            f"{identity['name'].upper()}  ·  @{identity['username']}",
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=10.5,
            font_weight=500,
            letter_spacing="0.08em",
        )
    )

    # Animated crimson accent line
    elements.append(
        el(
            "line",
            x1=28,
            y1=146,
            x2=448,
            y2=146,
            stroke=t.border,
            stroke_width=1.5,
        )
    )
    elements.append(
        el(
            "line",
            x1=28,
            y1=146,
            x2=448,
            y2=146,
            stroke=t.accent,
            stroke_width=2,
            css_class="accent-rule",
        )
    )

    # Tagline with crisp crimson separators using <tspan> for cross-OS font alignment
    tagline_parts = [part.strip() for part in identity["tagline"].split("/")]
    tagline_spans: list[str] = []
    for idx, part in enumerate(tagline_parts):
        span_fill = t.text_primary if idx == 1 else t.text_muted
        span_weight = "600" if idx == 1 else "500"
        tagline_spans.append(
            f'<tspan fill="{span_fill}" font-weight="{span_weight}">{escape(part)}</tspan>'
        )
        if idx < len(tagline_parts) - 1:
            tagline_spans.append(
                f'<tspan fill="{t.accent}" font-weight="700">  /  </tspan>'
            )
    elements.append(
        f'<text x="28" y="167" font-family="{escape(t.font_mono, quote=True)}" '
        f'font-size="11.5" letter-spacing="0.06em">{"".join(tagline_spans)}</text>'
    )

    # Right-side telemetry card
    panel_x, panel_y, panel_w, panel_h = 498, 54, 236, 120
    elements.append(
        el(
            "rect",
            x=panel_x,
            y=panel_y,
            width=panel_w,
            height=panel_h,
            rx=6,
            fill=t.bg_card,
            stroke=t.border,
            stroke_width=1,
        )
    )
    elements.append(
        text_el(
            panel_x + 12,
            panel_y + 19,
            "TELEMETRY // MATRIX",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=9.5,
            font_weight=600,
            letter_spacing="0.11em",
        )
    )

    # Mini animated 8x3 pixel matrix inside telemetry card
    px_classes = [
        ["px-a", "px-b", "px-c", "px-a", "px-b", "px-c", "px-a", "px-b"],
        ["px-c", "px-a", "px-b", "px-c", "px-a", "px-b", "px-c", "px-a"],
        ["px-b", "px-c", "px-a", "px-b", "px-c", "px-a", "px-b", "px-c"],
    ]
    for r_idx, row_cls in enumerate(px_classes):
        for c_idx, cls_name in enumerate(row_cls):
            delay = f"{(r_idx * 0.28 + c_idx * 0.14):.2f}s"
            elements.append(
                el(
                    "rect",
                    x=panel_x + 154 + c_idx * 9,
                    y=panel_y + 10 + r_idx * 8,
                    width=6,
                    height=5,
                    fill=t.border,
                    shape_rendering="crispEdges",
                    css_class=cls_name,
                    style=f"animation-delay: {delay};",
                )
            )

    elements.append(
        el(
            "line",
            x1=panel_x + 12,
            y1=panel_y + 40,
            x2=panel_x + panel_w - 12,
            y2=panel_y + 40,
            stroke=t.border,
            stroke_width=1,
        )
    )

    rows = [
        ("ORG", "SynitySoft · Haalkhata"),
        ("FOCUS", "AI / ML / NLP / CV"),
        ("CRAFT", "Writing · Storytelling"),
        ("MODE", "Building & Exploring"),
    ]
    for idx, (key, val) in enumerate(rows):
        ry = panel_y + 58 + idx * 17
        elements.append(
            text_el(
                panel_x + 12,
                ry,
                key,
                fill=t.accent if idx == 3 else t.text_subtle,
                font_family=t.font_mono,
                font_size=9.5,
                font_weight=600,
                letter_spacing="0.08em",
            )
        )
        if idx == 3:
            elements.append(
                f'<text x="{panel_x + 60}" y="{ry}" fill="{t.text_primary}" '
                f'font-family="{escape(t.font_mono, quote=True)}" font-size="9.6" font-weight="500">'
                f'{escape(val)}<tspan class="cursor-blink" fill="{t.accent}" font-weight="700"> _</tspan></text>'
            )
        else:
            elements.append(
                text_el(
                    panel_x + 60,
                    ry,
                    val,
                    fill=t.text_muted,
                    font_family=t.font_mono,
                    font_size=9.6,
                    font_weight=500,
                )
            )

    # Bottom footer bar inside header
    elements.append(
        el(
            "rect",
            x=2,
            y=188,
            width=width - 4,
            height=34,
            rx=9,
            fill=t.bg_secondary,
        )
    )
    elements.append(
        el(
            "rect",
            x=2,
            y=188,
            width=width - 4,
            height=12,
            fill=t.bg_secondary,
        )
    )
    elements.append(
        el(
            "line",
            x1=1,
            y1=188,
            x2=width - 1,
            y2=188,
            stroke=t.border,
            stroke_width=1,
        )
    )
    elements.append(
        text_el(
            24,
            209,
            f"GITHUB.COM/{identity['username'].upper()}",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=9.5,
            font_weight=500,
            letter_spacing="0.09em",
        )
    )

    # Scanning rail in center of footer strip
    elements.append(
        el(
            "rect",
            x=270,
            y=204,
            width=220,
            height=3,
            rx=1.5,
            fill=t.border,
        )
    )
    elements.append(
        el(
            "rect",
            x=270,
            y=204,
            width=44,
            height=3,
            rx=1.5,
            fill=t.accent,
            css_class="scan-bar",
        )
    )
    elements.append(
        text_el(
            width - 24,
            209,
            "CONTROL PANEL // v1.0",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=9.5,
            font_weight=500,
            letter_spacing="0.09em",
            text_anchor="end",
        )
    )

    return svg_document(
        width=width,
        height=height,
        title=f"{identity['display_name']} — Developer Dashboard Header",
        desc=f"{identity['name']} ({identity['tagline']})",
        styles=styles,
        body=elements,
    )


BUILDERS: dict[str, tuple[Path, Callable[[dict[str, Any]], str]]] = {
    "header": (ASSETS_DIR / "header.svg", render_header),
}


def generate(targets: list[str] | None = None) -> list[Path]:
    """Generate selected SVG assets from profile/config.json."""
    config = load_config()
    selected = targets if targets else list(BUILDERS.keys())
    written: list[Path] = []
    for name in selected:
        if name not in BUILDERS:
            raise ValueError(f"Unknown target '{name}'. Available: {', '.join(BUILDERS)}")
        out_path, builder = BUILDERS[name]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(builder(config), encoding="utf-8")
        written.append(out_path)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVG assets.")
    parser.add_argument(
        "--targets",
        nargs="+",
        choices=sorted(BUILDERS.keys()),
        help="Specific asset targets to build (defaults to all implemented targets).",
    )
    args = parser.parse_args()
    written = generate(args.targets)
    for path in written:
        print(f"Generated {path.relative_to(ROOT_DIR)}")


if __name__ == "__main__":
    main()
