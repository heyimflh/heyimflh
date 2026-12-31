#!/usr/bin/env python3
"""
Retro Pixel OS / Lo-Fi Cozy Developer Studio — Dual-Theme Asset Generator
Repository: heyimflh (Muhammad Fakhri Abdullah)

Generates ALL local visual assets for BOTH themes:
  - Dark Mode ("Midnight Vinyl") -> ./assets/
  - Light Mode ("Daydream Desk") -> ./assets/light/

No pure #FFFFFF or #000000 card backgrounds or outlines.
Zero external font fetches — crisp 5x7 SVG <path> pixel bitmap text renderer.

Usage:
    python scripts/generate_lofi_assets.py
"""
from __future__ import annotations

import base64
import io
import math
import os
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
LIGHT_DIR = ASSETS_DIR / "light"
PHOTO_PATH = ASSETS_DIR / "Photo_Profile.jpeg"

# Fallback raw screenshots (kept in scratch during session, else extracted from existing cards)
SCRATCH_DIR = Path(r"C:\Users\mufal\.gemini\antigravity\brain\b86ea03c-9563-4600-adc5-cbe08fa19e01\scratch")

# System monospace fallback ONLY for long readable body/code lines
FONT_MONO = "'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"

# =============================================================================
# 1. THEME PALETTE TOKENS (Zero pure #FFFFFF / #000000 surfaces or outlines!)
# =============================================================================
THEMES: dict[str, dict[str, str]] = {
    "light": {
        "name": "Daydream Desk",
        "frame": "#C8D8F0",
        "bevel_hi": "#E8EFFA",
        "bevel_sh": "#A8BDD9",
        "ink": "#3A4F6B",
        "scene": "#6B8C9E",
        "scene_alt": "#5B7B8E",
        "scene_sky": "#9DB8D0",
        "scene_sky2": "#BFD1E2",
        "scene_cloud": "#E3EAF2",
        "scene_wall": "#7A99A9",
        "scene_desk": "#91A3B4",
        "scene_desk_hi": "#A8B9C7",
        "surface": "#EAE3D5",
        "surface_alt": "#DFD6C5",
        "surface_hi": "#F2ECE0",
        "popover": "#3C3144",
        "popover_hi": "#53455E",
        "popover_sh": "#2D2434",
        "popover_text": "#F4EDE4",
        "popover_muted": "#C9BFC8",
        "accent": "#8E7CC3",
        "accent_hi": "#B1A3DC",
        "accent_sh": "#6E5FA0",
        "secondary": "#7FA17E",
        "secondary_hi": "#A0BF9E",
        "secondary_sh": "#5E7F5D",
        "warm": "#F2CFA0",
        "warm_hi": "#F7DFBE",
        "warm_sh": "#CFA572",
        "text": "#243447",
        "muted": "#4E647D",
        "vinyl": "#2B3242",
        "vinyl_groove": "#3E475C",
        "vinyl_hi": "#5D6982",
        "pot": "#9E92B5",
        "pot_sh": "#7B6F94",
        "mug": "#E8E0D1",
        "mug_sh": "#C9BFA8",
        "pill_bg": "#DFD7C6",
        "pill_text": "#243447",
        "bar_bg": "#B8C9DE",
        "out_dir": str(LIGHT_DIR),
        "dither_ramp": "#243447,#3A4F6B,#6B8C9E,#8E7CC3,#C8D8F0,#EAE3D5",
    },
    "dark": {
        "name": "Midnight Vinyl",
        "frame": "#2D324A",
        "bevel_hi": "#484E70",
        "bevel_sh": "#1E2233",
        "ink": "#161926",
        "scene": "#1F2436",
        "scene_alt": "#181C2C",
        "scene_sky": "#1A2038",
        "scene_sky2": "#282F4F",
        "scene_cloud": "#3A4166",
        "scene_wall": "#252B42",
        "scene_desk": "#2E334B",
        "scene_desk_hi": "#3D4361",
        "surface": "#353249",
        "surface_alt": "#2C293D",
        "surface_hi": "#423E59",
        "popover": "#231E30",
        "popover_hi": "#372F4A",
        "popover_sh": "#191523",
        "popover_text": "#E8E1D9",
        "popover_muted": "#A7A2BA",
        "accent": "#A89CE8",
        "accent_hi": "#C7BEF3",
        "accent_sh": "#7E72BF",
        "secondary": "#8BB59E",
        "secondary_hi": "#AED0BD",
        "secondary_sh": "#648E77",
        "warm": "#F0B9A8",
        "warm_hi": "#F6D1C6",
        "warm_sh": "#C78E7C",
        "text": "#E8E1D9",
        "muted": "#A7A2BA",
        "vinyl": "#181B28",
        "vinyl_groove": "#2A2F45",
        "vinyl_hi": "#485070",
        "pot": "#5C5478",
        "pot_sh": "#433C5B",
        "mug": "#DFD7CE",
        "mug_sh": "#B8AEA4",
        "pill_bg": "#2B283D",
        "pill_text": "#E8E1D9",
        "bar_bg": "#1E2233",
        "out_dir": str(ASSETS_DIR),
        "dither_ramp": "#161926,#2D324A,#484E70,#8BB59E,#A89CE8,#E8E1D9",
    },
}


# =============================================================================
# 2. DETERMINISTIC 5x7 PIXEL BITMAP FONT -> COMPACT SVG <path> RENDERER
#    Zero external font dependencies — renders identically on GitHub Camo!
# =============================================================================
PIXFONT: dict[str, list[str]] = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#..##", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": [".....", ".....", ".###.", "#...#", "#....", "#...#", ".###."],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##.", ".#..#", ".#...", "###..", ".#...", ".#...", ".#..."],
    "g": [".....", ".....", ".####", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."],
    "j": ["...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."],
    "k": ["#....", "#...#", "#..#.", "###..", "#..#.", "#...#", "#...#"],
    "l": [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#...#", "#...#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", ".####", "....#", "....#"],
    "r": [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#...", ".#...", "###..", ".#...", ".#...", ".#..#", "..##."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "..##.", ".#...", "#....", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
    ":": [".....", "..#..", "..#..", ".....", "..#..", "..#..", "....."],
    "-": [".....", ".....", ".....", ".###.", ".....", ".....", "....."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "&": [".##..", "#..#.", ".##..", "#.#.#", "#..#.", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "·": [".....", ".....", ".....", "..#..", ".....", ".....", "....."],
    "•": [".....", ".....", "..#..", ".###.", "..#..", ".....", "....."],
    "×": [".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "....."],
    "~": [".....", ".....", ".#.#.", "#.#.#", ".....", ".....", "....."],
    "|": ["..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def pixel_text_width(text: str, scale: int = 2, gap: int = 1) -> int:
    if not text:
        return 0
    w = 0
    for i, ch in enumerate(text):
        # Narrow glyphs for crisper rhythm
        gw = 3 if ch in ".,:'!|·" else (4 if ch in "ijl1" else 5)
        w += gw * scale
        if i < len(text) - 1:
            w += gap * scale
    return w


def pixel_text_path(text: str, x: float, y: float, scale: int = 2, gap: int = 1,
                    fill: str = "#243447", align: str = "left",
                    shadow: str | None = None, shadow_off: int = 2) -> str:
    """Emit crisp merged horizontal-run SVG <path> for deterministic pixel text."""
    total_w = pixel_text_width(text, scale, gap)
    cur_x = x
    if align == "center":
        cur_x = x - total_w / 2
    elif align == "right":
        cur_x = x - total_w
    cur_x = round(cur_x)
    cur_y = round(y)

    parts: list[str] = []
    cx = cur_x
    for ch in text:
        glyph = PIXFONT.get(ch) or PIXFONT.get(ch.upper()) or PIXFONT[" "]
        gw = 3 if ch in ".,:'!|·" else (4 if ch in "ijl1" else 5)
        col_off = 1 if ch in ".,:'!|·" else (0 if ch in "ijl1" else 0)
        for ry, row in enumerate(glyph):
            rx = col_off
            end = min(len(row), col_off + gw)
            while rx < end:
                if row[rx] == "#":
                    start = rx
                    while rx < end and row[rx] == "#":
                        rx += 1
                    px = cx + (start - col_off) * scale
                    py = cur_y + ry * scale
                    pw = (rx - start) * scale
                    parts.append(f"M{px},{py}h{pw}v{scale}h-{pw}Z")
                else:
                    rx += 1
        cx += (gw + gap) * scale

    d = "".join(parts)
    if not d:
        return ""
    out = ""
    if shadow:
        out += f'<path d="{d}" transform="translate({shadow_off},{shadow_off})" fill="{shadow}" shape-rendering="crispEdges"/>'
    out += f'<path d="{d}" fill="{fill}" shape-rendering="crispEdges"/>'
    return out


# =============================================================================
# 3. CRISP PIXEL ART ICONS & BITMAP RENDERER
# =============================================================================
ICONS: dict[str, list[str]] = {
    "gear": [
        "...#...",
        ".#.#.#.",
        "..###..",
        "###.###",
        "..###..",
        ".#.#.#.",
        "...#...",
    ],
    "star5": [
        "...#...",
        "...#...",
        ".#####.",
        "..###..",
        "..#.#..",
        ".#...#.",
        ".......",
    ],
    "star4": [
        "...#...",
        "..###..",
        ".#####.",
        "#######",
        ".#####.",
        "..###..",
        "...#...",
    ],
    "folder": [
        ".###...",
        "#####..",
        "#######",
        "#.....#",
        "#.....#",
        "#.....#",
        "#######",
    ],
    "terminal": [
        "#######",
        "#.....#",
        "#.>...#",
        "#..>..#",
        "#.>.__#",
        "#.....#",
        "#######",
    ],
    "chip": [
        ".#.#.#.",
        "#######",
        "#.#.#.#",
        "#.#.#.#",
        "#.#.#.#",
        "#######",
        ".#.#.#.",
    ],
    "chart": [
        "#......",
        "#...#..",
        "#...#.#",
        "#.#.#.#",
        "#.#.#.#",
        "#.#.#.#",
        "#######",
    ],
    "trophy": [
        ".#####.",
        "#.#.#.#",
        "#.###.#",
        ".#####.",
        "..###..",
        "...#...",
        ".#####.",
    ],
    "link": [
        "..####.",
        ".#...##",
        ".#..#.#",
        "..#.#..",
        "#.#..#.",
        "##...#.",
        ".####..",
    ],
    "cassette": [
        "#######",
        "#.#.#.#",
        "#.#.#.#",
        "#######",
        "#.#.#.#",
        "#######",
        ".......",
    ],
    "floppy": [
        "######.",
        "#.###.#",
        "#.#.#.#",
        "#######",
        "#.....#",
        "#.###.#",
        "#######",
    ],
    "shield": [
        "..###..",
        "#######",
        "#..#..#",
        "#..#..#",
        ".#.#.#.",
        "..###..",
        "...#...",
    ],
    "wifi": [
        ".#####.",
        "#.....#",
        "..###..",
        ".#...#.",
        "...#...",
        "...#...",
        ".......",
    ],
    "brain": [
        ".##.##.",
        "#.#.#.#",
        "#######",
        "#.#.#.#",
        "#..#..#",
        ".##.##.",
        ".......",
    ],
    "wave": [
        ".......",
        ".##....",
        "#..#...",
        "#..#..#",
        "....##.",
        ".......",
        ".......",
    ],
    "code": [
        "..#.#..",
        ".#...#.",
        "#..#..#",
        ".#.#.#.",
        "..#.#..",
        ".#...#.",
        ".......",
    ],
    "home": [
        "...#...",
        "..###..",
        ".#####.",
        "#######",
        ".#.#.#.",
        ".#...#.",
        ".#####.",
    ],
    "pin": [
        "..###..",
        ".#...#.",
        ".#.#.#.",
        ".#...#.",
        "..###..",
        "...#...",
        "...#...",
    ],
    "github": [
        ".#####.",
        "#.#.#.#",
        "#######",
        "##...##",
        "#.###.#",
        ".#.#.#.",
        "..#.#..",
    ],
    "globe": [
        "..###..",
        ".#.#.#.",
        "#######",
        "#..#..#",
        "#######",
        ".#.#.#.",
        "..###..",
    ],
    "compass": [
        "..###..",
        ".#...#.",
        "#...#.#",
        "#..#..#",
        "#.#...#",
        ".#...#.",
        "..###..",
    ],
    "prev": [
        "#...#..",
        "#..##..",
        "#.#.#..",
        "##..#..",
        "#.#.#..",
        "#..##..",
        "#...#..",
    ],
    "play": [
        ".#.....",
        ".##....",
        ".###...",
        ".####..",
        ".###...",
        ".##....",
        ".#.....",
    ],
    "next": [
        "..#...#",
        "..##..#",
        "..#.#.#",
        "..#..##",
        "..#.#.#",
        "..##..#",
        "..#...#",
    ],
    "shuffle": [
        ".....#.",
        "##..###",
        "..#..#.",
        "...#...",
        "..#..#.",
        "##..###",
        ".....#.",
    ],
    "volume": [
        "...#.#.",
        "..##..#",
        "####.#.",
        "####.#.",
        "####.#.",
        "..##..#",
        "...#.#.",
    ],
}


def icon_path(name: str, x: float, y: float, scale: int = 2, fill: str = "#243447") -> str:
    grid = ICONS[name]
    parts = []
    for ry, row in enumerate(grid):
        rx = 0
        while rx < len(row):
            if row[rx] in "#>":
                s = rx
                while rx < len(row) and row[rx] in "#>":
                    rx += 1
                parts.append(f"M{x+s*scale},{y+ry*scale}h{(rx-s)*scale}v{scale}h-{(rx-s)*scale}Z")
            else:
                rx += 1
    return f'<path d="{"".join(parts)}" fill="{fill}" shape-rendering="crispEdges"/>'


def star5_pixel(cx: int, cy: int, s: int, fill: str, outline: str) -> str:
    """Cute crisp 5-point pixel star with 1px ink outline (matching Cupid Player progress star)."""
    # 9x9 matrix: O=outline, F=fill
    mat = [
        "....O....",
        "...OFO...",
        "OOOFFFOOO",
        "OFFFFFFFO",
        ".OFFFFFO.",
        "..OFOFO..",
        ".OFF.FFO.",
        ".OO...OO.",
    ]
    out_p, fill_p = [], []
    ox = cx - 4 * s
    oy = cy - 4 * s
    for ry, row in enumerate(mat):
        for rx, ch in enumerate(row):
            if ch == "O":
                out_p.append(f"M{ox+rx*s},{oy+ry*s}h{s}v{s}h-{s}Z")
            elif ch == "F":
                fill_p.append(f"M{ox+rx*s},{oy+ry*s}h{s}v{s}h-{s}Z")
    return (
        f'<path d="{"".join(out_p)}" fill="{outline}" shape-rendering="crispEdges"/>'
        f'<path d="{"".join(fill_p)}" fill="{fill}" shape-rendering="crispEdges"/>'
    )


def chamfer_rect(x: int, y: int, w: int, h: int, c: int = 4, fill: str = "none",
                 stroke: str | None = None, sw: int = 2) -> str:
    """Stepped pixel chamfered rectangle (authentic retro OS corner cut)."""
    d = (
        f"M{x+c},{y} H{x+w-c} V{y+c} H{x+w} V{y+h-c} H{x+w-c} V{y+h} "
        f"H{x+c} V{y+h-c} H{x} V{y+c} H{x+c} Z"
    )
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st} shape-rendering="crispEdges"/>'


def beveled_box(x: int, y: int, w: int, h: int, fill: str, hi: str, sh: str,
                ink: str | None = None, bevel: int = 2) -> str:
    """Chunky 3D retro beveled box (top/left highlight, bottom/right shadow, optional ink border)."""
    parts = []
    if ink:
        parts.append(chamfer_rect(x, y, w, h, c=2, fill=ink))
        x += 2; y += 2; w -= 4; h -= 4
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" shape-rendering="crispEdges"/>')
    # Top & left bevel highlight
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{bevel}" fill="{hi}" shape-rendering="crispEdges"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{bevel}" height="{h}" fill="{hi}" shape-rendering="crispEdges"/>')
    # Bottom & right bevel shadow
    parts.append(f'<rect x="{x}" y="{y+h-bevel}" width="{w}" height="{bevel}" fill="{sh}" shape-rendering="crispEdges"/>')
    parts.append(f'<rect x="{x+w-bevel}" y="{y}" width="{bevel}" height="{h}" fill="{sh}" shape-rendering="crispEdges"/>')
    return "".join(parts)


def retro_window(w: int, h: int, t: dict[str, str], title: str, title_icon: str | None = None,
                 title_h: int = 34, right_tag: str | None = None, show_controls: bool = True,
                 body_fill: str | None = None, drop_shadow: bool = True) -> tuple[str, tuple[int, int, int, int]]:
    """
    Draw a cohesive Retro Pixel OS double-bordered window chrome.
    Returns (svg_markup, inner_box=(ix, iy, iw, ih)).
    """
    pad_out = 4 if drop_shadow else 0
    wx, wy = 0, 0
    ww, wh = w - pad_out, h - pad_out

    s = []
    if drop_shadow:
        s.append(chamfer_rect(wx + 4, wy + 4, ww, wh, c=4, fill=t["ink"]))

    # Outer ink border
    s.append(chamfer_rect(wx, wy, ww, wh, c=4, fill=t["ink"]))
    # Outer frame fill
    s.append(chamfer_rect(wx + 2, wy + 2, ww - 4, wh - 4, c=2, fill=t["frame"]))
    # Inner bevel highlight (top + left)
    s.append(f'<rect x="{wx+4}" y="{wy+2}" width="{ww-8}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{wx+2}" y="{wy+4}" width="2" height="{wh-8}" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')
    # Inner bevel shadow (bottom + right)
    s.append(f'<rect x="{wx+4}" y="{wy+wh-4}" width="{ww-8}" height="2" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{wx+ww-4}" y="{wy+4}" width="2" height="{wh-8}" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')

    # Title bar separator
    tb_y = wy + 4 + title_h
    s.append(f'<rect x="{wx+6}" y="{tb_y}" width="{ww-12}" height="2" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{wx+6}" y="{tb_y+2}" width="{ww-12}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')

    # Subtle decorative horizontal grip lines in empty title bar area
    tx = wx + 14
    if title_icon:
        s.append(icon_path(title_icon, tx, wy + 4 + (title_h - 14) // 2, scale=2, fill=t["text"]))
        tx += 22
    s.append(pixel_text_path(title, tx, wy + 4 + (title_h - 14) // 2, scale=2, gap=1, fill=t["text"]))

    # Optional right metadata tag before window controls
    ctrl_w = 104 if show_controls else 0
    if right_tag:
        tag_x = wx + ww - 14 - ctrl_w - (8 if show_controls else 0)
        s.append(pixel_text_path(right_tag, tag_x, wy + 4 + (title_h - 14) // 2,
                                 scale=2, gap=1, fill=t["muted"], align="right"))

    # Pixel window controls (* gear, _, □, ×)
    if show_controls:
        cy = wy + 4 + (title_h - 22) // 2
        bx = wx + ww - 12 - 22
        # Close (×)
        s.append(beveled_box(bx, cy, 22, 22, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        s.append(f'<path d="M{bx+7},{cy+7}h2v2h2v-2h2v2h-2v2h2v2h-2v-2h-2v2h-2v-2h2v-2h-2Z" fill="{t["text"]}" shape-rendering="crispEdges"/>')
        bx -= 26
        # Maximize (□)
        s.append(beveled_box(bx, cy, 22, 22, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        s.append(f'<rect x="{bx+6}" y="{cy+6}" width="10" height="10" fill="none" stroke="{t["text"]}" stroke-width="2" shape-rendering="crispEdges"/>')
        bx -= 26
        # Minimize (_)
        s.append(beveled_box(bx, cy, 22, 22, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        s.append(f'<rect x="{bx+6}" y="{cy+14}" width="10" height="2" fill="{t["text"]}" shape-rendering="crispEdges"/>')
        bx -= 24
        # Gear icon (*)
        s.append(icon_path("gear", bx + 2, cy + 4, scale=2, fill=t["accent_sh"] if t["name"] == "Daydream Desk" else t["accent"]))

    # Interior recessed content surface
    ix, iy = wx + 10, tb_y + 8
    iw, ih = ww - 20, wh - (tb_y + 8) - 10
    if body_fill != "NONE":
        bf = body_fill or t["surface"]
        s.append(f'<rect x="{ix-2}" y="{iy-2}" width="{iw+4}" height="{ih+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
        s.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{bf}" shape-rendering="crispEdges"/>')
        # Subtle recessed bevel inside content surface
        s.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="2" fill="{t["bevel_sh"]}" opacity="0.45" shape-rendering="crispEdges"/>')
        s.append(f'<rect x="{ix}" y="{iy}" width="2" height="{ih}" fill="{t["bevel_sh"]}" opacity="0.45" shape-rendering="crispEdges"/>')

    return "".join(s), (ix, iy, iw, ih)


def checker_pattern_def(pid: str, c1: str, c2: str, size: int = 4) -> str:
    return (
        f'<pattern id="{pid}" width="{size*2}" height="{size*2}" patternUnits="userSpaceOnUse">'
        f'<rect width="{size*2}" height="{size*2}" fill="{c1}"/>'
        f'<rect width="{size}" height="{size}" fill="{c2}"/>'
        f'<rect x="{size}" y="{size}" width="{size}" height="{size}" fill="{c2}"/>'
        f'</pattern>'
    )


def save_svg(rel_path: str, content: str) -> None:
    full = Path(rel_path)
    full.parent.mkdir(parents=True, exist_ok=True)
    xml = content.strip() + "\n"
    ET.fromstring(xml.encode("utf-8"))
    full.write_text(xml, encoding="utf-8", newline="\n")
    print(f"  OK {full.relative_to(REPO_ROOT).as_posix():42s} {len(xml.encode('utf-8'))/1024:5.1f} KB")


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def dither_pattern_defs(t: dict[str, str]) -> str:
    return (
        checker_pattern_def("chkWall", t["scene"], t["scene_alt"], 4)
        + checker_pattern_def("chkSurf", t["surface"], t["surface_alt"], 3)
        + checker_pattern_def("chkSky", t["scene_sky"], t["scene_sky2"], 4)
    )


# =============================================================================
# 4. ASSET BUILDERS (Called identically for both "dark" & "light" themes!)
# =============================================================================
def build_hero(t: dict[str, str]) -> None:
    W, H = 1200, 412
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "fakhri.room — lofi_dev", title_icon="cassette", title_h=34,
        right_tag=t["name"].upper(), show_controls=True, body_fill="NONE"
    )
    # Two-zone interior: left content parchment + right cozy pixel-art desk scene + bottom player bar
    bar_h = 74
    main_h = ih - bar_h - 10
    left_w = 574
    scene_x = ix + left_w + 10
    scene_w = iw - left_w - 10

    # Left panel (warm oat parchment / dusty plum)
    left = []
    left.append(f'<rect x="{ix-2}" y="{iy-2}" width="{left_w+4}" height="{main_h+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    left.append(f'<rect x="{ix}" y="{iy}" width="{left_w}" height="{main_h}" fill="{t["surface"]}" shape-rendering="crispEdges"/>')
    # Top subtle pixel stripe accent
    left.append(f'<rect x="{ix}" y="{iy}" width="{left_w}" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>')
    left.append(f'<rect x="{ix}" y="{iy+6}" width="{left_w}" height="2" fill="{t["bevel_hi"]}" opacity="0.5" shape-rendering="crispEdges"/>')

    # Live status pill
    left.append(beveled_box(ix + 24, iy + 22, 232, 28, t["secondary"], t["secondary_hi"], t["secondary_sh"], t["ink"], 2))
    left.append(
        f'<rect x="{ix+36}" y="{iy+32}" width="8" height="8" fill="{t["warm"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/></rect>'
    )
    left.append(pixel_text_path("LO-FI DEV · 2026", ix + 52, iy + 29, scale=2, gap=1, fill=t["popover"] if not is_dark else t["ink"]))

    # Big crisp pixel display name (pixel shadow!)
    name_shadow = t["warm_sh"] if not is_dark else t["popover"]
    left.append(pixel_text_path("Fakhri", ix + 24, iy + 68, scale=6, gap=1, fill=t["text"], shadow=name_shadow, shadow_off=3))
    left.append(pixel_text_path("Abdullah", ix + 24, iy + 118, scale=6, gap=1, fill=t["accent_sh"] if not is_dark else t["accent"], shadow=t["ink"] if is_dark else t["bevel_hi"], shadow_off=3))

    # Role line (clean monospace for high legibility)
    left.append(f'<text x="{ix+24}" y="{iy+182}" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t["text"]}">Informatics Student · Frontend Developer</text>')
    left.append(f'<text x="{ix+24}" y="{iy+202}" font-family="{FONT_MONO}" font-size="13.5" fill="{t["muted"]}">Digital Product Builder @ UNS (PSDKU Kebumen)</text>')

    # Contrast popover tagline prompt
    left.append(beveled_box(ix + 24, iy + 216, 420, 38, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 2))
    left.append(pixel_text_path("> Build. Learn. Innovate.", ix + 38, iy + 228, scale=2, gap=1, fill=t["warm"]))
    left.append(
        f'<rect x="{ix+342}" y="{iy+226}" width="8" height="16" fill="{t["secondary"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>'
    )

    # Cozy corner pixel sparkles (subtle, gender-neutral)
    left.append(star5_pixel(ix + left_w - 38, iy + 36, 2, t["warm"], t["ink"]))
    left.append(icon_path("star4", ix + left_w - 72, iy + 58, scale=2, fill=t["accent"]))

    # Right scene viewport (pixel-art cozy lo-fi desk & turntable!)
    sc = []
    sc.append(f'<rect x="{scene_x-2}" y="{iy-2}" width="{scene_w+4}" height="{main_h+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{scene_x}" y="{iy}" width="{scene_w}" height="{main_h}" fill="url(#chkWall)" shape-rendering="crispEdges"/>')

    # Window pane on upper-left of desk scene
    wx0, wy0, ww0, wh0 = scene_x + 28, iy + 18, 224, 134
    sc.append(beveled_box(wx0, wy0, ww0, wh0, t["scene_sky"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
    sc.append(f'<rect x="{wx0+8}" y="{wy0+8}" width="{ww0-16}" height="{wh0-16}" fill="url(#chkSky)" shape-rendering="crispEdges"/>')
    if is_dark:
        # Crescent moon + twinkling pixel stars
        sc.append(
            f'<g shape-rendering="crispEdges">'
            f'<rect x="{wx0+164}" y="{wy0+26}" width="24" height="24" fill="{t["warm"]}"/>'
            f'<rect x="{wx0+172}" y="{wy0+22}" width="22" height="22" fill="{t["scene_sky"]}"/>'
            f'<rect x="{wx0+160}" y="{wy0+30}" width="6" height="16" fill="{t["warm"]}"/>'
            f'<rect x="{wx0+166}" y="{wy0+48}" width="18" height="6" fill="{t["warm"]}"/>'
            f'</g>'
        )
        for sx, sy, dur, dly in [(34,26,2.6,0),(68,42,3.1,0.7),(108,24,2.2,1.2),(52,78,2.9,0.4),(132,68,3.4,1.6),(92,92,2.5,0.9)]:
            sc.append(
                f'<rect x="{wx0+sx}" y="{wy0+sy}" width="4" height="4" fill="{t["popover_text"]}" shape-rendering="crispEdges">'
                f'<animate attributeName="opacity" values="0.2;1;0.2" dur="{dur}s" begin="{dly}s" repeatCount="indefinite"/></rect>'
            )
    else:
        # Soft morning sun glow + drifting pixel clouds
        sc.append(f'<rect x="{wx0+156}" y="{wy0+24}" width="28" height="28" fill="{t["warm"]}" shape-rendering="crispEdges"/>')
        sc.append(f'<rect x="{wx0+162}" y="{wy0+20}" width="16" height="36" fill="{t["warm"]}" shape-rendering="crispEdges"/>')
        sc.append(f'<rect x="{wx0+152}" y="{wy0+30}" width="36" height="16" fill="{t["warm"]}" shape-rendering="crispEdges"/>')
        sc.append(
            f'<g shape-rendering="crispEdges"><rect x="{wx0+24}" y="{wy0+32}" width="46" height="14" fill="{t["scene_cloud"]}"/>'
            f'<rect x="{wx0+34}" y="{wy0+24}" width="26" height="10" fill="{t["scene_cloud"]}"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;28,0;0,0" dur="14s" repeatCount="indefinite"/></g>'
        )
        sc.append(
            f'<g shape-rendering="crispEdges"><rect x="{wx0+96}" y="{wy0+74}" width="54" height="12" fill="{t["scene_cloud"]}"/>'
            f'<rect x="{wx0+108}" y="{wy0+66}" width="30" height="10" fill="{t["scene_cloud"]}"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;-22,0;0,0" dur="16s" repeatCount="indefinite"/></g>'
        )
    # Distant pixel hill silhouette in window
    sc.append(f'<rect x="{wx0+8}" y="{wy0+wh0-30}" width="{ww0-16}" height="22" fill="{t["secondary_sh"]}" opacity="0.65" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+34}" y="{wy0+wh0-42}" width="58" height="14" fill="{t["secondary_sh"]}" opacity="0.65" shape-rendering="crispEdges"/>')
    # Window mullions (cross frame)
    sc.append(f'<rect x="{wx0+ww0//2-3}" y="{wy0+6}" width="6" height="{wh0-12}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+ww0//2-1}" y="{wy0+6}" width="2" height="{wh0-12}" fill="{t["frame"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+6}" y="{wy0+wh0//2-2}" width="{ww0-12}" height="6" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+6}" y="{wy0+wh0//2}" width="{ww0-12}" height="2" fill="{t["frame"]}" shape-rendering="crispEdges"/>')

    # Floating cozy shelf with mini floppy & cassette on upper-right wall
    shx, shy = scene_x + 286, iy + 54
    sc.append(beveled_box(shx, shy + 42, 178, 12, t["scene_desk"], t["scene_desk_hi"], t["ink"], t["ink"], 2))
    # Mini book stack + cassette
    sc.append(beveled_box(shx + 12, shy + 10, 16, 34, t["accent"], t["accent_hi"], t["accent_sh"], t["ink"], 1))
    sc.append(beveled_box(shx + 28, shy + 18, 16, 26, t["secondary"], t["secondary_hi"], t["secondary_sh"], t["ink"], 1))
    sc.append(beveled_box(shx + 44, shy + 4, 16, 40, t["warm"], t["warm_hi"], t["warm_sh"], t["ink"], 1))
    sc.append(icon_path("floppy", shx + 82, shy + 22, scale=3, fill=t["accent"]))
    sc.append(icon_path("cassette", shx + 122, shy + 22, scale=3, fill=t["warm"]))

    # Cozy desk surface (bottom of scene)
    desk_y = iy + 186
    sc.append(f'<rect x="{scene_x}" y="{desk_y}" width="{scene_w}" height="{main_h-186}" fill="{t["scene_desk"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{scene_x}" y="{desk_y}" width="{scene_w}" height="4" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{scene_x}" y="{desk_y+4}" width="{scene_w}" height="4" fill="{t["scene_desk_hi"]}" shape-rendering="crispEdges"/>')

    # Pixel Vinyl Turntable (center-left of desk, gently spinning record!)
    ttx, tty = scene_x + 150, iy + 132
    # Acrylic dust cover lid (subtle angled pixel edge)
    sc.append(f'<rect x="{ttx+6}" y="{tty-28}" width="176" height="4" fill="{t["bevel_hi"]}" opacity="0.65" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{ttx+6}" y="{tty-28}" width="4" height="58" fill="{t["bevel_hi"]}" opacity="0.5" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{ttx+178}" y="{tty-28}" width="4" height="58" fill="{t["bevel_hi"]}" opacity="0.5" shape-rendering="crispEdges"/>')
    # Deck chassis
    sc.append(chamfer_rect(ttx + 4, tty + 28, 198, 92, c=4, fill=t["ink"]))
    sc.append(beveled_box(ttx, tty + 24, 198, 92, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 3))
    # Tiny front controls & grille
    sc.append(f'<rect x="{ttx+16}" y="{tty+96}" width="32" height="6" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{ttx+16}" y="{tty+104}" width="22" height="4" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{ttx+162}" y="{tty+92}" width="18" height="12" fill="{t["secondary"]}" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges"/>')
    # Spinning vinyl record!
    rcx, rcy = ttx + 82, tty + 68
    sc.append(f'<circle cx="{rcx}" cy="{rcy}" r="42" fill="{t["vinyl"]}" stroke="{t["ink"]}" stroke-width="2"/>')
    sc.append(f'<circle cx="{rcx}" cy="{rcy}" r="34" fill="none" stroke="{t["vinyl_groove"]}" stroke-width="2"/>')
    sc.append(f'<circle cx="{rcx}" cy="{rcy}" r="26" fill="none" stroke="{t["vinyl_groove"]}" stroke-width="1.5"/>')
    sc.append(
        f'<g><animateTransform attributeName="transform" type="rotate" from="0 {rcx} {rcy}" to="360 {rcx} {rcy}" dur="6s" repeatCount="indefinite"/>'
        f'<rect x="{rcx-30}" y="{rcy-2}" width="14" height="4" fill="{t["vinyl_hi"]}" shape-rendering="crispEdges"/>'
        f'<rect x="{rcx+16}" y="{rcy-2}" width="14" height="4" fill="{t["vinyl_hi"]}" shape-rendering="crispEdges"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="14" fill="{t["accent"]}" stroke="{t["ink"]}" stroke-width="2"/>'
        f'<rect x="{rcx-8}" y="{rcy-2}" width="5" height="4" fill="{t["warm"]}" shape-rendering="crispEdges"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="3.5" fill="{t["ink"]}"/></g>'
    )
    # Tonearm
    sc.append(f'<rect x="{ttx+150}" y="{tty+38}" width="22" height="22" fill="{t["bevel_sh"]}" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges"/>')
    sc.append(f'<line x1="{ttx+161}" y1="{tty+50}" x2="{rcx+28}" y2="{rcy+16}" stroke="{t["ink"]}" stroke-width="8" stroke-linecap="square"/>')
    sc.append(f'<line x1="{ttx+161}" y1="{tty+50}" x2="{rcx+28}" y2="{rcy+16}" stroke="{t["bevel_hi"]}" stroke-width="4" stroke-linecap="square"/>')
    sc.append(f'<rect x="{rcx+22}" y="{rcy+10}" width="12" height="12" fill="{t["warm"]}" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges"/>')

    # Steaming pixel coffee mug on left side of desk
    mx, my = scene_x + 48, iy + 186
    sc.append(f'<rect x="{mx+28}" y="{my+10}" width="12" height="20" fill="none" stroke="{t["ink"]}" stroke-width="4" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{mx+28}" y="{my+12}" width="9" height="16" fill="none" stroke="{t["mug"]}" stroke-width="2" shape-rendering="crispEdges"/>')
    sc.append(beveled_box(mx, my, 32, 38, t["mug"], t["bevel_hi"], t["mug_sh"], t["ink"], 2))
    sc.append(f'<rect x="{mx+4}" y="{my+4}" width="24" height="6" fill="{t["popover"]}" shape-rendering="crispEdges"/>')
    # Animated rising steam
    for dx_s, dly in [(8, 0.0), (18, 0.7)]:
        sc.append(
            f'<g shape-rendering="crispEdges">'
            f'<rect x="{mx+dx_s}" y="{my-12}" width="4" height="8" fill="{t["surface_hi"]}"/>'
            f'<rect x="{mx+dx_s+2}" y="{my-20}" width="4" height="8" fill="{t["surface_hi"]}"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,4;0,-12" dur="2.2s" begin="{dly}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.9;0" dur="2.2s" begin="{dly}s" repeatCount="indefinite"/></g>'
        )

    # Potted sage plant on right edge of desk
    px, py = scene_x + 412, iy + 168
    sc.append(beveled_box(px + 8, py + 24, 52, 46, t["pot"], t["accent_hi"], t["pot_sh"], t["ink"], 2))
    sc.append(beveled_box(px + 2, py + 16, 64, 12, t["pot"], t["accent_hi"], t["pot_sh"], t["ink"], 2))
    # Ribbed pixel plant leaves
    leaves = [
        (px+26, py-22, 16, 40, t["secondary"]),
        (px+6,  py-10, 22, 28, t["secondary_sh"]),
        (px+40, py-12, 22, 30, t["secondary_sh"]),
        (px+16, py-34, 14, 18, t["secondary_hi"]),
        (px+40, py-28, 16, 18, t["secondary_hi"]),
        (px+30, py-40, 12, 12, t["secondary"]),
    ]
    for lx, ly, lw, lh, lc in leaves:
        sc.append(f'<rect x="{lx-2}" y="{ly-2}" width="{lw+4}" height="{lh+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    for lx, ly, lw, lh, lc in leaves:
        sc.append(f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" fill="{lc}" shape-rendering="crispEdges"/>')

    # Floating cozy sparkle near plant
    sc.append(
        f'<g><animate attributeName="opacity" values="0.3;1;0.3" dur="3.1s" repeatCount="indefinite"/>'
        f'{icon_path("star4", scene_x+370, iy+124, scale=2, fill=t["warm"])}</g>'
    )

    # Bottom retro "now playing..." media bar
    by = iy + main_h + 10
    bar = []
    bar.append(f'<rect x="{ix-2}" y="{by-2}" width="{iw+4}" height="{bar_h+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    bar.append(beveled_box(ix, by, iw, bar_h, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2))
    # Mini cassette album art thumb
    bar.append(beveled_box(ix + 14, by + 11, 52, 52, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 2))
    bar.append(icon_path("cassette", ix + 26, by + 23, scale=4, fill=t["warm"]))
    # Now playing text
    bar.append(pixel_text_path("now playing...", ix + 82, by + 16, scale=2, gap=1, fill=t["muted"]))
    bar.append(pixel_text_path("Build · Learn · Innovate", ix + 82, by + 36, scale=2, gap=1, fill=t["text"]))
    # Chunky 3D beveled player control buttons (right-center)
    cbx = ix + 560
    bar.append(icon_path("shuffle", cbx - 36, by + 26, scale=2, fill=t["muted"]))
    for ic_name, is_active in [("prev", False), ("play", True), ("next", False)]:
        bg = t["accent"] if is_active else t["surface_hi"]
        hi = t["accent_hi"] if is_active else t["bevel_hi"]
        sh = t["accent_sh"] if is_active else t["bevel_sh"]
        fg = t["popover"] if (is_active and not is_dark) else (t["ink"] if is_active else t["text"])
        bar.append(beveled_box(cbx, by + 16, 48, 38, bg, hi, sh, t["ink"], 2))
        bar.append(icon_path(ic_name, cbx + 17, by + 28, scale=2, fill=fg))
        cbx += 58
    bar.append(icon_path("volume", cbx + 6, by + 26, scale=2, fill=t["muted"]))
    # Star progress bar on right side
    prx, pry, prw = ix + 802, by + 32, iw - 826
    bar.append(beveled_box(prx, pry, prw, 10, t["bar_bg"], t["ink"], t["bevel_hi"], t["ink"], 1))
    bar.append(f'<rect x="{prx+2}" y="{pry+2}" width="{int(prw*0.64)}" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>')
    bar.append(star5_pixel(prx + int(prw * 0.64), pry + 5, 2, t["warm"], t["ink"]))
    bar.append(f'<text x="{prx}" y="{pry+24}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["muted"]}">SIDE A</text>')
    bar.append(f'<text x="{prx+prw}" y="{pry+24}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["muted"]}">HEYIMFLH</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro pixel lo-fi developer room for Muhammad Fakhri Abdullah (@heyimflh) — Build. Learn. Innovate.">'
        f'<defs>{dither_pattern_defs(t)}</defs>'
        f'{win_svg}{"".join(left)}{"".join(sc)}{"".join(bar)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "hero-animated.svg"), svg)


def build_divider(t: dict[str, str]) -> None:
    W, H = 1200, 24
    dots = []
    for x in range(18, 566, 18):
        dots.append(f'<rect x="{x}" y="10" width="6" height="4" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    for x in range(634, 1184, 18):
        dots.append(f'<rect x="{x}" y="10" width="6" height="4" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    # Centered crisp 4-point pixel star + tiny side ticks
    center = (
        f'<rect x="576" y="10" width="12" height="4" fill="{t["accent"]}" shape-rendering="crispEdges"/>'
        f'<rect x="612" y="10" width="12" height="4" fill="{t["accent"]}" shape-rendering="crispEdges"/>'
        f'{icon_path("star4", 593, 5, scale=2, fill=t["warm"])}'
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro pixel divider">{"".join(dots)}{center}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "divider-aurora.svg"), svg)


def build_section_header(t: dict[str, str], filename: str, num: str, label: str, meta: str, icon: str, accent_key: str) -> None:
    W, H = 1200, 44
    accent = t[accent_key]
    accent_hi = t[f"{accent_key}_hi"]
    accent_sh = t[f"{accent_key}_sh"]
    is_dark = t["name"] == "Midnight Vinyl"
    s = []
    # Compact folder-tab beveled bar (much slimmer than old 62px banner!)
    s.append(chamfer_rect(3, 3, W - 7, H - 5, c=3, fill=t["ink"]))
    s.append(chamfer_rect(0, 0, W - 4, H - 4, c=3, fill=t["ink"]))
    s.append(beveled_box(2, 2, W - 8, H - 8, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2))
    # Left colored index tab
    s.append(beveled_box(6, 6, 52, H - 16, accent, accent_hi, accent_sh, t["ink"], 2))
    tab_fg = t["popover"] if not is_dark else t["ink"]
    s.append(pixel_text_path(num, 32, 15, scale=2, gap=1, fill=tab_fg, align="center"))
    # Icon + title filename
    s.append(icon_path(icon, 72, 13, scale=2, fill=t["text"]))
    s.append(pixel_text_path(label, 96, 13, scale=2, gap=1, fill=t["text"]))
    # Subtle pixel dash grip extending toward right tag
    tx_end = 1138 - pixel_text_width(meta, scale=2, gap=1) - 24
    tx_start = 96 + pixel_text_width(label, scale=2, gap=1) + 22
    for gx in range(int(tx_start), int(tx_end), 12):
        s.append(f'<rect x="{gx}" y="19" width="4" height="3" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    # Right tag + tiny pixel square controls
    s.append(pixel_text_path(meta, 1132, 13, scale=2, gap=1, fill=t["muted"], align="right"))
    s.append(beveled_box(1144, 10, 20, 20, t["surface"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
    s.append(f'<rect x="1150" y="21" width="8" height="2" fill="{t["text"]}" shape-rendering="crispEdges"/>')
    s.append(beveled_box(1168, 10, 20, 20, t["warm"], t["warm_hi"], t["warm_sh"], t["ink"], 1))
    s.append(f'<rect x="1174" y="16" width="8" height="8" fill="none" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges"/>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="{esc(num + " " + label + " — " + meta)}">{"".join(s)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], filename), svg)


def make_dithered_portrait_b64(t: dict[str, str], target_size: tuple[int, int] = (154, 168)) -> str:
    """
    Create a crisp, recognizable retro ordered-dithered portrait from Photo_Profile.jpeg
    mapped cleanly onto the exact theme's 6-tone cozy palette (no harsh neon green!).
    """
    im = Image.open(PHOTO_PATH).convert("RGB")
    # Remove exact 32px white border + slightly tighter portrait framing
    cropped = im.crop((40, 128, 756, 998))
    ratio = target_size[0] / target_size[1]
    cw, ch = cropped.size
    if cw / ch < ratio:
        nh = int(round(cw / ratio))
        cropped = cropped.crop((0, ch - nh, cw, ch))
    else:
        nw = int(round(ch * ratio))
        off = (cw - nw) // 2
        cropped = cropped.crop((off, 0, off + nw, ch))

    gray = cropped.resize(target_size, Image.Resampling.LANCZOS).convert("L")
    gray = ImageEnhance.Contrast(gray).enhance(1.18)
    gray = ImageEnhance.Sharpness(gray).enhance(1.25)

    ramp_hex = t["dither_ramp"].split(",")
    ramp = np.array([[int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)] for h in ramp_hex], dtype=np.float32)

    bayer4 = (np.array([
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ], dtype=np.float32) + 0.5) / 16.0 - 0.5

    arr = np.asarray(gray, dtype=np.float32) / 255.0
    th, tw = arr.shape
    tile = np.tile(bayer4, (th // 4 + 1, tw // 4 + 1))[:th, :tw]
    # Gentle ordered dither (subtle vintage bitmap feel while keeping face crystal clear!)
    d = np.clip(arr + tile * 0.14, 0.0, 0.9999)
    idx = np.floor(d * len(ramp)).astype(np.int32)
    idx = np.clip(idx, 0, len(ramp) - 1)
    rgb = ramp[idx].astype(np.uint8)

    out_im = Image.fromarray(rgb, mode="RGB")
    buf = io.BytesIO()
    out_im.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_profile_spotlight(t: dict[str, str]) -> None:
    W, H = 1200, 344
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "about.sys — profile_card", title_icon="floppy", title_h=34,
        right_tag="@HEYIMFLH", show_controls=True, body_fill=t["surface"]
    )
    parts = [win_svg]

    # Right embedded retro portrait sub-window (avatar.bmp) — gaze looks LEFT into bio!
    pw, ph = 250, 260
    px, py = ix + iw - pw - 14, iy + (ih - ph) // 2
    pwin, (pix, piy, piw, pih) = retro_window(
        pw, ph, t, "avatar.bmp", title_icon=None, title_h=24, show_controls=False, body_fill=t["scene"], drop_shadow=False
    )
    parts.append(f'<g transform="translate({px},{py})">{pwin}')
    b64 = make_dithered_portrait_b64(t, (154, 168))
    parts.append(
        f'<image x="{pix}" y="{piy}" width="{piw}" height="{pih}" preserveAspectRatio="xMidYMid slice" '
        f'style="image-rendering:pixelated" href="data:image/png;base64,{b64}"/>'
    )
    # Crisp subtle blinking corner badge inside portrait frame
    parts.append(beveled_box(pix + 8, piy + pih - 27, 94, 21, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 1))
    parts.append(
        f'<rect x="{pix+15}" y="{piy+pih-20}" width="6" height="6" fill="{t["secondary"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></rect>'
    )
    parts.append(pixel_text_path("READY", pix + 27, piy + pih - 22, scale=2, gap=1, fill=t["popover_text"]))
    parts.append(f'</g>')

    # Left crisp editorial bio area
    lx = ix + 24
    # Eyebrow badge (sized dynamically to fit text cleanly!)
    eb_txt = "DEVELOPER PASS · 2026"
    eb_w = pixel_text_width(eb_txt, scale=2, gap=1) + 26
    parts.append(beveled_box(lx, iy + 18, eb_w, 26, t["accent"], t["accent_hi"], t["accent_sh"], t["ink"], 1))
    parts.append(pixel_text_path(eb_txt, lx + 13, iy + 24, scale=2, gap=1, fill=t["popover"] if not is_dark else t["ink"]))
    # Name
    parts.append(pixel_text_path("Muhammad Fakhri", lx, iy + 56, scale=4, gap=1, fill=t["text"], shadow=t["bevel_sh"], shadow_off=2))
    parts.append(pixel_text_path("Abdullah", lx, iy + 90, scale=4, gap=1, fill=t["accent_sh"] if not is_dark else t["accent"], shadow=t["ink"] if is_dark else t["bevel_hi"], shadow_off=2))
    # Clear bio copy (monospace for crisp rendering)
    parts.append(f'<text x="{lx}" y="{iy+142}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{t["text"]}">Informatics Student · Frontend Developer · Product Builder</text>')
    parts.append(f'<text x="{lx}" y="{iy+164}" font-family="{FONT_SANS}" font-size="13.5" fill="{t["muted"]}">Curious by nature, builder by habit — crafting calm interfaces and practical software.</text>')

    # 3 verified bio badges row
    badges = [
        ("UNS · KEBUMEN", "Informatics S1", "secondary", "home"),
        ("SEFEST 2026", "1st Place · SIAGA", "warm", "trophy"),
        ("SIC8 INDONESIA", "Ongoing Participant", "accent", "chip"),
    ]
    bx = lx
    for b_title, b_sub, ckey, ic in badges:
        bw = 216
        parts.append(beveled_box(bx, iy + 184, bw, 56, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        parts.append(f'<rect x="{bx+4}" y="{iy+188}" width="5" height="48" fill="{t[ckey]}" shape-rendering="crispEdges"/>')
        parts.append(icon_path(ic, bx + 18, iy + 205, scale=2, fill=t[f"{ckey}_sh"] if not is_dark else t[ckey]))
        parts.append(pixel_text_path(b_title, bx + 40, iy + 196, scale=2, gap=1, fill=t["text"]))
        parts.append(f'<text x="{bx+40}" y="{iy+226}" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{esc(b_sub)}</text>')
        bx += bw + 14

    # Bottom steaming mug + chunky LinkedIn CTA button
    parts.append(icon_path("star4", lx, iy + 258, scale=2, fill=t["warm_sh"] if not is_dark else t["warm"]))
    parts.append(f'<text x="{lx+20}" y="{iy+269}" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">base: Jakarta &amp; Kebumen · status: open_to_collaborate</text>')
    # CTA pill button (entire SVG wrapped in LinkedIn <a>)
    parts.append(beveled_box(lx + 650, iy + 248, 200, 30, t["secondary"], t["secondary_hi"], t["secondary_sh"], t["ink"], 2))
    parts.append(pixel_text_path("LINKEDIN ->", lx + 750, iy + 256, scale=2, gap=1, fill=t["popover"] if not is_dark else t["ink"], align="center"))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro dithered developer portrait card for Muhammad Fakhri Abdullah (@heyimflh) — UNS Kebumen, SEFEST 2026 Winner, SIC8 Indonesia">'
        f'{"".join(parts)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "profile-spotlight.svg"), svg)


def build_terminal_about(t: dict[str, str]) -> None:
    W, H = 1200, 266
    # Two-tone contrast popover window! (Dark plum #3C3144 in light / Cocoa-plum #231E30 in dark!)
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "config.json — ~/heyimflh", title_icon="terminal", title_h=32,
        right_tag="READ ONLY", show_controls=True, body_fill=t["popover"]
    )
    parts = [win_svg]
    # Code pane left
    key_col = t["accent"] if t["name"] == "Midnight Vinyl" else "#C7BEF3"
    str_col = t["secondary"] if t["name"] == "Midnight Vinyl" else "#B4D4B2"
    num_col = t["warm"] if t["name"] == "Midnight Vinyl" else "#F2CFA0"
    punc_col = t["popover_muted"]

    lines = [
        ("01", [("{", punc_col)]),
        ("02", [('  "name"', key_col), (": ", punc_col), ('"Muhammad Fakhri Abdullah"', str_col), (",", punc_col)]),
        ("03", [('  "handle"', key_col), (": ", punc_col), ('"@heyimflh"', str_col), (",", punc_col)]),
        ("04", [('  "campus"', key_col), (": ", punc_col), ('"Universitas Sebelas Maret (UNS), PSDKU Kebumen"', str_col), (",", punc_col)]),
        ("05", [('  "roles"', key_col), (": [", punc_col), ('"Informatics Student"', num_col), (", ", punc_col), ('"Frontend Dev"', num_col), (", ", punc_col), ('"Builder"', num_col), ("],", punc_col)]),
        ("06", [('  "tagline"', key_col), (": ", punc_col), ('"Build. Learn. Innovate."', str_col), (",", punc_col)]),
        ("07", [('  "open_to_collab"', key_col), (": ", punc_col), ("true", num_col)]),
        ("08", [("}", punc_col)]),
    ]
    for i, (ln, segs) in enumerate(lines):
        ly = iy + 28 + i * 21
        parts.append(f'<text x="{ix+18}" y="{ly}" font-family="{FONT_MONO}" font-size="12" fill="{t["popover_muted"]}" opacity="0.7">{ln}</text>')
        spans = "".join(f'<tspan fill="{c}">{esc(txt)}</tspan>' for txt, c in segs)
        parts.append(f'<text x="{ix+50}" y="{ly}" font-family="{FONT_MONO}" font-size="13">{spans}</text>')

    # Blinking pixel cursor after "}"
    parts.append(
        f'<rect x="{ix+62}" y="{iy+164}" width="8" height="14" fill="{num_col}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.05s" repeatCount="indefinite"/></rect>'
    )

    # Right summary sub-panel inside contrast popover
    rx, ry, rw = ix + 786, iy + 14, iw - 804
    parts.append(beveled_box(rx, ry, rw, ih - 28, t["popover_sh"], t["popover_hi"], t["ink"], t["ink"], 2))
    rows = [
        ("THEME", t["name"], "accent"),
        ("FOCUS", "Web · Mobile · Geo", "secondary"),
        ("STATUS", "Building & Learning", "warm"),
    ]
    for i, (k, v, ck) in enumerate(rows):
        cy = ry + 18 + i * 52
        parts.append(f'<rect x="{rx+16}" y="{cy+4}" width="6" height="32" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        parts.append(pixel_text_path(k, rx + 30, cy + 4, scale=2, gap=1, fill=t[ck] if t["name"] == "Midnight Vinyl" else t["popover_muted"]))
        parts.append(f'<text x="{rx+30}" y="{cy+33}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["popover_text"]}">{esc(v)}</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro contrast config.json terminal panel for Muhammad Fakhri Abdullah (@heyimflh)">'
        f'{"".join(parts)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "terminal-about.svg"), svg)


def build_project_browser_png(t: dict[str, str], raw_name: str, out_name: str,
                              url: str, title: str, badge: str, stack_tags: list[str],
                              badge_key: str, veil_rgba: tuple[int, int, int, int] | None = None) -> None:
    """Wrap REAL live capture inside unified retro pixel browser chrome with metadata strip."""
    raw_path = SCRATCH_DIR / raw_name
    if not raw_path.exists():
        raise FileNotFoundError(f"Missing live capture: {raw_path}")
    raw = Image.open(raw_path).convert("RGBA")

    def hex_rgb(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    W = 1000
    title_h = 36
    meta_h = 46
    pad_x = 12
    pad_top = title_h + 12
    sw = W - pad_x * 2 - 4
    sh = int(round(sw * 9 / 16))  # crisp 16:9 viewport
    H = pad_top + sh + 10 + meta_h + 14

    ink = hex_rgb(t["ink"])
    frame = hex_rgb(t["frame"])
    hi = hex_rgb(t["bevel_hi"])
    sh_c = hex_rgb(t["bevel_sh"])
    surf = hex_rgb(t["surface"])
    txt = hex_rgb(t["text"])
    muted = hex_rgb(t["muted"])
    b_col = hex_rgb(t[badge_key])
    b_hi = hex_rgb(t[f"{badge_key}_hi"])
    b_sh = hex_rgb(t[f"{badge_key}_sh"])

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    def draw_chamfer(x0, y0, x1, y1, c, fill):
        pts = [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
        d.polygon(pts, fill=fill)

    # Offset pixel drop shadow + outer ink + retro frame bevel
    draw_chamfer(4, 4, W - 1, H - 1, 6, ink + (255,))
    draw_chamfer(0, 0, W - 5, H - 5, 6, ink + (255,))
    draw_chamfer(2, 2, W - 7, H - 7, 4, frame + (255,))
    d.rectangle([6, 2, W - 11, 4], fill=hi + (255,))
    d.rectangle([2, 6, 4, H - 11], fill=hi + (255,))
    d.rectangle([6, H - 9, W - 11, H - 7], fill=sh_c + (255,))
    d.rectangle([W - 9, 6, W - 7, H - 11], fill=sh_c + (255,))

    # Title bar separator
    tb_y = 4 + title_h
    d.rectangle([6, tb_y, W - 11, tb_y + 2], fill=ink + (255,))
    d.rectangle([6, tb_y + 2, W - 11, tb_y + 4], fill=hi + (255,))

    # Fonts via local Windows Consolas/Inter (for crisp metadata strip in PNG)
    f_mono = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 14)
    f_bold = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 15)
    f_small = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 12)

    # Title bar URL pill
    d.rectangle([16, 11, 610, 33], fill=ink + (255,))
    d.rectangle([18, 13, 608, 31], fill=surf + (255,))
    d.ellipse([26, 18, 34, 26], fill=b_col + (255,))
    d.text((42, 15), url, font=f_mono, fill=txt + (255,))

    # Window controls on top-right
    bx = W - 18 - 22
    for label_c in ["×", "□", "_"]:
        d.rectangle([bx, 11, bx + 22, 33], fill=ink + (255,))
        d.rectangle([bx + 2, 13, bx + 20, 31], fill=frame + (255,))
        d.rectangle([bx + 2, 13, bx + 20, 14], fill=hi + (255,))
        d.rectangle([bx + 2, 30, bx + 20, 31], fill=sh_c + (255,))
        d.text((bx + 7, 13), label_c, font=f_small, fill=txt + (255,))
        bx -= 26

    # Real screenshot crop-fit preserving full width & aspect ratio
    src_ar = raw.width / raw.height
    dst_ar = sw / sh
    if src_ar > dst_ar:
        nw = int(raw.height * dst_ar)
        off = (raw.width - nw) // 2
        raw = raw.crop((off, 0, off + nw, raw.height))
    else:
        nh = int(raw.width / dst_ar)
        raw = raw.crop((0, 0, raw.width, nh))
    shot = raw.resize((sw, sh), Image.Resampling.LANCZOS)

    # Optional subtle harmonious contrast veil so bright SIAGA sits smoothly in dark mode
    # and dark NUSANTARAYA sits smoothly in light mode
    if veil_rgba:
        veil = Image.new("RGBA", shot.size, veil_rgba)
        shot = Image.alpha_composite(shot, veil)

    d.rectangle([pad_x - 2, pad_top - 2, pad_x + sw + 1, pad_top + sh + 1], fill=ink + (255,))
    canvas.paste(shot, (pad_x, pad_top))

    # Compact bottom metadata strip (title, award/status badge, stack tags)
    my = pad_top + sh + 10
    d.rectangle([pad_x - 2, my - 2, W - pad_x - 3, my + meta_h + 1], fill=ink + (255,))
    d.rectangle([pad_x, my, W - pad_x - 5, my + meta_h - 1], fill=surf + (255,))
    d.rectangle([pad_x, my, W - pad_x - 5, my + 2], fill=hi + (255,))

    # Title
    d.text((pad_x + 14, my + 14), title, font=f_bold, fill=txt + (255,))
    # Award/Status beveled pill
    tb = f_small.getbbox(badge)
    bw = tb[2] - tb[0] + 20
    bx0 = pad_x + 185
    d.rectangle([bx0, my + 11, bx0 + bw, my + 34], fill=ink + (255,))
    d.rectangle([bx0 + 2, my + 13, bx0 + bw - 2, my + 32], fill=b_col + (255,))
    d.rectangle([bx0 + 2, my + 13, bx0 + bw - 2, my + 14], fill=b_hi + (255,))
    d.rectangle([bx0 + 2, my + 31, bx0 + bw - 2, my + 32], fill=b_sh + (255,))
    badge_txt_col = hex_rgb(t["popover"]) if t["name"] == "Daydream Desk" else hex_rgb(t["ink"])
    d.text((bx0 + 10, my + 16), badge, font=f_small, fill=badge_txt_col + (255,))

    # Stack tags right-aligned
    tag_x = W - pad_x - 16
    for tag in reversed(stack_tags):
        tt = f_small.getbbox(tag)
        tw = tt[2] - tt[0] + 16
        tag_x -= tw
        d.rectangle([tag_x, my + 12, tag_x + tw, my + 33], fill=ink + (255,))
        d.rectangle([tag_x + 1, my + 13, tag_x + tw - 1, my + 32], fill=hex_rgb(t["pill_bg"]) + (255,))
        d.text((tag_x + 8, my + 16), tag, font=f_small, fill=muted + (255,))
        tag_x -= 6

    out_path = Path(t["out_dir"]) / "projects" / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Quantize to crisp 256-color palette preserving alpha
    q = canvas.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(out_path, format="PNG", optimize=True)
    print(f"  OK {out_path.relative_to(REPO_ROOT).as_posix():42s} {os.path.getsize(out_path)/1024:5.1f} KB")


def build_koshub_card(t: dict[str, str]) -> None:
    W, H = 600, 310
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "koshub.apk", title_icon="home", title_h=30,
        right_tag="03", show_controls=True, body_fill=t["surface"]
    )
    p = [win_svg]
    # Header + description
    p.append(beveled_box(ix + 14, iy + 12, 166, 22, t["secondary"], t["secondary_hi"], t["secondary_sh"], t["ink"], 1))
    p.append(f'<text x="{ix+97}" y="{iy+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t["popover"] if not is_dark else t["ink"]}">ANDROID · ACADEMIC</text>')
    p.append(pixel_text_path("KosHub", ix + 14, iy + 44, scale=3, gap=1, fill=t["text"]))
    p.append(f'<text x="{ix+14}" y="{iy+84}" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">Student boarding-house search, booking &amp; owner ops.</text>')

    # Pixel-blueprint scene box
    bx, by, bw, bh = ix + 14, iy + 96, iw - 28, 108
    p.append(f'<rect x="{bx-2}" y="{by-2}" width="{bw+4}" height="{bh+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{t["scene"]}" shape-rendering="crispEdges"/>')
    # Dotted pixel blueprint grid
    for gx in range(bx + 16, bx + bw, 24):
        for gy in range(by + 16, by + bh, 24):
            p.append(f'<rect x="{gx}" y="{gy}" width="2" height="2" fill="{t["bevel_hi"]}" opacity="0.22" shape-rendering="crispEdges"/>')

    # Boarding house -> Firebase -> Map Pin animated packet diagram
    p.append(f'<rect x="{bx+110}" y="{by+52}" width="110" height="4" fill="{t["warm"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx+308}" y="{by+52}" width="110" height="4" fill="{t["secondary"]}" shape-rendering="crispEdges"/>')
    p.append(
        f'<rect y="{by+48}" width="12" height="12" fill="{t["warm"]}" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges">'
        f'<animate attributeName="x" values="{bx+112};{bx+208};{bx+112}" dur="2.8s" repeatCount="indefinite"/></rect>'
    )
    p.append(
        f'<rect y="{by+48}" width="12" height="12" fill="{t["secondary"]}" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges">'
        f'<animate attributeName="x" values="{bx+310};{bx+406};{bx+310}" dur="2.8s" begin="0.7s" repeatCount="indefinite"/></rect>'
    )
    for nx, lbl, ic, ck in [(bx+20, "KOS", "home", "secondary"), (bx+220, "FIREBASE", "chip", "warm"), (bx+418, "MAP", "pin", "accent")]:
        p.append(beveled_box(nx, by + 22, 92, 64, t["surface"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        p.append(icon_path(ic, nx + 39, by + 32, scale=2, fill=t[f"{ck}_sh"] if not is_dark else t[ck]))
        p.append(f'<text x="{nx+46}" y="{by+68}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="0.05em" fill="{t["text"]}">{lbl}</text>')

    # Stack pills (high contrast!)
    tx = ix + 14
    for tag in ["Java", "Android", "Firebase", "Mapbox"]:
        tw = len(tag) * 7.6 + 22
        p.append(beveled_box(tx, iy + 216, int(tw), 24, t["pill_bg"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
        p.append(f'<text x="{tx+tw/2:.1f}" y="{iy+232}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["pill_text"]}">{tag}</text>')
        tx += int(tw) + 8
    p.append(pixel_text_path("REPO ->", ix + iw - 14, iy + 223, scale=2, gap=1, fill=t["accent_sh"] if not is_dark else t["accent"], align="right"))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="KosHub Android boarding-house app blueprint card — Java, Android, Firebase">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "projects", "koshub-card.svg"), svg)


def build_kelana_card(t: dict[str, str]) -> None:
    W, H = 600, 310
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "kelana.py", title_icon="chart", title_h=30,
        right_tag="04", show_controls=True, body_fill=t["surface"]
    )
    p = [win_svg]
    p.append(beveled_box(ix + 14, iy + 12, 160, 22, t["accent"], t["accent_hi"], t["accent_sh"], t["ink"], 1))
    p.append(f'<text x="{ix+94}" y="{iy+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t["popover"] if not is_dark else t["ink"]}">TEAM · PYTHON CLI</text>')
    p.append(pixel_text_path("KELANA", ix + 14, iy + 44, scale=3, gap=1, fill=t["text"]))
    p.append(f'<text x="{ix+14}" y="{iy+84}" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">2D Laplace FDM air-temperature estimation (Kebumen).</text>')

    # Discrete pixel heatmap contour field!
    bx, by, bw, bh = ix + 14, iy + 96, iw - 28, 108
    p.append(f'<rect x="{bx-2}" y="{by-2}" width="{bw+4}" height="{bh+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    cols, rows = 26, 6
    cw, ch = bw / cols, bh / rows
    heat_pal = (
        [t["scene_sky"], t["scene"], t["secondary_sh"], t["secondary"], t["warm"], t["accent"]]
        if not is_dark
        else [t["popover"], t["scene"], t["frame"], t["secondary_sh"], t["accent"], t["warm"]]
    )
    for ry in range(rows):
        for cx in range(cols):
            val = 0.5 + 0.35 * math.sin(cx * 0.42 + ry * 0.6) + 0.25 * math.cos(cx * 0.25 - ry * 0.8)
            ci = max(0, min(len(heat_pal) - 1, int(val * len(heat_pal))))
            p.append(f'<rect x="{bx+cx*cw:.1f}" y="{by+ry*ch:.1f}" width="{cw+0.5:.1f}" height="{ch+0.5:.1f}" fill="{heat_pal[ci]}" shape-rendering="crispEdges"/>')

    # Subtle animated sensor marker pixels
    for sx, sy, dly in [(bx+110, by+42, 0.0), (bx+256, by+56, 0.7), (bx+416, by+34, 1.4)]:
        p.append(
            f'<rect x="{sx-6}" y="{sy-6}" width="12" height="12" fill="{t["warm"]}" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges">'
            f'<animate attributeName="opacity" values="1;0.45;1" dur="2.2s" begin="{dly}s" repeatCount="indefinite"/></rect>'
        )
    # Crisp popover equation pill
    p.append(beveled_box(bx + 12, by + 12, 186, 26, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 1))
    p.append(f'<text x="{bx+105}" y="{by+29}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["popover_text"]}">∇²T = 0  ·  A·T = b</text>')
    p.append(beveled_box(bx + bw - 196, by + bh - 34, 184, 24, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 1))
    p.append(f'<text x="{bx+bw-104}" y="{by+bh-18}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{t["warm"]}">Gauss · LU · Gauss-Seidel</text>')

    tx = ix + 14
    for tag in ["Python", "NumPy", "PyProj", "pytest"]:
        tw = len(tag) * 7.6 + 22
        p.append(beveled_box(tx, iy + 216, int(tw), 24, t["pill_bg"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
        p.append(f'<text x="{tx+tw/2:.1f}" y="{iy+232}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["pill_text"]}">{tag}</text>')
        tx += int(tw) + 8
    p.append(pixel_text_path("REPO ->", ix + iw - 14, iy + 223, scale=2, gap=1, fill=t["accent_sh"] if not is_dark else t["accent"], align="right"))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="KELANA Python numerical temperature estimation pixel heatmap card">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "projects", "kelana-card.svg"), svg)


def build_tech_arsenal(t: dict[str, str]) -> None:
    W, H = 1200, 276
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "stack.cfg — verified_toolbox", title_icon="chip", title_h=32,
        right_tag="2x2 GRID", show_controls=True, body_fill=t["surface"]
    )
    p = [win_svg]
    cats = [
        ("LANGUAGES", "code", "accent", ["C", "Java", "Python", "JavaScript", "TypeScript"]),
        ("WEB & UI", "globe", "secondary", ["HTML5", "CSS3", "Tailwind CSS", "React", "Next.js", "Vite"]),
        ("BACKEND & GEO", "pin", "warm", ["Firebase", "Mapbox GL JS", "D3 Geo", "Three.js"]),
        ("TOOLS", "gear", "accent", ["Git", "GitHub", "Android Studio", "pytest", "Vitest"]),
    ]
    cw = (iw - 36) // 2
    ch = (ih - 34) // 2
    for idx, (title, ic, ck, items) in enumerate(cats):
        col_i = idx % 2
        row_i = idx // 2
        cx = ix + 12 + col_i * (cw + 12)
        cy = iy + 12 + row_i * (ch + 10)
        p.append(beveled_box(cx, cy, cw, ch, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        # Colored sub-header bar
        p.append(f'<rect x="{cx+2}" y="{cy+2}" width="{cw-4}" height="28" fill="{t["frame"]}" shape-rendering="crispEdges"/>')
        p.append(f'<rect x="{cx+2}" y="{cy+30}" width="{cw-4}" height="2" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
        p.append(f'<rect x="{cx+2}" y="{cy+2}" width="6" height="28" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        p.append(icon_path(ic, cx + 16, cy + 9, scale=2, fill=t["text"]))
        p.append(pixel_text_path(title, cx + 38, cy + 9, scale=2, gap=1, fill=t["text"]))
        # High-contrast pill badges
        px, py = cx + 14, cy + 44
        for item in items:
            pw = max(len(item) * 7.8 + 28, 60)
            if px + pw > cx + cw - 12:
                px = cx + 14
                py += 32
            p.append(beveled_box(int(px), py, int(pw), 24, t["pill_bg"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
            p.append(f'<rect x="{int(px)+8}" y="{py+9}" width="6" height="6" fill="{t[ck]}" shape-rendering="crispEdges"/>')
            p.append(f'<text x="{int(px)+20}" y="{py+16}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["pill_text"]}">{esc(item)}</text>')
            px += pw + 8

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro pixel 2x2 tech stack grid: Languages, Web and UI, Backend and Geo, and Tools">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "tech-arsenal.svg"), svg)


def build_telemetry_deck(t: dict[str, str]) -> None:
    W, H = 1200, 236
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "telemetry.log — dec_2026", title_icon="chart", title_h=32,
        right_tag="SNAPSHOT", show_controls=True, body_fill=t["surface"]
    )
    p = [win_svg]

    # 4 verified KPI readout tiles (NO invented metrics!)
    kpis = [
        ("CONTRIBUTIONS", "339", "past 1 year", "accent", [4,7,5,9,6,10,8]),
        ("PUBLIC REPOS", "40", "4 Vercel live", "secondary", [3,4,5,6,6,8,9]),
        ("ACTIVE DAYS", "105", "in past year", "warm", [5,8,6,7,9,6,8]),
        ("BEST STREAK", "12d", "longest run", "accent", [2,4,6,8,10,9,7]),
    ]
    kw = 172
    for i, (lbl, val, sub, ck, bars) in enumerate(kpis):
        kx = ix + 12 + i * (kw + 10)
        ky = iy + 12
        kh = ih - 24
        p.append(beveled_box(kx, ky, kw, kh, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        p.append(f'<rect x="{kx+2}" y="{ky+2}" width="{kw-4}" height="6" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        p.append(f'<text x="{kx+12}" y="{ky+26}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t["muted"]}">{lbl}</text>')
        p.append(pixel_text_path(val, kx + 12, ky + 38, scale=4, gap=1, fill=t["text"], shadow=t["bevel_sh"], shadow_off=2))
        p.append(f'<text x="{kx+12}" y="{ky+90}" font-family="{FONT_MONO}" font-size="11" fill="{t["muted"]}">{sub}</text>')
        # Mini animated retro audio-meter bars
        for bi, bh in enumerate(bars):
            bx = kx + 14 + bi * 21
            bh_px = bh * 4
            alt = max(8, bh_px - 10 + (bi % 3) * 6)
            p.append(
                f'<rect x="{bx}" y="{ky+kh-16-bh_px}" width="14" height="{bh_px}" fill="{t[ck]}" stroke="{t["ink"]}" stroke-width="1" shape-rendering="crispEdges">'
                f'<animate attributeName="height" values="{bh_px};{alt};{bh_px}" dur="{1.9+(bi%3)*0.4:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="y" values="{ky+kh-16-bh_px};{ky+kh-16-alt};{ky+kh-16-bh_px}" dur="{1.9+(bi%3)*0.4:.1f}s" repeatCount="indefinite"/></rect>'
            )

    # Right panel: pixel-bar primary repository languages (verified 34 repos)
    lx = ix + 12 + 4 * (kw + 10)
    lw = iw - (lx - ix) - 12
    ly, lh = iy + 12, ih - 24
    p.append(beveled_box(lx, ly, lw, lh, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 2))
    p.append(f'<text x="{lx+14}" y="{ly+23}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t["popover_text"]}">PRIMARY LANGUAGES</text>')
    p.append(f'<text x="{lx+lw-14}" y="{ly+23}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t["popover_muted"]}">34 REPOS</text>')
    langs = [
        ("TypeScript", 9, 26, "accent"),
        ("HTML",       9, 26, "warm"),
        ("C",          6, 18, "secondary"),
        ("Python",     3,  9, "accent"),
        ("Java",       3,  9, "warm"),
        ("JS & CSS",   4, 12, "secondary"),
    ]
    for i, (ln, cnt, pct, ck) in enumerate(langs):
        row_y = ly + 36 + i * 21
        p.append(f'<text x="{lx+14}" y="{row_y+10}" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["popover_text"]}">{esc(ln)}</text>')
        bar_x, bar_w = lx + 102, lw - 156
        # Segmented pixel bar blocks!
        segs = 18
        filled = max(1, round(pct / 100 * segs * 3.0))  # scaled relative to ~33% max cleanly
        filled = min(segs, max(1, round((cnt / 9.0) * (segs - 3))))
        sw = (bar_w - (segs - 1) * 2) / segs
        for si in range(segs):
            sx = bar_x + si * (sw + 2)
            col = t[ck] if si < filled else t["popover_hi"]
            p.append(f'<rect x="{sx:.1f}" y="{row_y+2}" width="{sw:.1f}" height="10" fill="{col}" shape-rendering="crispEdges"/>')
        p.append(f'<text x="{lx+lw-14}" y="{row_y+10}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" fill="{t["popover_muted"]}">{pct}%</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro telemetry.log showing 339 contributions, 40 public repos, 105 active days, 12-day longest streak, and primary languages">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "telemetry-deck.svg"), svg)


def build_exploring_radar(t: dict[str, str]) -> None:
    W, H = 1200, 174
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "exploring.sys — active_tracks", title_icon="compass", title_h=30,
        right_tag="LEARNING", show_controls=True, body_fill=t["surface"]
    )
    p = [win_svg]
    items = [
        ("AI", "Artificial", "Intelligence", "brain", "accent", 4),
        ("IoT", "Internet of", "Things", "wifi", "secondary", 3),
        ("SEC", "Cybersecurity", "Foundations", "shield", "warm", 3),
        ("SWE", "Software", "Engineering", "gear", "accent", 4),
        ("NUM", "Numerical", "Computing", "wave", "secondary", 4),
    ]
    cw = (iw - 60) // 5
    for i, (code, l1, l2, ic, ck, stars) in enumerate(items):
        cx = ix + 10 + i * (cw + 10)
        cy = iy + 10
        ch = ih - 20
        p.append(beveled_box(cx, cy, cw, ch, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        p.append(f'<text x="{cx+12}" y="{cy+20}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.06em" fill="{t[f"{ck}_sh"] if not is_dark else t[ck]}">{code}</text>')
        p.append(icon_path(ic, cx + cw // 2 - 14, cy + 20, scale=4, fill=t[f"{ck}_sh"] if not is_dark else t[ck]))
        p.append(f'<text x="{cx+cw//2}" y="{cy+68}" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["text"]}">{l1}</text>')
        p.append(f'<text x="{cx+cw//2}" y="{cy+84}" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{l2}</text>')
        # Tiny pixel meter bar
        bx, by, bw = cx + 18, cy + 94, cw - 36
        p.append(beveled_box(bx, by, bw, 8, t["bar_bg"], t["ink"], t["bevel_hi"], t["ink"], 1))
        p.append(f'<rect x="{bx+1}" y="{by+1}" width="{int((bw-2)*stars/5)}" height="6" fill="{t[ck]}" shape-rendering="crispEdges"/>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Exploring AI, IoT, Cybersecurity, Software Engineering, and Numerical Computing">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "exploring-radar.svg"), svg)


def build_achievements(t: dict[str, str]) -> None:
    W, H = 1200, 148
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window(
        W, H, t, "awards.mem — milestones", title_icon="trophy", title_h=30,
        right_tag="2026", show_controls=True, body_fill=t["surface"]
    )
    p = [win_svg]
    cw = (iw - 34) // 2
    cards = [
        (ix + 12, "AWARD · 2026", "1st Place · SEFEST 2026", "SIAGA · Aerial Geospatial Platform (SDG 9)", "trophy", "warm"),
        (ix + 22 + cw, "PROGRAM · ONGOING", "Samsung Innovation Campus", "SIC8 Indonesia · Selected Participant (2026)", "cassette", "secondary"),
    ]
    for cx, tag, title, sub, ic, ck in cards:
        cy, ch = iy + 10, ih - 20
        p.append(beveled_box(cx, cy, cw, ch, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], t["ink"], 2))
        p.append(f'<rect x="{cx+2}" y="{cy+2}" width="8" height="{ch-4}" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        # Icon medallion
        p.append(beveled_box(cx + 22, cy + 16, 54, 54, t[ck], t[f"{ck}_hi"], t[f"{ck}_sh"], t["ink"], 2))
        p.append(icon_path(ic, cx + 35, cy + 29, scale=4, fill=t["popover"] if not is_dark else t["ink"]))
        # Text
        p.append(f'<text x="{cx+92}" y="{cy+22}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.08em" fill="{t[f"{ck}_sh"] if not is_dark else t[ck]}">{tag}</text>')
        p.append(pixel_text_path(title, cx + 92, cy + 32, scale=2, gap=1, fill=t["text"]))
        p.append(f'<text x="{cx+92}" y="{cy+64}" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{esc(sub)}</text>')
        p.append(star5_pixel(cx + cw - 28, cy + 24, 2, t["warm"], t["ink"]))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Achievements: 1st Place SEFEST 2026 for SIAGA and Samsung Innovation Campus 2026 SIC8 Indonesia participant">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "achievements-showcase.svg"), svg)


def build_connect_button(t: dict[str, str], filename: str, label: str, sub: str, ic: str, ck: str) -> None:
    W, H = 248, 56
    is_dark = t["name"] == "Midnight Vinyl"
    p = []
    p.append(chamfer_rect(3, 3, W - 4, H - 4, c=3, fill=t["ink"]))
    p.append(chamfer_rect(0, 0, W - 4, H - 4, c=3, fill=t["ink"]))
    p.append(beveled_box(2, 2, W - 8, H - 8, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 3))
    # Icon cap
    p.append(beveled_box(12, 10, 34, 34, t[ck], t[f"{ck}_hi"], t[f"{ck}_sh"], t["ink"], 2))
    p.append(icon_path(ic, 22, 20, scale=2, fill=t["popover"] if not is_dark else t["ink"]))
    p.append(pixel_text_path(label, 56, 14, scale=2, gap=1, fill=t["text"]))
    p.append(f'<text x="56" y="42" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">{esc(sub)}</text>')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="{esc(label + " — " + sub)}">{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], filename), svg)


def build_footer(t: dict[str, str]) -> None:
    W, H = 1200, 74
    is_dark = t["name"] == "Midnight Vinyl"
    p = []
    p.append(chamfer_rect(3, 3, W - 7, H - 5, c=3, fill=t["ink"]))
    p.append(chamfer_rect(0, 0, W - 4, H - 4, c=3, fill=t["ink"]))
    p.append(beveled_box(2, 2, W - 8, H - 8, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2))
    p.append(beveled_box(12, 12, W - 28, H - 28, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 2))
    p.append(
        f'<rect x="26" y="30" width="8" height="8" fill="{t["secondary"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></rect>'
    )
    p.append(pixel_text_path("status: open_to_collaborate · Build. Learn. Innovate.", 44, 28, scale=2, gap=1, fill=t["popover_text"]))
    # Star progress bar 100% on right
    px, py, pw = 876, 30, 210
    p.append(beveled_box(px, py, pw, 10, t["popover_sh"], t["ink"], t["popover_hi"], t["ink"], 1))
    p.append(f'<rect x="{px+2}" y="{py+2}" width="{pw-4}" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>')
    p.append(star5_pixel(px + pw - 2, py + 5, 2, t["warm"], t["ink"]))
    p.append(pixel_text_path("100%", 1164, 28, scale=2, gap=1, fill=t["warm"], align="right"))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Status bar footer: open_to_collaborate, Build. Learn. Innovate., 100%">{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "footer-aurora.svg"), svg)


def build_ambience_gif(t: dict[str, str]) -> None:
    """Compact seamless lo-fi pixel skyline ambience strip (< 200 KB!)."""
    def hrgb(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    W, H = 900, 92
    N_FRAMES = 24
    FRAME_MS = 160  # 3.84s gentle cozy loop
    is_dark = t["name"] == "Midnight Vinyl"

    ink = hrgb(t["ink"])
    frame_c = hrgb(t["frame"])
    hi_c = hrgb(t["bevel_hi"])
    sh_c = hrgb(t["bevel_sh"])
    sky1 = hrgb(t["scene_sky"])
    sky2 = hrgb(t["scene_sky2"])
    bldg1 = hrgb(t["scene_alt"])
    bldg2 = hrgb(t["scene"])
    warm = hrgb(t["warm"])
    acc = hrgb(t["accent"])
    sec = hrgb(t["secondary"])
    cloud_c = hrgb(t["scene_cloud"])

    # Static pixel skyline buildings
    rng = np.random.default_rng(77)
    buildings = []
    bx = 8
    while bx < W - 12:
        bw = int(rng.choice([34, 44, 52, 62]))
        bh = int(rng.choice([22, 30, 38, 46, 52]))
        layer = bldg1 if rng.random() < 0.55 else bldg2
        wins = []
        for wy in range(H - 12 - bh + 8, H - 16, 10):
            for wx in range(bx + 6, bx + bw - 8, 10):
                if rng.random() < 0.42:
                    wins.append((wx, wy, warm if rng.random() < 0.72 else acc, float(rng.uniform(0, 2 * math.pi))))
        buildings.append((bx, bw, bh, layer, wins))
        bx += bw + int(rng.choice([0, 4, 8]))

    stars = [(int(rng.uniform(20, W - 20)), int(rng.uniform(14, 46)), float(rng.uniform(0, 2 * math.pi))) for _ in range(26)]

    frames = []
    for k in range(N_FRAMES):
        theta = 2.0 * math.pi * k / N_FRAMES
        im = Image.new("RGB", (W, H), sky1)
        d = ImageDraw.Draw(im)
        # Dithered horizon band
        d.rectangle([0, H // 2, W, H], fill=sky2)
        for sx in range(0, W, 8):
            d.rectangle([sx, H // 2 - 4, sx + 4, H // 2], fill=sky2)

        if is_dark:
            # Moon + twinkling pixel stars
            d.rectangle([W - 88, 16, W - 68, 36], fill=warm)
            d.rectangle([W - 80, 14, W - 64, 32], fill=sky1)
            for sx, sy, phi in stars:
                if math.sin(theta + phi) > -0.1:
                    d.rectangle([sx, sy, sx + 3, sy + 3], fill=warm if (sx % 3 == 0) else acc)
        else:
            # Gentle drifting pastel pixel clouds + warm sun
            d.rectangle([W - 92, 16, W - 66, 40], fill=warm)
            for cx0, cy0, cw0, speed in [(90, 22, 62, 1), (340, 16, 78, -1), (610, 26, 56, 1)]:
                ox = int(round(math.sin(theta) * 18 * speed))
                d.rectangle([cx0 + ox, cy0 + 8, cx0 + ox + cw0, cy0 + 20], fill=cloud_c)
                d.rectangle([cx0 + ox + 12, cy0, cx0 + ox + cw0 - 12, cy0 + 10], fill=cloud_c)

        # Buildings + gently blinking windows
        for bx0, bw0, bh0, col, wins in buildings:
            d.rectangle([bx0, H - 8 - bh0, bx0 + bw0, H - 8], fill=col)
            d.rectangle([bx0, H - 8 - bh0, bx0 + bw0, H - 8 - bh0 + 2], fill=ink)
            for wx, wy, wc, phi in wins:
                lit = math.sin(theta + phi) > -0.55
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=wc if lit else sky1)

        # Subtle mini audio equalizer pulse on left side
        for ei in range(12):
            eh = int(6 + 10 * (0.5 + 0.5 * math.sin(theta + ei * 0.7)))
            ex = 22 + ei * 10
            d.rectangle([ex, H - 10 - eh, ex + 6, H - 10], fill=sec if ei % 2 == 0 else acc)

        # Retro outer double pixel border
        d.rectangle([0, 0, W - 1, H - 1], outline=ink, width=2)
        d.rectangle([2, 2, W - 3, H - 3], outline=frame_c, width=4)
        d.line([(4, 2), (W - 5, 2)], fill=hi_c, width=2)
        d.line([(4, H - 3), (W - 5, H - 3)], fill=sh_c, width=2)

        frames.append(im)

    strip = Image.new("RGB", (W, H * 4))
    for i in range(4):
        strip.paste(frames[i * (N_FRAMES // 4)], (0, i * H))
    pal = strip.quantize(colors=48, method=Image.Quantize.MEDIANCUT)
    pframes = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    out_path = Path(t["out_dir"]) / "aurora-loop.gif"
    pframes[0].save(
        out_path, format="GIF", save_all=True, append_images=pframes[1:],
        duration=FRAME_MS, loop=0, optimize=True, disposal=1
    )
    print(f"  OK {out_path.relative_to(REPO_ROOT).as_posix():42s} {os.path.getsize(out_path)/1024:5.1f} KB")


def generate_theme(key: str) -> None:
    t = THEMES[key]
    print(f"\n=== Generating {key.upper()} ({t['name']}) ===")
    os.makedirs(t["out_dir"], exist_ok=True)
    build_hero(t)
    build_divider(t)
    build_section_header(t, "header-about.svg",     "01", "about.sys",     "UNS · INFORMATICS", "folder",   "secondary")
    build_section_header(t, "header-works.svg",     "02", "projects.dir",  "4 CURATED APPS",    "folder",   "accent")
    build_section_header(t, "header-stack.svg",     "03", "stack.cfg",     "VERIFIED TOOLS",    "chip",     "warm")
    build_section_header(t, "header-telemetry.svg", "04", "telemetry.log", "DEC 2026",          "chart",    "secondary")
    build_section_header(t, "header-exploring.svg", "05", "awards.mem",    "SEFEST · SIC8",     "trophy",   "warm")
    build_section_header(t, "header-connect.svg",   "06", "connect.lnk",   "SAY HELLO",         "link",     "accent")
    build_profile_spotlight(t)
    build_terminal_about(t)

    # Subtle contrast-harmonizing veil so bright SIAGA sits smoothly in dark mode & dark NUSANTARAYA in light mode
    siaga_veil = (22, 25, 38, 28) if key == "dark" else None
    nusa_veil  = (234, 227, 213, 24) if key == "light" else None
    build_project_browser_png(
        t, "siaga-raw.png", "siaga-card.png",
        "siaga-web.vercel.app", "SIAGA", "1ST · SEFEST 2026",
        ["React", "Vite", "Three.js", "Mapbox"], "warm", veil_rgba=siaga_veil
    )
    build_project_browser_png(
        t, "nusantara-raw.png", "nusantara-card.png",
        "nusantaraya.vercel.app", "NUSANTARAYA", "LIVE PROTOTYPE",
        ["Next.js", "TS", "D3 Geo", "TopoJSON"], "secondary", veil_rgba=nusa_veil
    )

    build_koshub_card(t)
    build_kelana_card(t)
    build_tech_arsenal(t)
    build_telemetry_deck(t)
    build_exploring_radar(t)
    build_achievements(t)
    build_connect_button(t, "btn-github.svg",    "GitHub",      "@heyimflh",         "github",   "accent")
    build_connect_button(t, "btn-linkedin.svg",  "LinkedIn",    "muhammad-fakhri",   "link",     "secondary")
    build_connect_button(t, "btn-siaga.svg",     "SIAGA Demo",  "siaga-web.vercel",  "globe",    "warm")
    build_connect_button(t, "btn-nusantara.svg", "NUSANTARAYA", "Live Prototype",    "compass",  "accent")
    build_footer(t)
    build_ambience_gif(t)


if __name__ == "__main__":
    generate_theme("dark")
    generate_theme("light")
    print("\nAll Retro Pixel OS / Lo-Fi Developer Studio dual-theme assets generated cleanly!")
