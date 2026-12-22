"""SVG and Markdown generator for shahriarrahman027's GitHub profile dashboard."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
import textwrap
from typing import Any, Callable


ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "profile" / "config.json"
ASSETS_DIR = ROOT_DIR / "assets"
PREVIEW_PATH = ROOT_DIR / "PREVIEW.md"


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
    """Format XML attributes cleanly, converting Python-safe names to SVG attributes."""
    parts: list[str] = []
    for key, value in attrs.items():
        if value is None:
            continue
        attr_name = "class" if key == "css_class" else key.replace("_", "-")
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
    return el(
        "text",
        escape(value),
        x=x,
        y=y,
        fill=fill,
        font_family=font_family,
        font_size=font_size,
        font_weight=font_weight,
        letter_spacing=letter_spacing,
        text_anchor=text_anchor,
        css_class=css_class,
    )


def corner_brackets(
    x: float,
    y: float,
    w: float,
    h: float,
    size: float,
    stroke: str,
    stroke_width: float = 1.4,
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


def dot_grid_defs(
    pattern_id: str,
    step_x: int,
    step_y: int,
    fill: str,
    radius: float = 0.9,
) -> str:
    """Define a lightweight repeating SVG dot-grid pattern."""
    dot = el("circle", cx=step_x / 2, cy=step_y / 2, r=radius, fill=fill)
    pattern = el(
        "pattern",
        dot,
        id=pattern_id,
        width=step_x,
        height=step_y,
        patternUnits="userSpaceOnUse",
    )
    return el("defs", pattern)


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
    style_block = f"  <style>\n{styles}\n  </style>\n" if styles.strip() else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{escape(title, quote=True)}">\n'
        f"  <title>{escape(title)}</title>\n"
        f"  <desc>{escape(desc)}</desc>\n"
        f"{style_block}"
        f"  {joined_body}\n"
        f"</svg>\n"
    )


def panel_chrome(
    width: int,
    height: int,
    section_index: str,
    section_title: str,
    right_meta: str,
    t: Theme,
    *,
    bar_height: int = 34,
) -> list[str]:
    """Render shared outer dashboard frame and section top bar."""
    items: list[str] = [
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
        ),
        el(
            "rect",
            x=2,
            y=2,
            width=width - 4,
            height=bar_height,
            rx=9,
            fill=t.bg_secondary,
        ),
        el(
            "rect",
            x=2,
            y=bar_height - 10,
            width=width - 4,
            height=12,
            fill=t.bg_secondary,
        ),
        el(
            "line",
            x1=1,
            y1=bar_height + 2,
            x2=width - 1,
            y2=bar_height + 2,
            stroke=t.border,
            stroke_width=1,
        ),
        el("rect", x=18, y=14, width=6, height=6, fill=t.accent),
        text_el(
            32,
            21,
            f"{section_index} // {section_title}",
            fill=t.text_primary,
            font_family=t.font_mono,
            font_size=11,
            font_weight=600,
            letter_spacing="0.09em",
        ),
        text_el(
            width - 18,
            21,
            right_meta,
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=10,
            font_weight=500,
            letter_spacing="0.08em",
            text_anchor="end",
        ),
    ]
    return items


def pill_chip(
    x: float,
    y: float,
    label: str,
    t: Theme,
    *,
    fill: str | None = None,
    stroke: str | None = None,
    text_fill: str | None = None,
    dot_fill: str | None = None,
    font_size: float = 10,
    char_width: float = 6.2,
    height: float = 22,
) -> tuple[list[str], float]:
    """Render a compact monospace tag pill and return (elements, width)."""
    has_dot = dot_fill is not None
    pad_left = 18 if has_dot else 10
    pad_right = 10
    pill_w = round(pad_left + len(label) * char_width + pad_right, 1)
    nodes: list[str] = [
        el(
            "rect",
            x=x,
            y=y,
            width=pill_w,
            height=height,
            rx=4,
            fill=fill or t.bg_secondary,
            stroke=stroke or t.border,
            stroke_width=1,
        )
    ]
    if has_dot:
        nodes.append(
            el(
                "rect",
                x=x + 8,
                y=y + (height - 5) / 2,
                width=5,
                height=5,
                fill=dot_fill,
                shape_rendering="crispEdges",
            )
        )
    nodes.append(
        text_el(
            x + pad_left,
            y + height / 2 + 3.5,
            label,
            fill=text_fill or t.text_muted,
            font_family=t.font_mono,
            font_size=font_size,
            font_weight=500,
        )
    )
    return nodes, pill_w


def pill_rows(
    start_x: float,
    start_y: float,
    max_width: float,
    labels: list[str],
    t: Theme,
    *,
    gap_x: float = 7,
    gap_y: float = 7,
    fill: str | None = None,
    stroke: str | None = None,
    text_fill: str | None = None,
    dot_fill: str | None = None,
    font_size: float = 10,
    char_width: float = 6.2,
    height: float = 22,
) -> list[str]:
    """Lay out tag pills left-to-right with automatic line wrapping."""
    nodes: list[str] = []
    cx = start_x
    cy = start_y
    for label in labels:
        chip_nodes, chip_w = pill_chip(
            0,
            0,
            label,
            t,
            fill=fill,
            stroke=stroke,
            text_fill=text_fill,
            dot_fill=dot_fill,
            font_size=font_size,
            char_width=char_width,
            height=height,
        )
        if cx > start_x and (cx - start_x + chip_w) > max_width:
            cx = start_x
            cy += height + gap_y
        # Re-render at final coordinates
        final_nodes, _ = pill_chip(
            cx,
            cy,
            label,
            t,
            fill=fill,
            stroke=stroke,
            text_fill=text_fill,
            dot_fill=dot_fill,
            font_size=font_size,
            char_width=char_width,
            height=height,
        )
        nodes.extend(final_nodes)
        cx += chip_w + gap_x
    return nodes


def compile_pixel_rows(
    rows: list[str],
    palette: dict[str, str],
    origin_x: float,
    origin_y: float,
    pixel_size: int,
) -> list[str]:
    """Merge horizontal runs of identical pixel tokens into crisp <rect> spans."""
    rects: list[str] = []
    for r_idx, row in enumerate(rows):
        col = 0
        while col < len(row):
            token = row[col]
            if token == "." or token not in palette:
                col += 1
                continue
            run_end = col + 1
            while run_end < len(row) and row[run_end] == token:
                run_end += 1
            rects.append(
                el(
                    "rect",
                    x=origin_x + col * pixel_size,
                    y=origin_y + r_idx * pixel_size,
                    width=(run_end - col) * pixel_size,
                    height=pixel_size,
                    fill=palette[token],
                    shape_rendering="crispEdges",
                )
            )
            col = run_end
    return rects


def render_header(config: dict[str, Any]) -> str:
    """Section 01: Animated Identity Header (assets/header.svg)."""
    t = Theme.from_dict(config["theme"])
    identity = config["identity"]

    width, height = 760, 228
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
      0% {{ stroke-dashoffset: 388; }}
      100% {{ stroke-dashoffset: 0; }}
    }}
    @keyframes scanSweep {{
      0% {{ transform: translateX(0px); opacity: 0.3; }}
      50% {{ opacity: 1; }}
      100% {{ transform: translateX(176px); opacity: 0.3; }}
    }}
    @keyframes cursorBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes pxWaveA {{
      0%, 100% {{ fill: {t.accent}; }}
      30% {{ fill: {t.accent_muted}; }}
      65% {{ fill: {t.border}; }}
    }}
    @keyframes pxWaveB {{
      0%, 100% {{ fill: {t.border}; }}
      35% {{ fill: {t.accent}; }}
      70% {{ fill: {t.accent_muted}; }}
    }}
    @keyframes pxWaveC {{
      0%, 100% {{ fill: {t.accent_muted}; }}
      40% {{ fill: {t.text_primary}; }}
      75% {{ fill: {t.border}; }}
    }}
    .status-dot {{ animation: pulseDot 2.4s ease-in-out infinite; }}
    .status-ring {{
      transform-box: fill-box;
      transform-origin: center;
      animation: ringExpand 2.4s cubic-bezier(0.2, 0.7, 0.4, 1) infinite;
    }}
    .accent-rule {{
      stroke-dasharray: 388;
      animation: drawRule 1.2s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .scan-bar {{ animation: scanSweep 4.8s ease-in-out infinite alternate; }}
    .cursor-blink {{ animation: cursorBlink 1.1s steps(1, end) infinite; }}
    .px-a {{ animation: pxWaveA 3.6s steps(1, end) infinite; }}
    .px-b {{ animation: pxWaveB 4.2s steps(1, end) infinite; }}
    .px-c {{ animation: pxWaveC 5.0s steps(1, end) infinite; }}
    """.strip()

    elements: list[str] = [
        dot_grid_defs("headerDotGrid", 28, 20, t.grid_dot, radius=0.9),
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
        ),
        el("rect", x=14, y=46, width=width - 28, height=138, fill="url(#headerDotGrid)"),
        el("rect", x=2, y=2, width=width - 4, height=36, rx=9, fill=t.bg_secondary),
        el("rect", x=2, y=26, width=width - 4, height=12, fill=t.bg_secondary),
        el("line", x1=1, y1=38, x2=width - 1, y2=38, stroke=t.border, stroke_width=1),
        # Clean centered crimson docking strip beneath the avatar
        el("rect", x=338, y=1, width=84, height=3, fill=t.accent),
        el("circle", cx=26, cy=20, r=4.2, fill="none", stroke=t.accent, stroke_width=1.1, css_class="status-ring"),
        el("circle", cx=26, cy=20, r=3.4, fill=t.accent, css_class="status-dot"),
        text_el(
            40,
            24,
            identity["system_tag"],
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=11,
            font_weight=500,
            letter_spacing="0.07em",
        ),
        text_el(
            width - 24,
            24,
            identity["header_subtitle"],
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=10.5,
            font_weight=500,
            letter_spacing="0.06em",
            text_anchor="end",
        ),
    ]

    elements.extend(corner_brackets(14, 48, width - 28, 134, 8, t.border, 1.1))
    elements.append(corner_brackets(14, 48, width - 28, 134, 8, t.accent, 1.4)[0])
    elements.append(corner_brackets(14, 48, width - 28, 134, 8, t.accent, 1.4)[3])
    elements.append(
        el("line", x1=474, y1=54, x2=474, y2=176, stroke=t.border, stroke_width=1, stroke_dasharray="3 4")
    )

    # Identity hero copy
    elements.extend([
        el("rect", x=28, y=62, width=7, height=7, fill=t.accent),
        text_el(
            43,
            69,
            "OPERATOR IDENTITY",
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=10.5,
            font_weight=600,
            letter_spacing="0.14em",
        ),
        text_el(
            26,
            118,
            identity["display_name"],
            fill=t.text_primary,
            font_family=t.font_sans,
            font_size=46,
            font_weight=800,
            letter_spacing="0.10em",
        ),
        text_el(
            29,
            136,
            f"{identity['name'].upper()}  ·  @{identity['username']}",
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=11,
            font_weight=500,
            letter_spacing="0.07em",
        ),
        el("line", x1=28, y1=148, x2=416, y2=148, stroke=t.border, stroke_width=1.5),
        el("line", x1=28, y1=148, x2=416, y2=148, stroke=t.accent, stroke_width=2, css_class="accent-rule"),
    ])

    tagline_parts = [part.strip() for part in identity["tagline"].split("/")]
    tagline_spans: list[str] = []
    for idx, part in enumerate(tagline_parts):
        span_fill = t.text_primary if idx == 1 else t.text_muted
        span_weight = "600" if idx == 1 else "500"
        tagline_spans.append(
            f'<tspan fill="{span_fill}" font-weight="{span_weight}">{escape(part)}</tspan>'
        )
        if idx < len(tagline_parts) - 1:
            tagline_spans.append(f'<tspan fill="{t.accent}" font-weight="700">  /  </tspan>')
    elements.append(
        f'<text x="28" y="169" font-family="{escape(t.font_mono, quote=True)}" '
        f'font-size="11.5" letter-spacing="0.05em">{"".join(tagline_spans)}</text>'
    )

    # Right telemetry panel
    panel_x, panel_y, panel_w, panel_h = 492, 54, 242, 122
    elements.extend([
        el("rect", x=panel_x, y=panel_y, width=panel_w, height=panel_h, rx=6, fill=t.bg_card, stroke=t.border, stroke_width=1),
        text_el(
            panel_x + 12,
            panel_y + 20,
            "TELEMETRY // MATRIX",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=10,
            font_weight=600,
            letter_spacing="0.10em",
        ),
    ])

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
                    x=panel_x + 160 + c_idx * 9,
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
        el("line", x1=panel_x + 12, y1=panel_y + 41, x2=panel_x + panel_w - 12, y2=panel_y + 41, stroke=t.border, stroke_width=1)
    )

    for idx, row in enumerate(identity["telemetry_rows"]):
        ry = panel_y + 59 + idx * 17
        highlight = bool(row.get("highlight"))
        elements.append(
            text_el(
                panel_x + 12,
                ry,
                row["key"],
                fill=t.accent if highlight else t.text_subtle,
                font_family=t.font_mono,
                font_size=10,
                font_weight=600,
                letter_spacing="0.08em",
            )
        )
        elements.append(
            text_el(
                panel_x + 62,
                ry,
                row["value"],
                fill=t.text_primary if highlight else t.text_muted,
                font_family=t.font_mono,
                font_size=10,
                font_weight=500,
            )
        )
    elements.append(
        el(
            "rect",
            x=panel_x + 202,
            y=panel_y + 102,
            width=5.5,
            height=9.5,
            fill=t.accent,
            shape_rendering="crispEdges",
            css_class="cursor-blink",
        )
    )

    # Bottom footer rail inside header
    elements.extend([
        el("rect", x=2, y=192, width=width - 4, height=34, rx=9, fill=t.bg_secondary),
        el("rect", x=2, y=192, width=width - 4, height=12, fill=t.bg_secondary),
        el("line", x1=1, y1=192, x2=width - 1, y2=192, stroke=t.border, stroke_width=1),
        text_el(
            24,
            213,
            f"GITHUB.COM/{identity['username'].upper()}",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=10,
            font_weight=500,
            letter_spacing="0.08em",
        ),
        el("rect", x=270, y=208, width=220, height=3, rx=1.5, fill=t.border),
        el("rect", x=270, y=208, width=44, height=3, rx=1.5, fill=t.accent, css_class="scan-bar"),
        text_el(
            width - 24,
            213,
            "CONTROL PANEL // v1.0",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=10,
            font_weight=500,
            letter_spacing="0.08em",
            text_anchor="end",
        ),
    ])

    return svg_document(
        width=width,
        height=height,
        title=f"{identity['display_name']} — Developer Dashboard Header",
        desc=f"{identity['name']} ({identity['tagline']})",
        styles=styles,
        body=elements,
    )


def render_about(config: dict[str, Any]) -> str:
    """Section 02: Operator Introduction Panel (assets/about.svg)."""
    t = Theme.from_dict(config["theme"])
    identity = config["identity"]
    about = identity["about"]

    width, height = 760, 222
    elements = panel_chrome(
        width,
        height,
        "02",
        "ABOUT_ME",
        identity["affiliation"].upper(),
        t,
    )

    # Left & Right internal cards
    card_y, card_h = 48, 122
    elements.extend([
        el("rect", x=16, y=card_y, width=358, height=card_h, rx=6, fill=t.bg_card, stroke=t.border, stroke_width=1),
        el("rect", x=386, y=card_y, width=358, height=card_h, rx=6, fill=t.bg_card, stroke=t.border, stroke_width=1),
        el("rect", x=16, y=card_y + 12, width=3, height=18, fill=t.accent),
        el("rect", x=386, y=card_y + 12, width=3, height=18, fill=t.accent),
        text_el(30, card_y + 24, about["engineering_title"], fill=t.text_primary, font_family=t.font_mono, font_size=11, font_weight=700, letter_spacing="0.08em"),
        text_el(400, card_y + 24, about["creative_title"], fill=t.text_primary, font_family=t.font_mono, font_size=11, font_weight=700, letter_spacing="0.08em"),
    ])

    for i, line in enumerate(about["engineering_lines"]):
        elements.append(
            text_el(30, card_y + 49 + i * 17, line, fill=t.text_muted, font_family=t.font_sans, font_size=11.4, font_weight=400)
        )
    for i, line in enumerate(about["creative_lines"]):
        elements.append(
            text_el(400, card_y + 49 + i * 17, line, fill=t.text_muted, font_family=t.font_sans, font_size=11.4, font_weight=400)
        )

    elements.append(
        text_el(
            400,
            card_y + 107,
            identity["aspirations"],
            fill=t.text_primary,
            font_family=t.font_mono,
            font_size=10,
            font_weight=600,
        )
    )

    # Bottom interest tags strip
    elements.extend(
        pill_rows(
            16,
            182,
            width - 32,
            about["tags"],
            t,
            fill=t.bg_secondary,
            stroke=t.border,
            text_fill=t.text_muted,
            dot_fill=t.accent,
            font_size=9.8,
            char_width=5.8,
            height=24,
            gap_x=8,
        )
    )

    return svg_document(
        width=width,
        height=height,
        title="About Md. Shahriar Rahman",
        desc="CSE undergraduate at Daffodil International University exploring AI, ML, NLP, software engineering, and storytelling.",
        styles="",
        body=elements,
    )


def render_pixel_avatar(config: dict[str, Any]) -> str:
    """Section 03: Original Animated Pixel-Art Console (assets/pixel-avatar.svg)."""
    t = Theme.from_dict(config["theme"])

    width, height = 760, 260
    px = 7
    sprite_x, sprite_y = 60, 62  # 24*7 = 168x168 inside 256x194 monitor frame

    palette = {
        "0": t.bg_primary,
        "1": t.bg_card,
        "2": t.border,
        "3": "#3F3F46",
        "4": t.text_muted,
        "5": "#D4D4D8",
        "6": t.text_primary,
        "R": t.accent,
        "M": t.accent_muted,
    }

    portrait_rows = [
        "........................",
        ".......0000000000.......",
        ".....00111331111100.....",
        "....0113311111131110....",
        "...011111111111111110...",
        "...011110000000011110...",
        "...011005555555500110...",
        "...010555665555555010...",
        "...040555555555555040...",
        "...040000005500000040...",
        "...040655500005556040...",
        "...040655505505556040...",
        "....0000000550000000....",
        ".....05555544555550.....",
        ".....05555555555550.....",
        "......055544445550......",
        ".......0555555550.......",
        "........00444400........",
        ".....00011044011000.....",
        "....0112211RR1122110....",
        "...011221111111122110...",
        "...011110000000011110...",
        "...01110222RR22201110...",
        "...000002222222200000...",
    ]

    styles = f"""
    @keyframes eyeGaze {{
      0%, 22% {{ transform: translateX(0px); }}
      24%, 44% {{ transform: translateX(-{px}px); }}
      46%, 68% {{ transform: translateX(0px); }}
      70%, 88% {{ transform: translateX({px}px); }}
      90%, 100% {{ transform: translateX(0px); }}
    }}
    @keyframes eyeBlink {{
      0%, 89%, 96%, 100% {{ opacity: 0; }}
      90%, 95% {{ opacity: 1; }}
    }}
    @keyframes motePulse {{
      0%, 100% {{ opacity: 0.15; }}
      50% {{ opacity: 0.95; }}
    }}
    @keyframes recBlink {{
      0%, 54% {{ opacity: 1; }}
      55%, 100% {{ opacity: 0.2; }}
    }}
    @keyframes eqBarA {{
      0%, 100% {{ transform: scaleY(0.35); }}
      35% {{ transform: scaleY(0.95); }}
      70% {{ transform: scaleY(0.55); }}
    }}
    @keyframes eqBarB {{
      0%, 100% {{ transform: scaleY(0.8); }}
      40% {{ transform: scaleY(0.3); }}
      75% {{ transform: scaleY(1.0); }}
    }}
    @keyframes eqBarC {{
      0%, 100% {{ transform: scaleY(0.5); }}
      45% {{ transform: scaleY(0.9); }}
      80% {{ transform: scaleY(0.25); }}
    }}
    .eye-gaze {{ animation: eyeGaze 6.4s steps(1, end) infinite; }}
    .eye-blink {{ animation: eyeBlink 4.6s steps(1, end) infinite; }}
    .mote {{ animation: motePulse 2.8s steps(2, end) infinite; }}
    .rec-dot {{ animation: recBlink 1.6s steps(1, end) infinite; }}
    .eq-a, .eq-b, .eq-c {{
      transform-box: fill-box;
      transform-origin: bottom center;
    }}
    .eq-a {{ animation: eqBarA 1.8s steps(4, end) infinite; }}
    .eq-b {{ animation: eqBarB 2.1s steps(4, end) infinite; }}
    .eq-c {{ animation: eqBarC 1.5s steps(4, end) infinite; }}
    """.strip()

    elements = panel_chrome(
        width,
        height,
        "03",
        "PIXEL_CONSOLE",
        "CRISP_EDGES // CSS STEPS()",
        t,
    )

    # Left pixel viewport frame
    vp_x, vp_y, vp_w, vp_h = 16, 48, 256, 196
    elements.append(dot_grid_defs("pixelStageGrid", 14, 14, t.grid_dot, radius=0.8))
    elements.extend([
        el("rect", x=vp_x, y=vp_y, width=vp_w, height=vp_h, rx=6, fill=t.bg_secondary, stroke=t.border, stroke_width=1),
        el("rect", x=vp_x + 6, y=vp_y + 6, width=vp_w - 12, height=vp_h - 12, fill="url(#pixelStageGrid)"),
    ])
    elements.extend(corner_brackets(vp_x + 6, vp_y + 6, vp_w - 12, vp_h - 12, 7, t.accent, 1.3))

    # Subtle ambient pixel motes around sprite
    motes = [
        (34, 72, t.accent, "0.0s"),
        (244, 82, t.accent_muted, "0.7s"),
        (38, 178, t.border, "1.1s"),
        (240, 160, t.accent, "1.7s"),
        (232, 68, t.text_subtle, "0.4s"),
    ]
    for mx, my, mcolor, mdelay in motes:
        elements.append(
            el(
                "rect",
                x=mx,
                y=my,
                width=px,
                height=px,
                fill=mcolor,
                shape_rendering="crispEdges",
                css_class="mote",
                style=f"animation-delay: {mdelay};",
            )
        )

    # Pixel sprite base + animated eyes + blinking eyelids
    elements.extend(compile_pixel_rows(portrait_rows, palette, sprite_x, sprite_y, px))

    # Pupils inside 4px lenses (cols 7..8 and 15..16 on rows 10..11) + white glint
    pupil_nodes = [
        el("rect", x=sprite_x + 7 * px, y=sprite_y + 10 * px, width=2 * px, height=2 * px, fill=t.bg_primary, shape_rendering="crispEdges"),
        el("rect", x=sprite_x + 15 * px, y=sprite_y + 10 * px, width=2 * px, height=2 * px, fill=t.bg_primary, shape_rendering="crispEdges"),
        el("rect", x=sprite_x + 7 * px, y=sprite_y + 10 * px, width=px, height=px, fill=t.text_primary, shape_rendering="crispEdges"),
        el("rect", x=sprite_x + 15 * px, y=sprite_y + 10 * px, width=px, height=px, fill=t.text_primary, shape_rendering="crispEdges"),
    ]
    elements.append(el("g", "".join(pupil_nodes), css_class="eye-gaze"))

    # Eyelid blink overlay covering lens rows 10..11
    blink_nodes = [
        el("rect", x=sprite_x + 6 * px, y=sprite_y + 10 * px, width=4 * px, height=px, fill="#D4D4D8", shape_rendering="crispEdges"),
        el("rect", x=sprite_x + 6 * px, y=sprite_y + 11 * px, width=4 * px, height=px, fill=t.bg_primary, shape_rendering="crispEdges"),
        el("rect", x=sprite_x + 14 * px, y=sprite_y + 10 * px, width=4 * px, height=px, fill="#D4D4D8", shape_rendering="crispEdges"),
        el("rect", x=sprite_x + 14 * px, y=sprite_y + 11 * px, width=4 * px, height=px, fill=t.bg_primary, shape_rendering="crispEdges"),
    ]
    elements.append(el("g", "".join(blink_nodes), css_class="eye-blink"))

    # Viewport top corner REC beacon
    elements.extend([
        el("rect", x=vp_x + 16, y=vp_y + 14, width=6, height=6, fill=t.accent, shape_rendering="crispEdges", css_class="rec-dot"),
        text_el(vp_x + 28, vp_y + 20, "IDLE // 24x24", fill=t.text_subtle, font_family=t.font_mono, font_size=9.5, font_weight=600),
    ])

    # Right console panel
    rc_x, rc_y, rc_w, rc_h = 286, 48, 458, 196
    elements.extend([
        el("rect", x=rc_x, y=rc_y, width=rc_w, height=rc_h, rx=6, fill=t.bg_card, stroke=t.border, stroke_width=1),
        text_el(rc_x + 16, rc_y + 24, "OPERATOR CONSOLE  ·  SPRITE_027", fill=t.text_primary, font_family=t.font_mono, font_size=11, font_weight=700, letter_spacing="0.08em"),
        text_el(rc_x + rc_w - 16, rc_y + 24, "PURE SVG + CSS", fill=t.accent, font_family=t.font_mono, font_size=10, font_weight=600, text_anchor="end"),
        el("line", x1=rc_x + 16, y1=rc_y + 36, x2=rc_x + rc_w - 16, y2=rc_y + 36, stroke=t.border, stroke_width=1),
        text_el(rc_x + 16, rc_y + 57, "Custom pixel portrait built from code with synchronized blinking,", fill=t.text_muted, font_family=t.font_sans, font_size=11.5),
        text_el(rc_x + 16, rc_y + 74, "gaze tracking, ambient dust motes, and a stepped telemetry equalizer.", fill=t.text_muted, font_family=t.font_sans, font_size=11.5),
    ])

    # Stepped crimson & zinc pixel signal equalizer
    eq_x, eq_y = rc_x + 16, rc_y + 92
    elements.append(
        el("rect", x=eq_x, y=eq_y, width=rc_w - 32, height=54, rx=5, fill=t.bg_secondary, stroke=t.border, stroke_width=1)
    )
    bar_heights = [20, 34, 26, 38, 18, 30, 36, 22, 28, 38, 24, 32, 16, 34, 28, 20, 36, 24, 30, 18]
    bar_classes = ["eq-a", "eq-b", "eq-c"]
    for idx, bh in enumerate(bar_heights):
        bx = eq_x + 14 + idx * 20
        by = eq_y + 46 - bh
        is_crimson = idx % 3 == 0 or idx in {3, 9, 16}
        bfill = t.accent if idx in {3, 9, 16} else (t.accent_muted if is_crimson else t.border)
        bcls = bar_classes[idx % 3]
        bdelay = f"{(idx * 0.13):.2f}s"
        elements.append(
            el(
                "rect",
                x=bx,
                y=by,
                width=12,
                height=bh,
                fill=bfill,
                shape_rendering="crispEdges",
                css_class=bcls,
                style=f"animation-delay: {bdelay};",
            )
        )

    # Bottom pixel console tags
    elements.extend(
        pill_rows(
            rc_x + 16,
            rc_y + 158,
            rc_w - 32,
            ["AI / ML RESEARCH", "PYTHON SYSTEMS", "WRITING & FILMMAKING"],
            t,
            fill=t.bg_secondary,
            stroke=t.border,
            text_fill=t.text_muted,
            dot_fill=t.accent,
            font_size=10,
            char_width=6.1,
            height=22,
            gap_x=8,
        )
    )

    return svg_document(
        width=width,
        height=height,
        title="Animated Pixel-Art Developer Console",
        desc="Original SVG pixel-art portrait with blinking eyes, gaze shift, and stepped equalizer.",
        styles=styles,
        body=elements,
    )


def render_experience(config: dict[str, Any]) -> str:
    """Section 04: Professional Experience Cards (assets/experience.svg)."""
    t = Theme.from_dict(config["theme"])
    roles = config["experience"]

    width, height = 760, 152
    elements = panel_chrome(width, height, "04", "EXPERIENCE", "ROLES & ORGANIZATIONS", t)

    card_w, card_h = 356, 86
    for idx, item in enumerate(roles):
        cx = 16 + idx * (card_w + 16)
        cy = 50
        elements.extend([
            el("rect", x=cx, y=cy, width=card_w, height=card_h, rx=6, fill=t.bg_card, stroke=t.border, stroke_width=1),
            el("rect", x=cx, y=cy + 14, width=3, height=58, fill=t.accent),
            text_el(cx + 18, cy + 25, f"ROLE // {item['id']}", fill=t.accent, font_family=t.font_mono, font_size=9.5, font_weight=700, letter_spacing="0.10em"),
            text_el(cx + card_w - 16, cy + 25, item["scope"].upper(), fill=t.text_subtle, font_family=t.font_mono, font_size=9.5, font_weight=500, text_anchor="end"),
            text_el(cx + 18, cy + 50, item["organization"], fill=t.text_primary, font_family=t.font_sans, font_size=18, font_weight=700),
            text_el(cx + 18, cy + 71, item["role"], fill=t.text_muted, font_family=t.font_mono, font_size=11, font_weight=500),
        ])

    return svg_document(
        width=width,
        height=height,
        title="Professional Experience — SynitySoft & Haalkhata",
        desc="Co-Founder & Board Director at SynitySoft; Backend, AI & Production Engineer at Haalkhata.",
        styles="",
        body=elements,
    )


def render_section_header(
    section_index: str,
    title: str,
    subtitle: str,
    t: Theme,
) -> str:
    """Compact 760x44 dashboard section divider banner."""
    width, height = 760, 44
    elements = [
        el("rect", x=1, y=1, width=width - 2, height=height - 2, rx=8, fill=t.bg_secondary, stroke=t.border, stroke_width=1.2),
        el("rect", x=16, y=18, width=8, height=8, fill=t.accent, shape_rendering="crispEdges"),
        text_el(32, 26, f"{section_index} // {title}", fill=t.text_primary, font_family=t.font_mono, font_size=11.5, font_weight=700, letter_spacing="0.09em"),
        text_el(width - 16, 26, subtitle, fill=t.text_subtle, font_family=t.font_mono, font_size=10, font_weight=500, letter_spacing="0.07em", text_anchor="end"),
    ]
    return svg_document(
        width=width,
        height=height,
        title=f"{section_index} {title}",
        desc=subtitle,
        styles="",
        body=elements,
    )


def render_project_card(project: dict[str, Any], t: Theme, *, full_width: bool = False) -> str:
    """Section 05: Individual Clickable Project Card SVG."""
    width = 760 if full_width else 376
    height = 172 if full_width else 192
    wrap_cols = 82 if full_width else 44
    desc_lines = textwrap.wrap(project["description"], width=wrap_cols)[:3]

    title_size = 19 if full_width else 17
    desc_size = 12.6 if full_width else 11.5
    pill_size = 10.4 if full_width else 9.5
    pill_cw = 6.3 if full_width else 5.9

    elements: list[str] = [
        el("rect", x=1, y=1, width=width - 2, height=height - 2, rx=8, fill=t.bg_card, stroke=t.border, stroke_width=1.2),
        el("rect", x=1, y=14, width=3.5, height=height - 28, fill=t.accent),
        text_el(18, 26, f"PRJ // {project['index']}", fill=t.accent, font_family=t.font_mono, font_size=10.2, font_weight=700, letter_spacing="0.10em"),
        text_el(width - 16, 26, project["category"].upper(), fill=t.text_subtle, font_family=t.font_mono, font_size=9.8, font_weight=500, text_anchor="end"),
        el("line", x1=16, y1=36, x2=width - 16, y2=36, stroke=t.border, stroke_width=1),
        text_el(18, 62, project["name"], fill=t.text_primary, font_family=t.font_sans, font_size=title_size, font_weight=700),
    ]

    for idx, line in enumerate(desc_lines):
        elements.append(
            text_el(18, 85 + idx * 18, line, fill=t.text_muted, font_family=t.font_sans, font_size=desc_size)
        )

    pills_y = 132 if full_width else 128
    elements.extend(
        pill_rows(
            18,
            pills_y,
            width - (154 if full_width else 36),
            project["technologies"],
            t,
            fill=t.bg_secondary,
            stroke=t.border,
            text_fill=t.text_muted,
            dot_fill=None,
            font_size=pill_size,
            char_width=pill_cw,
            height=22 if full_width else 21,
            gap_x=6,
            gap_y=6,
        )
    )

    # Bottom right repository CTA hint
    cta_y = height - 16
    elements.append(
        text_el(
            width - 16,
            cta_y,
            "GITHUB REPO ->",
            fill=t.text_primary,
            font_family=t.font_mono,
            font_size=9.8,
            font_weight=600,
            letter_spacing="0.06em",
            text_anchor="end",
        )
    )

    return svg_document(
        width=width,
        height=height,
        title=f"{project['name']} — {project['category']}",
        desc=project["description"],
        styles="",
        body=elements,
    )


def render_tech_stack(config: dict[str, Any]) -> str:
    """Section 06: Technology Stack — Applied vs Exploring (assets/tech-stack.svg)."""
    t = Theme.from_dict(config["theme"])
    stack = config["tech_stack"]
    used = stack["used_in_projects"]
    exploring = stack["currently_exploring"]

    width, height = 760, 304
    elements = panel_chrome(
        width,
        height,
        "06",
        "TECHNOLOGY_STACK",
        "APPLIED VS EXPLORING",
        t,
    )

    # Tier 1 header
    elements.extend([
        el("rect", x=18, y=50, width=6, height=6, fill=t.text_primary, shape_rendering="crispEdges"),
        text_el(31, 56, used["label"], fill=t.text_primary, font_family=t.font_mono, font_size=10.5, font_weight=700, letter_spacing="0.09em"),
        text_el(width - 18, 56, used["subtitle"].upper(), fill=t.text_subtle, font_family=t.font_mono, font_size=9.5, text_anchor="end"),
    ])

    # 2x2 grid of applied project tool groups (generous height for multi-line groups)
    box_w = 356
    row_heights = [82, 60]
    row_ys = [68, 160]
    for idx, group in enumerate(used["groups"]):
        col = idx % 2
        row = idx // 2
        bx = 16 + col * (box_w + 16)
        by = row_ys[row]
        bh = row_heights[row]
        elements.extend([
            el("rect", x=bx, y=by, width=box_w, height=bh, rx=6, fill=t.bg_card, stroke=t.border, stroke_width=1),
            text_el(bx + 12, by + 18, group["title"], fill=t.text_subtle, font_family=t.font_mono, font_size=9.5, font_weight=600, letter_spacing="0.09em"),
        ])
        elements.extend(
            pill_rows(
                bx + 12,
                by + 27,
                box_w - 24,
                group["items"],
                t,
                fill=t.bg_secondary,
                stroke=t.border,
                text_fill=t.text_primary,
                font_size=9.8,
                char_width=6.0,
                height=21,
                gap_x=6,
                gap_y=6,
            )
        )

    # Tier 2: Currently Exploring (dashed border + crimson marker)
    exp_y = 232
    elements.extend([
        el("rect", x=16, y=exp_y, width=width - 32, height=58, rx=6, fill=t.bg_secondary, stroke=t.border, stroke_width=1, stroke_dasharray="4 3"),
        el("rect", x=28, y=exp_y + 12, width=6, height=6, fill=t.accent, shape_rendering="crispEdges"),
        text_el(40, exp_y + 18, exploring["label"], fill=t.accent, font_family=t.font_mono, font_size=10, font_weight=700, letter_spacing="0.09em"),
        text_el(width - 28, exp_y + 18, exploring["subtitle"].upper(), fill=t.text_subtle, font_family=t.font_mono, font_size=9.2, text_anchor="end"),
    ])
    elements.extend(
        pill_rows(
            28,
            exp_y + 27,
            width - 56,
            exploring["items"],
            t,
            fill=t.bg_card,
            stroke=t.accent_muted,
            text_fill=t.text_muted,
            dot_fill=t.accent,
            font_size=10,
            char_width=6.2,
            height=22,
            gap_x=8,
        )
    )

    return svg_document(
        width=width,
        height=height,
        title="Technology Stack — Applied vs Exploring",
        desc="Tools applied in project repositories separated from domains currently under active exploration.",
        styles="",
        body=elements,
    )


def render_contribution_art(config: dict[str, Any]) -> str:
    """Section 08: Custom Animated Contribution Signal Art (assets/contribution-art.svg)."""
    t = Theme.from_dict(config["theme"])
    width, height = 760, 126

    styles = f"""
    @keyframes signalA {{
      0%, 100% {{ fill: {t.border}; }}
      30% {{ fill: {t.accent_muted}; }}
      60% {{ fill: {t.accent}; }}
    }}
    @keyframes signalB {{
      0%, 100% {{ fill: {t.accent_muted}; }}
      40% {{ fill: {t.accent}; }}
      75% {{ fill: {t.bg_card}; }}
    }}
    @keyframes signalC {{
      0%, 100% {{ fill: {t.bg_card}; }}
      50% {{ fill: {t.accent_muted}; }}
      80% {{ fill: {t.text_primary}; }}
    }}
    .sig-a {{ animation: signalA 3.8s steps(1, end) infinite; }}
    .sig-b {{ animation: signalB 4.4s steps(1, end) infinite; }}
    .sig-c {{ animation: signalC 5.2s steps(1, end) infinite; }}
    """.strip()

    elements = panel_chrome(
        width,
        height,
        "08",
        "CONTRIBUTION_SIGNAL",
        "CUSTOM PIXEL WAVEFORM (VISUAL MOTIF)",
        t,
    )

    # 36x4 animated pixel matrix representing iterative daily practice
    grid_x, grid_y = 20, 48
    cell_w, cell_h, gap = 16, 12, 4
    classes = ["sig-a", "sig-b", "sig-c"]
    for row in range(4):
        for col in range(36):
            cls_name = classes[(row * 5 + col) % 3]
            delay = f"{((col * 0.11 + row * 0.27) % 3.2):.2f}s"
            elements.append(
                el(
                    "rect",
                    x=grid_x + col * (cell_w + gap),
                    y=grid_y + row * (cell_h + gap),
                    width=cell_w,
                    height=cell_h,
                    fill=t.bg_card,
                    stroke=t.border,
                    stroke_width=0.6,
                    shape_rendering="crispEdges",
                    css_class=cls_name,
                    style=f"animation-delay: {delay};",
                )
            )

    return svg_document(
        width=width,
        height=height,
        title="Contribution Signal Visualization",
        desc="Custom dark and crimson animated pixel matrix preceding live GitHub activity graph.",
        styles=styles,
        body=elements,
    )


def render_contact_card(contact: dict[str, str], t: Theme) -> str:
    """Section 09: Individual Clickable Contact Pill SVG."""
    width, height = 184, 64
    elements = [
        el("rect", x=1, y=1, width=width - 2, height=height - 2, rx=7, fill=t.bg_card, stroke=t.border, stroke_width=1.2),
        el("rect", x=1, y=12, width=3, height=height - 24, fill=t.accent),
        text_el(14, 24, contact["label"], fill=t.accent, font_family=t.font_mono, font_size=10, font_weight=700, letter_spacing="0.10em"),
        text_el(width - 12, 24, "->", fill=t.text_subtle, font_family=t.font_mono, font_size=10, font_weight=700, text_anchor="end"),
        text_el(14, 46, contact["handle"], fill=t.text_primary, font_family=t.font_mono, font_size=8.6, font_weight=500),
    ]
    return svg_document(
        width=width,
        height=height,
        title=f"{contact['label']} — {contact['handle']}",
        desc=f"Open {contact['label']} ({contact['url']})",
        styles="",
        body=elements,
    )


def render_footer(config: dict[str, Any]) -> str:
    """Section 10: Minimal Animated Footer (assets/footer.svg)."""
    t = Theme.from_dict(config["theme"])
    identity = config["identity"]
    width, height = 760, 74

    styles = f"""
    @keyframes footerScan {{
      0% {{ transform: translateX(0px); opacity: 0.35; }}
      50% {{ opacity: 1; }}
      100% {{ transform: translateX(520px); opacity: 0.35; }}
    }}
    .footer-scan {{ animation: footerScan 6s ease-in-out infinite alternate; }}
    """.strip()

    elements = [
        el("rect", x=1, y=1, width=width - 2, height=height - 2, rx=9, fill=t.bg_primary, stroke=t.border, stroke_width=1.2),
        el("rect", x=24, y=14, width=width - 48, height=2, rx=1, fill=t.border),
        el("rect", x=24, y=14, width=192, height=2, rx=1, fill=t.accent, css_class="footer-scan"),
        text_el(
            24,
            40,
            f"{identity['display_name']}  //  {identity['aspirations'].upper()}",
            fill=t.text_primary,
            font_family=t.font_mono,
            font_size=10.5,
            font_weight=600,
            letter_spacing="0.07em",
        ),
        text_el(
            width - 24,
            40,
            identity["affiliation"].upper(),
            fill=t.text_muted,
            font_family=t.font_mono,
            font_size=9.5,
            font_weight=500,
            text_anchor="end",
        ),
        text_el(
            24,
            58,
            f"@{identity['username']}  ·  BUILT WITH CUSTOM SVG & PYTHON",
            fill=t.text_subtle,
            font_family=t.font_mono,
            font_size=9.2,
            letter_spacing="0.06em",
        ),
        text_el(
            width - 24,
            58,
            "END_OF_STREAM // 027",
            fill=t.accent,
            font_family=t.font_mono,
            font_size=9.2,
            font_weight=600,
            text_anchor="end",
        ),
    ]
    return svg_document(
        width=width,
        height=height,
        title="Footer — Md. Shahriar Rahman",
        desc=f"{identity['display_name']} dashboard footer",
        styles=styles,
        body=elements,
    )


def render_preview_markdown(config: dict[str, Any]) -> str:
    """Assemble the full 10-section GitHub-compatible dashboard inside PREVIEW.md."""
    identity = config["identity"]
    stats = config["stats_services"]
    projects = config["projects"]
    contacts = config["contacts"]

    project_links_lines: list[str] = []
    for idx in range(0, 6, 2):
        left = projects[idx]
        right = projects[idx + 1]
        project_links_lines.append(
            f'  <a href="{left["url"]}">'
            f'<img src="assets/projects/{left["index"]}-{left["slug"]}.svg" width="376" alt="{escape(left["name"], quote=True)}" />'
            f"</a>"
            f' <a href="{right["url"]}">'
            f'<img src="assets/projects/{right["index"]}-{right["slug"]}.svg" width="376" alt="{escape(right["name"], quote=True)}" />'
            f"</a><br />"
        )
    flagship = projects[6]
    project_links_lines.append(
        f'  <a href="{flagship["url"]}">'
        f'<img src="assets/projects/{flagship["index"]}-{flagship["slug"]}.svg" width="760" alt="{escape(flagship["name"], quote=True)}" />'
        f"</a>"
    )

    contact_lines = " ".join(
        f'<a href="{c["url"]}"><img src="assets/links/{c["id"]}.svg" width="184" alt="{escape(c["label"], quote=True)} — {escape(c["handle"], quote=True)}" /></a>'
        for c in contacts
    )

    sections = [
        "<!-- Complete 10-section dashboard preview — original README.md remains untouched -->",
        '<div align="center">',
        f'  <a href="{identity["profile_url"]}">',
        f'    <img src="{identity["avatar_url"]}" width="84" height="84" alt="{escape(identity["name"], quote=True)}" />',
        "  </a><br />",
        f'  <img src="assets/header.svg" width="760" alt="{escape(identity["display_name"], quote=True)} — {escape(identity["tagline"], quote=True)}" />',
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/about.svg" width="760" alt="About Md. Shahriar Rahman" />',
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/pixel-avatar.svg" width="760" alt="Animated Pixel-Art Developer Console" />',
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/experience.svg" width="760" alt="Professional Experience — SynitySoft and Haalkhata" />',
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/projects-header.svg" width="760" alt="05 — Featured Projects" /><br />',
        *project_links_lines,
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/tech-stack.svg" width="760" alt="Technology Stack — Applied in Projects vs Currently Exploring" />',
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/stats-header.svg" width="760" alt="07 — GitHub Telemetry and Contribution Activity" /><br />',
        f'  <a href="{identity["profile_url"]}"><img src="{escape(stats["github_stats"], quote=True)}" width="444" alt="GitHub Stats for {identity["username"]}" /></a>',
        f'  <a href="{identity["profile_url"]}"><img src="{escape(stats["top_langs"], quote=True)}" width="308" alt="Top Languages for {identity["username"]}" /></a><br />',
        f'  <a href="{identity["profile_url"]}"><img src="{escape(stats["streak"], quote=True)}" width="520" alt="Contribution Streak for {identity["username"]}" /></a><br />',
        '  <img src="assets/contribution-art.svg" width="760" alt="Contribution Signal Pixel Visualization" /><br />',
        f'  <a href="{identity["profile_url"]}"><img src="{escape(stats["activity_graph"], quote=True)}" width="760" alt="Contribution Activity Graph for {identity["username"]}" /></a><br />',
        f'  <sub>Live telemetry sourced from public GitHub endpoints — view full activity directly on <a href="{identity["profile_url"]}">github.com/{identity["username"]}</a>.</sub>',
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/contact-header.svg" width="760" alt="09 — Channels and Contact Links" /><br />',
        f"  {contact_lines}",
        "</div>",
        "",
        '<div align="center">',
        '  <img src="assets/footer.svg" width="760" alt="Dashboard Footer" />',
        "</div>",
        "",
    ]
    return "\n".join(sections)


def write_all_assets(config: dict[str, Any], targets: list[str] | None = None, write_preview: bool = False) -> list[Path]:
    """Generate selected SVG assets (and optionally PREVIEW.md) from profile/config.json."""
    t = Theme.from_dict(config["theme"])
    single_builders: dict[str, tuple[Path, Callable[[dict[str, Any]], str]]] = {
        "header": (ASSETS_DIR / "header.svg", render_header),
        "about": (ASSETS_DIR / "about.svg", render_about),
        "pixel-avatar": (ASSETS_DIR / "pixel-avatar.svg", render_pixel_avatar),
        "experience": (ASSETS_DIR / "experience.svg", render_experience),
        "projects-header": (
            ASSETS_DIR / "projects-header.svg",
            lambda _cfg: render_section_header("05", "FEATURED_PROJECTS", "7 REPOSITORIES · CLICK CARD TO OPEN", t),
        ),
        "tech-stack": (ASSETS_DIR / "tech-stack.svg", render_tech_stack),
        "stats-header": (
            ASSETS_DIR / "stats-header.svg",
            lambda cfg: render_section_header("07", "GITHUB_TELEMETRY", f"@{cfg['identity']['username'].upper()} · LIVE STATS", t),
        ),
        "contribution-art": (ASSETS_DIR / "contribution-art.svg", render_contribution_art),
        "contact-header": (
            ASSETS_DIR / "contact-header.svg",
            lambda _cfg: render_section_header("09", "CHANNELS_&_LINKS", "DIRECT CONTACT & PROFILE LINKS", t),
        ),
        "footer": (ASSETS_DIR / "footer.svg", render_footer),
    }

    written: list[Path] = []
    selected = targets if targets else [*single_builders.keys(), "projects", "links"]

    for name in selected:
        if name in single_builders:
            out_path, builder = single_builders[name]
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(builder(config), encoding="utf-8")
            written.append(out_path)
        elif name == "projects":
            for idx, proj in enumerate(config["projects"]):
                out_path = ASSETS_DIR / "projects" / f"{proj['index']}-{proj['slug']}.svg"
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(render_project_card(proj, t, full_width=(idx == 6)), encoding="utf-8")
                written.append(out_path)
        elif name == "links":
            for contact in config["contacts"]:
                out_path = ASSETS_DIR / "links" / f"{contact['id']}.svg"
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(render_contact_card(contact, t), encoding="utf-8")
                written.append(out_path)
        else:
            raise ValueError(f"Unknown target '{name}'")

    if write_preview:
        PREVIEW_PATH.write_text(render_preview_markdown(config), encoding="utf-8")
        written.append(PREVIEW_PATH)

    return written


def main() -> None:
    all_choices = [
        "header",
        "about",
        "pixel-avatar",
        "experience",
        "projects-header",
        "projects",
        "tech-stack",
        "stats-header",
        "contribution-art",
        "contact-header",
        "links",
        "footer",
    ]
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVG assets.")
    parser.add_argument(
        "--targets",
        nargs="+",
        choices=all_choices,
        help="Specific asset targets to build (defaults to all).",
    )
    parser.add_argument(
        "--write-preview",
        action="store_true",
        help="Write the assembled dashboard to PREVIEW.md (never modifies README.md).",
    )
    args = parser.parse_args()
    config = load_config()
    written = write_all_assets(config, targets=args.targets, write_preview=args.write_preview)
    for path in written:
        print(f"Generated {path.relative_to(ROOT_DIR)}")


if __name__ == "__main__":
    main()
