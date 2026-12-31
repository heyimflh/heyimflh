#!/usr/bin/env python3
"""
Retro Pixel OS / Developer Studio — Dual-Theme Bento Asset Generator
Repository: heyimflh (Muhammad Fakhri Abdullah)

Generates ALL local visual assets for BOTH themes:
  - Dark Mode ("Midnight Vinyl") -> ./assets/
  - Light Mode ("Daydream Desk") -> ./assets/light/

Canonical outer width: 900px Tiled Desktop Bento OS Grid.
Zero pure #FFFFFF or #000000 card backgrounds or outlines.
Zero external font fetches — crisp 5x7 SVG <path> bitmap text + explicit
integer pixel-art sprites with 3-tone cel shading and crisp ink outlines.

Usage:
    python scripts/generate_assets.py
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
SCRATCH_DIR = Path(
    r"C:\Users\mufal\.gemini\antigravity\brain\b86ea03c-9563-4600-adc5-cbe08fa19e01\scratch"
)

FONT_MONO = "'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"

# =============================================================================
# 1. DUAL-THEME PALETTE TOKENS (Neither pure #FFFFFF nor pure #000000!)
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
        "scene_cloud": "#EEF2F7",
        "scene_wall": "#7A99A9",
        "scene_wall_hi": "#8DAAC0",
        "curtain": "#8E7CC3",
        "curtain_sh": "#6E5FA0",
        "curtain_hi": "#B1A3DC",
        "desk": "#C5A289",
        "desk_hi": "#DEC0A9",
        "desk_sh": "#A6836B",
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
        "secondary_hi": "#A0C49E",
        "secondary_sh": "#5E7F5D",
        "warm": "#F2CFA0",
        "warm_hi": "#F7E2C4",
        "warm_sh": "#CFA572",
        "pot": "#D68D73",
        "pot_hi": "#E8AA93",
        "pot_sh": "#B06850",
        "cat_fur": "#F2E6D8",
        "cat_sh": "#D4C2AE",
        "cat_ear": "#E5A89C",
        "roof": "#B86E5C",
        "roof_hi": "#D48B79",
        "roof_sh": "#8F4F40",
        "wall_stucco": "#EFE6D8",
        "wall_sh": "#D3C6B2",
        "win_glow": "#F7D99E",
        "win_hi": "#FBF0D4",
        "sea_deep": "#56748B",
        "sea_mid": "#6E92A8",
        "text": "#243447",
        "muted": "#4E647D",
        "vinyl": "#2C3344",
        "vinyl_groove": "#404A60",
        "vinyl_hi": "#647290",
        "mug": "#F0E8DA",
        "mug_sh": "#CEC2AF",
        "coffee": "#594138",
        "pill_bg": "#DFD7C6",
        "pill_text": "#243447",
        "bar_bg": "#B8C9DE",
        "out_dir": str(LIGHT_DIR),
        "dither_ramp": "#243447,#3A4F6B,#6B8C9E,#8E7CC3,#C8D8F0,#EAE3D5",
        "btn_on_accent": "#F4EDE4",
        "btn_on_sec": "#243447",
        "btn_on_warm": "#243447",
    },
    "dark": {
        "name": "Midnight Vinyl",
        "frame": "#2D324A",
        "bevel_hi": "#484E70",
        "bevel_sh": "#1E2233",
        "ink": "#161926",
        "scene": "#232840",
        "scene_alt": "#1C2034",
        "scene_sky": "#1D2442",
        "scene_sky2": "#2D365C",
        "scene_cloud": "#48517D",
        "scene_wall": "#29304C",
        "scene_wall_hi": "#363F60",
        "curtain": "#5E5485",
        "curtain_sh": "#403861",
        "curtain_hi": "#7F73AD",
        "desk": "#5C4B5E",
        "desk_hi": "#766278",
        "desk_sh": "#433545",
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
        "secondary_hi": "#AED3BE",
        "secondary_sh": "#648E77",
        "warm": "#F0B9A8",
        "warm_hi": "#F6D4C9",
        "warm_sh": "#C78E7C",
        "pot": "#C87D6A",
        "pot_hi": "#DE9A88",
        "pot_sh": "#9E5C4B",
        "cat_fur": "#E2D7E5",
        "cat_sh": "#B6A7BD",
        "cat_ear": "#E8A9A3",
        "roof": "#7A5268",
        "roof_hi": "#9C6E86",
        "roof_sh": "#58394B",
        "wall_stucco": "#554F6B",
        "wall_sh": "#3F3A52",
        "win_glow": "#F4CA92",
        "win_hi": "#FBE3BF",
        "sea_deep": "#232B47",
        "sea_mid": "#344163",
        "text": "#E8E1D9",
        "muted": "#A7A2BA",
        "vinyl": "#191C2B",
        "vinyl_groove": "#2D334D",
        "vinyl_hi": "#535E85",
        "mug": "#E8DFD5",
        "mug_sh": "#BEB3A7",
        "coffee": "#3D2B2F",
        "pill_bg": "#2B283D",
        "pill_text": "#E8E1D9",
        "bar_bg": "#1E2233",
        "out_dir": str(ASSETS_DIR),
        "dither_ramp": "#161926,#2D324A,#484E70,#8BB59E,#A89CE8,#E8E1D9",
        "btn_on_accent": "#161926",
        "btn_on_sec": "#161926",
        "btn_on_warm": "#161926",
    },
}


# =============================================================================
# 2. DETERMINISTIC 5x7 PIXEL BITMAP FONT -> MERGED SVG <path>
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
    "&": [".##..", "#..#.", ".##..", "#.#.#", "#..#.", "#..#.", ".##.#"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    "·": [".....", ".....", ".....", "..#..", ".....", ".....", "....."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def pixel_text_width(text: str, scale: int = 2, gap: int = 1) -> int:
    if not text:
        return 0
    w = 0
    for i, ch in enumerate(text):
        gw = 3 if ch in ".,:'!|·" else (4 if ch in "ijl1" else 5)
        w += gw * scale
        if i < len(text) - 1:
            w += gap * scale
    return w


def pixel_text_path(
    text: str, x: float, y: float, scale: int = 2, gap: int = 1,
    fill: str = "#243447", align: str = "left",
    shadow: str | None = None, shadow_off: int = 2,
) -> str:
    total_w = pixel_text_width(text, scale, gap)
    cur_x = x
    if align == "center":
        cur_x = x - total_w / 2
    elif align == "right":
        cur_x = x - total_w
    cur_x, cur_y = round(cur_x), round(y)
    parts: list[str] = []
    cx = cur_x
    for ch in text:
        glyph = PIXFONT.get(ch) or PIXFONT.get(ch.upper()) or PIXFONT[" "]
        gw = 3 if ch in ".,:'!|·" else (4 if ch in "ijl1" else 5)
        col_off = 1 if ch in ".,:'!|·" else 0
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
# 3. CRISP MULTI-TONE PIXEL SPRITE ENGINE
# =============================================================================
def draw_sprite(grid: list[str], palette: dict[str, str], x: float, y: float, scale: int = 2) -> str:
    """Render an explicit multi-tone pixel-art sprite as merged per-color SVG <path>s."""
    buckets: dict[str, list[str]] = {}
    for ry, row in enumerate(grid):
        rx = 0
        n = len(row)
        while rx < n:
            ch = row[rx]
            if ch in palette and ch != ".":
                s = rx
                while rx < n and row[rx] == ch:
                    rx += 1
                col = palette[ch]
                buckets.setdefault(col, []).append(
                    f"M{x + s * scale},{y + ry * scale}h{(rx - s) * scale}v{scale}h-{(rx - s) * scale}Z"
                )
            else:
                rx += 1
    return "".join(
        f'<path d="{"".join(cmds)}" fill="{col}" shape-rendering="crispEdges"/>'
        for col, cmds in buckets.items()
    )


def star4_pixel(cx: int, cy: int, s: int, fill: str, glow: str | None = None) -> str:
    mat = [
        "..#..",
        "..#..",
        "#####",
        "..#..",
        "..#..",
    ]
    out = draw_sprite(mat, {"#": fill}, cx - 2 * s, cy - 2 * s, s)
    if glow:
        out = f'<rect x="{cx-s}" y="{cy-s}" width="{s*3}" height="{s*3}" fill="{glow}" opacity="0.45" shape-rendering="crispEdges"/>' + out
    return out


def star5_pixel(cx: int, cy: int, s: int, fill: str, outline: str) -> str:
    mat = [
        "...O...",
        "..OFO..",
        "OOOFOOO",
        "OFFFFFO",
        ".OFOFO.",
        ".OF.FO.",
        ".O...O.",
    ]
    return draw_sprite(mat, {"O": outline, "F": fill}, cx - 3 * s, cy - 3 * s, s)


# 12x12 Outlined Pixel Icons (Nav Tabs, Title Bars & Connect Buttons)
ICONS_12: dict[str, list[str]] = {
    "person": [
        "....OOOO....",
        "...OAAAAO...",
        "...OAFFAO...",
        "...OAAAAO...",
        "....OOOO....",
        "..OOSSSSOO..",
        ".OSSSSSSSSO.",
        ".OSSAAAASSO.",
        ".OSSSSSSSSO.",
        "..OOOOOOOO..",
    ],
    "folder": [
        ".OOOO.......",
        "OAAAAOO.....",
        "OAAAAAAOOOO.",
        "OAAAAAAAAAAO",
        "OAAFFFFFFAAO",
        "OAAFFFFFFAAO",
        "OAAFFFFFFAAO",
        "OAAAAAAAAAAO",
        ".OOOOOOOOOO.",
    ],
    "code": [
        "...OOOOOO...",
        "..OAAAAAAO..",
        ".OA.A..A.AO.",
        "OA.A.AA.A.AO",
        "OA.A.AA.A.AO",
        ".OA.A..A.AO.",
        "..OAAAAAAO..",
        "...OOOOOO...",
    ],
    "chart": [
        ".O..........",
        ".O......OOO.",
        ".O..OOO.OFO.",
        ".O..OFO.OFO.",
        ".O.OOFO.OFO.",
        ".OOAFOO.OFO.",
        ".OAAFOAAOFO.",
        ".OOOOOOOOOO.",
    ],
    "trophy": [
        "..OOOOOOOO..",
        "OOAFFFFFFAOO",
        "O.OAFFFFAO.O",
        ".OOAFFFFAOO.",
        "...OAFFAO...",
        "....OAAO....",
        "...OAAAAO...",
        "..OOOOOOOO..",
    ],
    "link": [
        "....OOOOO...",
        "...OAAAAAO..",
        "..OA.OOO.AO.",
        ".OA.O...O.AO",
        ".O.O.OOO.O.O",
        ".O.O..O..O.O",
        "..O..O.O..O.",
        "...OOOOOOO..",
    ],
    "github": [
        "...OOOOOO...",
        "..OAAAAAAO..",
        ".OAFFAAFFAO.",
        ".OAAAAAAAAO.",
        ".OA.AAAA.AO.",
        "..OA.AA.AO..",
        "..OAA..AAO..",
        "...OOOOOO...",
    ],
    "globe": [
        "...OOOOOO...",
        "..OAAFFAAO..",
        ".OAFFAAFFAO.",
        ".OAAAAAAAAO.",
        ".OAFFAAFFAO.",
        ".OAAFFFFAAO.",
        "..OAAAAAAO..",
        "...OOOOOO...",
    ],
    "compass": [
        "...OOOOOO...",
        "..OAAAAAAO..",
        ".OA..AAFFAO.",
        ".OA.AFAA.AO.",
        ".OA.AAFA.AO.",
        ".OAFFAA..AO.",
        "..OAAAAAAO..",
        "...OOOOOO...",
    ],
    "mail": [
        ".OOOOOOOOOO.",
        "OAAFFFFFFAAO",
        "OAFAAFFAAFAO",
        "OAFFAAAAFFAO",
        "OAFFFFFFFFAO",
        "OAFFFFFFFFAO",
        "OAAAAAAAAAAO",
        ".OOOOOOOOOO.",
    ],
    "gear": [
        "....OOOO....",
        "..OOAAAAOO..",
        "..OAFAAFAO..",
        ".OAAO..OAAO.",
        ".OAAO..OAAO.",
        "..OAFAAFAO..",
        "..OOAAAAOO..",
        "....OOOO....",
    ],
    "prev": [
        ".OO...OO.",
        ".OA..OAO.",
        ".OA.OAAO.",
        ".OAOAAAO.",
        ".OA.OAAO.",
        ".OA..OAO.",
        ".OO...OO.",
    ],
    "play": [
        ".OO......",
        ".OAO.....",
        ".OAAO....",
        ".OAAAO...",
        ".OAAO....",
        ".OAO.....",
        ".OO......",
    ],
    "next": [
        ".OO...OO.",
        ".OAO..AO.",
        ".OAAO.AO.",
        ".OAAAOAO.",
        ".OAAO.AO.",
        ".OAO..AO.",
        ".OO...OO.",
    ],
}

# 16x16 Crisp Outlined Pixel Sprites for exploring.log (scaled 2x = 32x32)
SPRITES_16: dict[str, list[str]] = {
    # Cute rounded robot face with bright eyes & sparkle antenna
    "ai": [
        ".......OO.......",
        "......OAAO......",
        ".......OO.......",
        "...OOOOOOOOOO...",
        "..OBBBBBBBBBBO..",
        ".OBHBBBBBBBBBSO.",
        ".OBBCCCCCCCCBBO.",
        ".OBCKEECCEEKCBO.",
        ".OBCEEECCEEECBO.",
        ".OBBCCCCCCCCBBO.",
        "OOBBMMBBBBMMBBOO",
        "OOBBBBBBBBBBBBOO",
        ".OBSSSSSSSSSSBO.",
        "..OOOOOOOOOOOO..",
        "....OOB..BOO....",
        "....OO....OO....",
    ],
    # Microcontroller chip with pins + glowing wireless signal waves
    "iot": [
        "....OOOOOOOO....",
        "...O..OOOO..O...",
        "..O..O.AA.O..O..",
        "......OAAO......",
        "....OO.OO.OO....",
        "..O.OOOOOOOO.O..",
        ".OOOBBBBBBBBOOO.",
        "..OBHBBBBBBBSO..",
        ".OOBBCCCCCCBBO..",
        "..OBBCOAAOCBBO..",
        ".OOBBCCCCCCBBO..",
        "..OBSSSSSSSSBO..",
        ".OOOBBBBBBBBOOO.",
        "..O.OOOOOOOO.O..",
        "....O.O..O.O....",
        "................",
    ],
    # Chunky pixel padlock / security shield with crisp glint
    "sec": [
        ".....OOOOOO.....",
        "....OBBBBBBO....",
        "...OBHO..OBBO...",
        "...OBO....OBO...",
        "...OBO....OBO...",
        "..OOOOOOOOOOOO..",
        ".OAAAAAAAAAAAAO.",
        ".OAHAAAAAAAAASO.",
        ".OAAAAOOOOAAAAO.",
        ".OAAAOOEEOOAAAO.",
        ".OAAAAOEEOAAAAO.",
        ".OAAAAOEEOAAAAO.",
        ".OAAAAOOOOAAAAO.",
        ".OAAASSSSSSSSAO.",
        "..OOOOOOOOOOOO..",
        "................",
    ],
    # Crisp mechanical gear cog with bright center ring
    "swe": [
        "......OOOO......",
        "......OAAO......",
        "..OO.OAAAAO.OO..",
        ".OAAOAAAAAAOAAO.",
        "..OAAAHHHHAAAO..",
        "..OAAOCCCCOAAO..",
        "OOAAOC.OO.COAAOO",
        "OAAAOC.OO.COAAAO",
        "OOAAOC.OO.COAAOO",
        "..OAAOCCCCOAAO..",
        "..OAASSSSSSAAO..",
        ".OAAOAAAAAAOAAO.",
        "..OO.OAAAAO.OO..",
        "......OAAO......",
        "......OOOO......",
        "................",
    ],
    # Mini coordinate grid with bright stepped wave curve
    "num": [
        ".OOOOOOOOOOOOOO.",
        "OCCCCCCCCCCCCCCO",
        "OC.C.C.CC.C.C.CO",
        "OC.C.C.WW.C.C.CO",
        "OC.C.WWWWWW.C.CO",
        "OC.C.W.CC.W.C.CO",
        "OC.WWW.CC.W.C.CO",
        "OC.W.C.CC.WW.WCO",
        "OCWC.C.CC.CWWWCO",
        "OC.C.C.CC.C.C.CO",
        "OCBBBBBBBBBBBBCO",
        "OC.C.C.CC.C.C.CO",
        "OCAAAAAAAAAAAAAO",
        "OCCCCCCCCCCCCCCO",
        ".OOOOOOOOOOOOOO.",
        "................",
    ],
}

# 20x20 Crisp Outlined Achievement Sprites (scaled 2x = 40x40)
SPRITE_TROPHY_20 = [
    "....OOOOOOOOOOOO....",
    "..OOAFFFFFFFFFFAOO..",
    ".OAAOFFFFHHFFFFOAAO.",
    ".OAO.OFFFFFFFFO.OAO.",
    ".OAO.OFFFFFFFFO.OAO.",
    ".OAO.OFFFSSFFFO.OAO.",
    "..OO.OFFFFFFFFO.OO..",
    "...OO.OFFFFFFO.OO...",
    "......OOFFFFOO......",
    ".......OAAAAO.......",
    ".......OAHAAO.......",
    ".......OAAAAO.......",
    "......OOSSSSOO......",
    ".....OAAAAAAAAO.....",
    "....OAHHHHHHHHAO....",
    "....OSSSSSSSSSSO....",
    "....OOOOOOOOOOOO....",
    "....................",
]

SPRITE_MEDAL_20 = [
    "....OOOOOOOOOOOO....",
    "...OBBBBBBBBBBBBO...",
    "..OBHBBBBBBBBBBHBO..",
    ".OBBBOOOOOOOOOOBBBO.",
    ".OBBOFFFFFFFFFOBBBO.",
    ".OBBOFFAAHHAAFFOBBO.",
    ".OBBOFAAFFFFAAFOBBO.",
    ".OBBOFAFWWWWFAFOBBO.",
    ".OBBOFAAFFFFAAFOBBO.",
    ".OBBOFFAAHHAAFFOBBO.",
    ".OBBOFFFFFFFFFOBBBO.",
    "..OBBOOOOOOOOOOBBO..",
    "...OBSSSSSSSSSSBO...",
    "....OO.OAAO.OO.OO...",
    "......OAAAOAOO......",
    ".....OAAO..OAAO.....",
    ".....OOO....OOO.....",
    "....................",
]


# =============================================================================
# 4. GEOMETRY & RETRO CHROME PRIMITIVES
# =============================================================================
def chamfer_rect(x: int, y: int, w: int, h: int, c: int = 3, fill: str = "none") -> str:
    d = (
        f"M{x+c},{y} H{x+w-c} V{y+c} H{x+w} V{y+h-c} H{x+w-c} V{y+h} "
        f"H{x+c} V{y+h-c} H{x} V{y+c} H{x+c} Z"
    )
    return f'<path d="{d}" fill="{fill}" shape-rendering="crispEdges"/>'


def beveled_box(
    x: int, y: int, w: int, h: int, fill: str, hi: str, sh: str,
    ink: str | None = None, bevel: int = 2,
) -> str:
    parts = []
    if ink:
        parts.append(chamfer_rect(x, y, w, h, c=2, fill=ink))
        x += 2
        y += 2
        w -= 4
        h -= 4
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" shape-rendering="crispEdges"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{bevel}" fill="{hi}" shape-rendering="crispEdges"/>')
    parts.append(f'<rect x="{x}" y="{y}" width="{bevel}" height="{h}" fill="{hi}" shape-rendering="crispEdges"/>')
    parts.append(f'<rect x="{x}" y="{y+h-bevel}" width="{w}" height="{bevel}" fill="{sh}" shape-rendering="crispEdges"/>')
    parts.append(f'<rect x="{x+w-bevel}" y="{y}" width="{bevel}" height="{h}" fill="{sh}" shape-rendering="crispEdges"/>')
    return "".join(parts)


def retro_window_at(
    x: int, y: int, w: int, h: int, t: dict[str, str], title: str,
    title_icon: str | None = None, title_h: int = 28,
    right_tag: str | None = None, show_controls: bool = True,
    body_fill: str | None = None, drop_shadow: bool = True,
    right_dot_color: str | None = None,
) -> tuple[str, tuple[int, int, int, int]]:
    """Draw a Retro Pixel OS window at (x, y) with size (w, h). Returns (svg, (ix, iy, iw, ih))."""
    pad_out = 3 if drop_shadow else 0
    ww, wh = w - pad_out, h - pad_out
    s = []
    if drop_shadow:
        s.append(chamfer_rect(x + 3, y + 3, ww, wh, c=3, fill=t["ink"]))
    s.append(chamfer_rect(x, y, ww, wh, c=3, fill=t["ink"]))
    s.append(chamfer_rect(x + 2, y + 2, ww - 4, wh - 4, c=2, fill=t["frame"]))
    # Outer frame bevel highlight & shadow
    s.append(f'<rect x="{x+4}" y="{y+2}" width="{ww-8}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{x+2}" y="{y+4}" width="2" height="{wh-8}" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{x+4}" y="{y+wh-4}" width="{ww-8}" height="2" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{x+ww-4}" y="{y+4}" width="2" height="{wh-8}" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    # Title bar separator
    tb_y = y + 4 + title_h
    s.append(f'<rect x="{x+6}" y="{tb_y}" width="{ww-12}" height="2" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
    s.append(f'<rect x="{x+6}" y="{tb_y+2}" width="{ww-12}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')
    # Title icon + crisp text
    tx = x + 12
    mid_y = y + 4 + title_h // 2
    if title_icon and title_icon in ICONS_12:
        ic_h = len(ICONS_12[title_icon]) * 2
        s.append(draw_sprite(
            ICONS_12[title_icon],
            {"O": t["ink"], "A": t["accent"], "F": t["warm"], "S": t["secondary"]},
            tx, mid_y - ic_h // 2, scale=2,
        ))
        tx += len(ICONS_12[title_icon][0]) * 2 + 6
    s.append(f'<text x="{tx}" y="{mid_y+4}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.02em" fill="{t["text"]}">{esc(title)}</text>')
    # Controls on right
    ctrl_end = x + ww - 10
    if show_controls:
        cy = y + 4 + (title_h - 18) // 2
        bx = ctrl_end - 18
        # Close x
        s.append(beveled_box(bx, cy, 18, 18, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
        s.append(f'<path d="M{bx+5},{cy+5}h2v2h2v-2h2v2h-2v2h2v2h-2v-2h-2v2h-2v-2h2v-2h-2Z" fill="{t["text"]}" shape-rendering="crispEdges"/>')
        bx -= 21
        # Max []
        s.append(beveled_box(bx, cy, 18, 18, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
        s.append(f'<rect x="{bx+5}" y="{cy+5}" width="8" height="8" fill="none" stroke="{t["text"]}" stroke-width="2" shape-rendering="crispEdges"/>')
        bx -= 21
        # Min _
        s.append(beveled_box(bx, cy, 18, 18, t["frame"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
        s.append(f'<rect x="{bx+5}" y="{cy+11}" width="8" height="2" fill="{t["text"]}" shape-rendering="crispEdges"/>')
        ctrl_end = bx - 8
    if right_tag:
        s.append(f'<text x="{ctrl_end}" y="{mid_y+4}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.04em" fill="{t["muted"]}">{esc(right_tag)}</text>')
        if right_dot_color:
            dot_x = ctrl_end - len(right_tag) * 6.8 - 14
            s.append(
                f'<rect x="{dot_x:.0f}" y="{mid_y-3}" width="6" height="6" fill="{right_dot_color}" stroke="{t["ink"]}" stroke-width="1" shape-rendering="crispEdges">'
                f'<animate attributeName="opacity" values="1;0.3;1" dur="2.1s" repeatCount="indefinite"/></rect>'
            )
    # Recessed interior content box
    ix, iy = x + 8, tb_y + 7
    iw, ih = ww - 16, wh - (tb_y - y + 7) - 8
    if body_fill != "NONE":
        bf = body_fill or t["surface"]
        s.append(f'<rect x="{ix-2}" y="{iy-2}" width="{iw+4}" height="{ih+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>')
        s.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="{bf}" shape-rendering="crispEdges"/>')
    return "".join(s), (ix, iy, iw, ih)


def checker_pattern_def(pid: str, c1: str, c2: str, size: int = 4) -> str:
    return (
        f'<pattern id="{pid}" width="{size*2}" height="{size*2}" patternUnits="userSpaceOnUse">'
        f'<rect width="{size*2}" height="{size*2}" fill="{c1}"/>'
        f'<rect width="{size}" height="{size}" fill="{c2}"/>'
        f'<rect x="{size}" y="{size}" width="{size}" height="{size}" fill="{c2}"/>'
        f'</pattern>'
    )


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def save_svg(rel_path: str, content: str) -> None:
    full = Path(rel_path)
    full.parent.mkdir(parents=True, exist_ok=True)
    xml = content.strip() + "\n"
    ET.fromstring(xml.encode("utf-8"))
    full.write_text(xml, encoding="utf-8", newline="\n")
    print(f"  OK {full.relative_to(REPO_ROOT).as_posix():44s} {len(xml.encode('utf-8'))/1024:5.1f} KB")


# =============================================================================
# 5. HERO WORKSPACE WINDOW (900x280 — 58% Left / 42% Right Upgraded Scene!)
# =============================================================================
def build_hero_scene(t: dict[str, str], sx: int, sy: int, sw: int, sh: int) -> str:
    """High-contrast cozy developer desk scene with explicit crisp pixel sprites."""
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    sc = [
        f'<rect x="{sx-2}" y="{sy-2}" width="{sw+4}" height="{sh+4}" fill="{o}" shape-rendering="crispEdges"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{t["scene_wall"]}" shape-rendering="crispEdges"/>',
    ]
    # Subtle horizontal wainscoting panel stripe along wall
    for wx in range(sx, sx + sw, 20):
        sc.append(f'<rect x="{wx}" y="{sy}" width="2" height="{sh-56}" fill="{t["scene_wall_hi"]}" opacity="0.26" shape-rendering="crispEdges"/>')

    # --- 4-pane window with cute pleated curtain drapes (upper-left of scene) ---
    wx0, wy0, ww0, wh0 = sx + 22, sy + 12, 168, 102
    sc.append(beveled_box(wx0, wy0, ww0, wh0, t["scene_sky"], t["bevel_hi"], t["bevel_sh"], o, 2))
    sc.append(f'<rect x="{wx0+6}" y="{wy0+6}" width="{ww0-12}" height="{wh0-12}" fill="url(#chkSkyHero)" shape-rendering="crispEdges"/>')
    if is_dark:
        # Plump glowing crescent moon
        moon = [
            "...YYY..",
            "..YYYY..",
            ".YYYO...",
            ".YYY....",
            ".YYY....",
            ".YYYO...",
            "..YYYY..",
            "...YYY..",
        ]
        sc.append(draw_sprite(moon, {"Y": t["warm_hi"], "O": t["warm"]}, wx0 + 118, wy0 + 16, scale=4))
        # Distant dark pine treeline silhouette
        sc.append(f'<rect x="{wx0+6}" y="{wy0+wh0-22}" width="{ww0-12}" height="16" fill="{t["scene_alt"]}" shape-rendering="crispEdges"/>')
        for tx, th in [(24, 18), (52, 26), (92, 16), (132, 22)]:
            sc.append(f'<rect x="{wx0+tx}" y="{wy0+wh0-22-th+8}" width="18" height="{th}" fill="{t["scene_alt"]}" shape-rendering="crispEdges"/>')
            sc.append(f'<rect x="{wx0+tx+4}" y="{wy0+wh0-22-th+2}" width="10" height="8" fill="{t["scene_alt"]}" shape-rendering="crispEdges"/>')
        # Twinkling 4-point pixel stars
        for stx, sty, dur, dly in [(32, 24, 2.4, 0.0), (66, 34, 3.0, 0.8), (88, 18, 2.2, 1.3), (46, 56, 2.8, 0.4)]:
            sc.append(
                f'<g><animate attributeName="opacity" values="0.35;1;0.35" dur="{dur}s" begin="{dly}s" repeatCount="indefinite"/>'
                f'{star4_pixel(wx0 + stx, wy0 + sty, 2, t["popover_text"])}</g>'
            )
    else:
        # Soft bright morning sun + 2 fluffy rounded pixel clouds
        sun = [
            "..HHH..",
            ".HWWWH.",
            "HWWWWWH",
            "HWWWWWH",
            "HWWWWWH",
            ".HWWWH.",
            "..HHH..",
        ]
        sc.append(draw_sprite(sun, {"W": t["warm_hi"], "H": t["warm"]}, wx0 + 116, wy0 + 14, scale=4))
        cloud = [
            "...CCCCC...",
            ".CCCCCCCC..",
            "CCCCCCCCCCC",
            "SSSSSSSSSSS",
        ]
        sc.append(
            f'<g>{draw_sprite(cloud, {"C": t["scene_cloud"], "S": t["scene_sky2"]}, wx0 + 18, wy0 + 22, scale=3)}'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;18,0;0,0" dur="14s" repeatCount="indefinite"/></g>'
        )
        sc.append(
            f'<g>{draw_sprite(cloud, {"C": t["scene_cloud"], "S": t["scene_sky2"]}, wx0 + 74, wy0 + 50, scale=3)}'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;-16,0;0,0" dur="16s" repeatCount="indefinite"/></g>'
        )
        # Soft morning distant hill silhouette
        sc.append(f'<rect x="{wx0+6}" y="{wy0+wh0-22}" width="{ww0-12}" height="16" fill="{t["secondary_sh"]}" opacity="0.7" shape-rendering="crispEdges"/>')
        sc.append(f'<rect x="{wx0+22}" y="{wy0+wh0-30}" width="54" height="10" fill="{t["secondary"]}" opacity="0.7" shape-rendering="crispEdges"/>')

    # Window cross mullions
    sc.append(f'<rect x="{wx0+ww0//2-3}" y="{wy0+5}" width="6" height="{wh0-10}" fill="{o}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+ww0//2-1}" y="{wy0+5}" width="2" height="{wh0-10}" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+5}" y="{wy0+wh0//2-3}" width="{ww0-10}" height="6" fill="{o}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0+5}" y="{wy0+wh0//2-1}" width="{ww0-10}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>')

    # Pleated curtain drapes left & right + rod
    sc.append(f'<rect x="{wx0-12}" y="{wy0-4}" width="{ww0+24}" height="6" fill="{o}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{wx0-10}" y="{wy0-2}" width="{ww0+20}" height="2" fill="{t["warm"]}" shape-rendering="crispEdges"/>')
    for cx_d, flip in [(wx0 - 10, False), (wx0 + ww0 - 14, True)]:
        sc.append(f'<rect x="{cx_d-2}" y="{wy0+2}" width="28" height="{wh0+4}" fill="{o}" shape-rendering="crispEdges"/>')
        sc.append(f'<rect x="{cx_d}" y="{wy0+2}" width="24" height="{wh0+2}" fill="{t["curtain"]}" shape-rendering="crispEdges"/>')
        sc.append(f'<rect x="{cx_d+(16 if flip else 4)}" y="{wy0+2}" width="4" height="{wh0+2}" fill="{t["curtain_hi"]}" shape-rendering="crispEdges"/>')
        sc.append(f'<rect x="{cx_d+(4 if flip else 16)}" y="{wy0+2}" width="4" height="{wh0+2}" fill="{t["curtain_sh"]}" shape-rendering="crispEdges"/>')

    # Window sill ledge
    sc.append(beveled_box(wx0 - 10, wy0 + wh0 - 2, ww0 + 20, 10, t["frame"], t["bevel_hi"], t["bevel_sh"], o, 1))

    # Mini wall shelf on upper-right with books + sparkle
    shx, shy = sx + 224, sy + 20
    sc.append(beveled_box(shx, shy + 32, 104, 10, t["desk"], t["desk_hi"], t["desk_sh"], o, 1))
    for bx_o, bh_o, col_k in [(8, 28, "accent"), (22, 22, "secondary"), (36, 30, "warm")]:
        sc.append(beveled_box(shx + bx_o, shy + 34 - bh_o, 13, bh_o, t[col_k], t[f"{col_k}_hi"], t[f"{col_k}_sh"], o, 1))
    sc.append(star4_pixel(shx + 76, shy + 16, 2, t["warm"]))

    # --- Warm grounded wooden desk surface ---
    dy = sy + sh - 58
    sc.append(f'<rect x="{sx}" y="{dy}" width="{sw}" height="58" fill="{t["desk"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{sx}" y="{dy}" width="{sw}" height="4" fill="{o}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{sx}" y="{dy+4}" width="{sw}" height="4" fill="{t["desk_hi"]}" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{sx}" y="{sy+sh-14}" width="{sw}" height="14" fill="{t["desk_sh"]}" shape-rendering="crispEdges"/>')

    # --- Cute sleepy curled-up pixel cat on desk/window ledge left! ---
    cat = [
        "..OO...OO...",
        ".OFFO.OFFO..",
        ".OEFEOEFEO..",
        "OOFFFFFFFOO.",
        "OFKFFFFFKFO.",
        "OFFFSFFFSFOO",
        "OFFFFFFFFFFO",
        "OSSSSSSFFSSO",
        ".OOOOOOOOOO.",
    ]
    sc.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-2;0,0" dur="3.6s" repeatCount="indefinite"/>'
        f'{draw_sprite(cat, {"O": o, "F": t["cat_fur"], "S": t["cat_sh"], "E": t["cat_ear"], "K": o}, sx + 22, dy - 18, scale=3)}</g>'
    )

    # --- Hero Vinyl Turntable (crisp 3/4 view, center of desk!) ---
    tx0, ty0 = sx + 88, dy - 38
    # Ground shadow under deck
    sc.append(f'<rect x="{tx0+6}" y="{ty0+62}" width="150" height="8" fill="{t["desk_sh"]}" shape-rendering="crispEdges"/>')
    # Acrylic dust-cover lid (raised back angle with bright edge glints)
    sc.append(f'<rect x="{tx0+4}" y="{ty0-14}" width="144" height="3" fill="{t["bevel_hi"]}" opacity="0.72" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{tx0+4}" y="{ty0-14}" width="3" height="24" fill="{t["bevel_hi"]}" opacity="0.52" shape-rendering="crispEdges"/>')
    sc.append(f'<rect x="{tx0+145}" y="{ty0-14}" width="3" height="24" fill="{t["bevel_hi"]}" opacity="0.52" shape-rendering="crispEdges"/>')
    # Deck chassis
    sc.append(beveled_box(tx0, ty0 + 8, 152, 58, t["frame"], t["bevel_hi"], t["bevel_sh"], o, 2))
    # Speaker vent bars & glowing power LED
    for vx in range(tx0 + 12, tx0 + 38, 6):
        sc.append(f'<rect x="{vx}" y="{ty0+46}" width="3" height="10" fill="{o}" shape-rendering="crispEdges"/>')
    sc.append(
        f'<rect x="{tx0+128}" y="{ty0+48}" width="10" height="8" fill="{t["secondary"]}" stroke="{o}" stroke-width="2" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.55;1" dur="2.4s" repeatCount="indefinite"/></rect>'
    )
    # Spinning vinyl record platter
    rcx, rcy = tx0 + 62, ty0 + 33
    sc.append(f'<circle cx="{rcx}" cy="{rcy}" r="26" fill="{t["vinyl"]}" stroke="{o}" stroke-width="2"/>')
    sc.append(f'<circle cx="{rcx}" cy="{rcy}" r="21" fill="none" stroke="{t["vinyl_groove"]}" stroke-width="2"/>')
    sc.append(f'<circle cx="{rcx}" cy="{rcy}" r="15" fill="none" stroke="{t["vinyl_groove"]}" stroke-width="1.5"/>')
    sc.append(
        f'<g><animateTransform attributeName="transform" type="rotate" from="0 {rcx} {rcy}" to="360 {rcx} {rcy}" dur="5.5s" repeatCount="indefinite"/>'
        f'<rect x="{rcx-20}" y="{rcy-2}" width="9" height="3" fill="{t["vinyl_hi"]}" shape-rendering="crispEdges"/>'
        f'<rect x="{rcx+11}" y="{rcy-2}" width="9" height="3" fill="{t["vinyl_hi"]}" shape-rendering="crispEdges"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="9" fill="{t["warm"]}" stroke="{o}" stroke-width="2"/>'
        f'<rect x="{rcx-5}" y="{rcy-1}" width="3" height="2" fill="{t["accent"]}" shape-rendering="crispEdges"/>'
        f'<circle cx="{rcx}" cy="{rcy}" r="2.5" fill="{o}"/></g>'
    )
    # Tonearm + pivot base + glowing cartridge tip
    sc.append(beveled_box(tx0 + 114, ty0 + 14, 18, 18, t["bevel_hi"], t["surface_hi"], t["bevel_sh"], o, 1))
    sc.append(f'<line x1="{tx0+123}" y1="{ty0+23}" x2="{rcx+20}" y2="{rcy+10}" stroke="{o}" stroke-width="6" stroke-linecap="square"/>')
    sc.append(f'<line x1="{tx0+123}" y1="{ty0+23}" x2="{rcx+20}" y2="{rcy+10}" stroke="{t["bevel_hi"]}" stroke-width="3" stroke-linecap="square"/>')
    sc.append(f'<rect x="{rcx+15}" y="{rcy+6}" width="9" height="9" fill="{t["accent"]}" stroke="{o}" stroke-width="2" shape-rendering="crispEdges"/>')

    # Gentle rising pixel music note above turntable
    note = [
        "..OOOO",
        "..OAAO",
        "..O.AO",
        ".OO.AO",
        "OAO.OO",
        "OO.OAO",
        "...OO.",
    ]
    sc.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="0,6;0,-12" dur="3.4s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0" dur="3.4s" repeatCount="indefinite"/>'
        f'{draw_sprite(note, {"O": o, "A": t["warm"]}, tx0 + 96, ty0 - 24, scale=2)}</g>'
    )

    # --- Steaming ceramic mug (between turntable & plant) ---
    mug = [
        ".OOOOOOO...",
        "OMCCCCCMOO.",
        "OMMMMMMMO.O",
        "OMHMMMMMO.O",
        "OMMMMMMMOOO",
        "OMSSSMMMO..",
        ".OOOOOOO...",
    ]
    mx0, my0 = sx + 244, dy + 6
    sc.append(draw_sprite(mug, {"O": o, "M": t["mug"], "H": t["bevel_hi"], "S": t["mug_sh"], "C": t["coffee"]}, mx0, my0, scale=3))
    for dx_s, dly in [(6, 0.0), (14, 0.7)]:
        sc.append(
            f'<g shape-rendering="crispEdges">'
            f'<rect x="{mx0+dx_s}" y="{my0-8}" width="3" height="6" fill="{t["surface_hi"]}"/>'
            f'<rect x="{mx0+dx_s+3}" y="{my0-14}" width="3" height="6" fill="{t["surface_hi"]}"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0,3;0,-10" dur="2.2s" begin="{dly}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.9;0" dur="2.2s" begin="{dly}s" repeatCount="indefinite"/></g>'
        )

    # --- Terracotta potted leafy plant (far right, unmistakable 6-blade silhouette!) ---
    plant = [
        ".....OOO...OOO.....",
        "....OGHGO.OGHGO....",
        "...OGGLGO.OGLGGO...",
        ".OO.OGGGGOOGGGO.OO.",
        "OGHGO.OGGOOGGO.OGHO",
        "OGLGGO.OGOGGO.OGLGO",
        ".OGGGGO.OOOO.OGGGO.",
        "..OOGGGGOOOGGGGOO..",
        "....OOOGGOGGOOO....",
        "...OOOOOOOOOOOOO...",
        "..OTTHHHHHHHHHTTO..",
        "..OTTTTTTTTTTTTTO..",
        "...OSSSSSSSSSSSO...",
        "...OTTHTTTTTTTTO...",
        "...OTTTTTTTTTSTO...",
        "....OTTTTTTTSTO....",
        "....OOOOOOOOOOO....",
    ]
    plant_pal = {
        "O": o,
        "G": t["secondary"],
        "H": t["secondary_hi"],
        "L": t["secondary_sh"],
        "T": t["pot"],
        "S": t["pot_sh"],
    }
    # Give pot highlight a brighter terracotta rim
    plant_rim = plant_pal.copy()
    plant_rows_top = plant[:9]
    plant_rows_pot = plant[9:]
    sc.append(draw_sprite(plant_rows_top, plant_pal, sx + 280, dy - 38, scale=3))
    plant_rim["H"] = t["pot_hi"]
    sc.append(draw_sprite(plant_rows_pot, plant_rim, sx + 280, dy - 11, scale=3))
    return "".join(sc)


def build_hero(t: dict[str, str]) -> None:
    W, H = 900, 280
    is_dark = t["name"] == "Midnight Vinyl"
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "fakhri.workspace", title_icon="code", title_h=28,
        right_tag="online", show_controls=True, body_fill="NONE",
        right_dot_color=t["secondary"],
    )
    bar_h = 44
    main_h = ih - bar_h - 8
    left_w = 510  # ~58% left content / ~42% right scene!
    sx = ix + left_w + 8
    sw = iw - left_w - 8

    left = [
        f'<rect x="{ix-2}" y="{iy-2}" width="{left_w+4}" height="{main_h+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>',
        f'<rect x="{ix}" y="{iy}" width="{left_w}" height="{main_h}" fill="{t["surface"]}" shape-rendering="crispEdges"/>',
        f'<rect x="{ix}" y="{iy}" width="{left_w}" height="5" fill="{t["accent"]}" shape-rendering="crispEdges"/>',
    ]
    # Spacious display name on 2 crisp balanced lines!
    name_sh = t["warm_sh"] if not is_dark else t["popover"]
    left.append(pixel_text_path("Fakhri Abdullah", ix + 20, iy + 24, scale=4, gap=1, fill=t["text"], shadow=name_sh, shadow_off=2))
    # Clean role & university line
    left.append(f'<text x="{ix+20}" y="{iy+80}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["accent_sh"] if not is_dark else t["accent"]}">Informatics Student · Frontend Developer</text>')
    left.append(f'<text x="{ix+20}" y="{iy+100}" font-family="{FONT_SANS}" font-size="12.5" fill="{t["muted"]}">Digital Product Builder at Universitas Sebelas Maret (UNS).</text>')
    # Contrast tagline prompt bar
    left.append(beveled_box(ix + 20, iy + 114, 344, 30, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 2))
    left.append(pixel_text_path("> Build. Learn. Innovate.", ix + 32, iy + 122, scale=2, gap=1, fill=t["warm"]))
    left.append(
        f'<rect x="{ix+342}" y="{iy+121}" width="7" height="15" fill="{t["secondary"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>'
    )
    # 2 crisp compact badges (UNS Informatics · SEFEST '26 1st)
    b1_txt = "UNS Informatics"
    b2_txt = "SEFEST '26 1st"
    left.append(beveled_box(ix + 20, iy + 154, 152, 24, t["secondary"], t["secondary_hi"], t["secondary_sh"], t["ink"], 1))
    left.append(f'<text x="{ix+96}" y="{iy+170}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["btn_on_sec"]}">{b1_txt}</text>')
    left.append(beveled_box(ix + 180, iy + 154, 146, 24, t["warm"], t["warm_hi"], t["warm_sh"], t["ink"], 1))
    left.append(f'<text x="{ix+253}" y="{iy+170}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["btn_on_warm"]}">{b2_txt}</text>')

    # Corner sparkle
    left.append(star5_pixel(ix + left_w - 28, iy + 28, 2, t["warm"], t["ink"]))

    scene = build_hero_scene(t, sx, iy, sw, main_h)

    # Integrated bottom status / mini-player strip (no genre labels!)
    by = iy + main_h + 8
    bar = [
        f'<rect x="{ix-2}" y="{by-2}" width="{iw+4}" height="{bar_h+4}" fill="{t["ink"]}" shape-rendering="crispEdges"/>',
        beveled_box(ix, by, iw, bar_h, t["popover"], t["popover_hi"], t["popover_sh"], None, 2),
        f'<rect x="{ix+14}" y="{by+18}" width="8" height="8" fill="{t["secondary"]}" shape-rendering="crispEdges"><animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></rect>',
        f'<text x="{ix+30}" y="{by+26}" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["popover_text"]}">now building · web, mobile &amp; interactive systems</text>',
    ]
    # Compact beveled mini player controls right side
    cbx = ix + iw - 302
    for ic_name, active in [("prev", False), ("play", True), ("next", False)]:
        bg = t["accent"] if active else t["popover_hi"]
        hi = t["accent_hi"] if active else t["frame"]
        sh = t["accent_sh"] if active else t["ink"]
        fg = t["btn_on_accent"] if active else t["popover_text"]
        bar.append(beveled_box(cbx, by + 9, 32, 26, bg, hi, sh, t["ink"], 1))
        bar.append(draw_sprite(ICONS_12[ic_name], {"O": t["ink"], "A": fg}, cbx + 7, by + 15, scale=2))
        cbx += 36
    # Star progress bar
    prx, pry, prw = ix + iw - 180, by + 17, 164
    bar.append(beveled_box(prx, pry, prw, 10, t["popover_sh"], t["ink"], t["popover_hi"], t["ink"], 1))
    bar.append(f'<rect x="{prx+2}" y="{pry+2}" width="{int(prw*0.66)}" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>')
    bar.append(star5_pixel(prx + int(prw * 0.66), pry + 5, 2, t["warm"], t["ink"]))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Retro pixel developer workspace (fakhri.workspace) for Muhammad Fakhri Abdullah (@heyimflh) — Build. Learn. Innovate.">'
        f'<defs>{checker_pattern_def("chkSkyHero", t["scene_sky"], t["scene_sky2"], 4)}</defs>'
        f'{win_svg}{"".join(left)}{scene}{"".join(bar)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "hero-animated.svg"), svg)


# =============================================================================
# 6. PIXEL NAVIGATION DOCK, DIVIDERS & SLIM SECTION HEADERS
# =============================================================================
def build_nav_tab(t: dict[str, str], filename: str, label: str, icon: str, ck: str) -> None:
    W, H = 144, 32
    p = [
        chamfer_rect(2, 2, W - 2, H - 2, c=2, fill=t["ink"]),
        chamfer_rect(0, 0, W - 2, H - 2, c=2, fill=t["ink"]),
        beveled_box(2, 2, W - 6, H - 6, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2),
        f'<rect x="4" y="4" width="5" height="{H-10}" fill="{t[ck]}" shape-rendering="crispEdges"/>',
        draw_sprite(ICONS_12[icon], {"O": t["ink"], "A": t[ck], "F": t["warm"], "S": t["secondary"]}, 14, 7, scale=2),
        f'<text x="86" y="20" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(label)}</text>',
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Jump to {esc(label)}">{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], filename), svg)


def build_divider(t: dict[str, str]) -> None:
    W, H = 900, 16
    p = []
    for x in range(10, 424, 16):
        p.append(f'<rect x="{x}" y="7" width="6" height="3" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    for x in range(476, 892, 16):
        p.append(f'<rect x="{x}" y="7" width="6" height="3" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="432" y="7" width="8" height="3" fill="{t["accent"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="460" y="7" width="8" height="3" fill="{t["accent"]}" shape-rendering="crispEdges"/>')
    p.append(star4_pixel(449, 7, 2, t["warm"]))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" aria-hidden="true">{"".join(p)}</svg>'
    save_svg(os.path.join(t["out_dir"], "divider-pixel.svg"), svg)


def build_section_header(t: dict[str, str], filename: str, num: str, label: str, meta: str, icon: str, ck: str) -> None:
    W, H = 900, 38
    is_dark = t["name"] == "Midnight Vinyl"
    p = [
        chamfer_rect(3, 3, W - 5, H - 4, c=2, fill=t["ink"]),
        chamfer_rect(0, 0, W - 3, H - 3, c=2, fill=t["ink"]),
        beveled_box(2, 2, W - 7, H - 7, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2),
        beveled_box(5, 5, 38, H - 13, t[ck], t[f"{ck}_hi"], t[f"{ck}_sh"], t["ink"], 1),
        f'<text x="24" y="23" text-anchor="middle" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["popover"] if not is_dark else t["ink"]}">{num}</text>',
        draw_sprite(ICONS_12[icon], {"O": t["ink"], "A": t[ck], "F": t["warm"], "S": t["secondary"]}, 52, 9, scale=2),
        pixel_text_path(label, 82, 11, scale=2, gap=1, fill=t["text"]),
    ]
    tx_s = 82 + pixel_text_width(label, 2, 1) + 18
    tx_e = 852 - len(meta) * 7.0 - 18
    for gx in range(int(tx_s), int(tx_e), 12):
        p.append(f'<rect x="{gx}" y="16" width="4" height="3" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>')
    p.append(f'<text x="848" y="22" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["muted"]}">{esc(meta)}</text>')
    p.append(beveled_box(858, 9, 16, 16, t["surface"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
    p.append(f'<rect x="862" y="18" width="8" height="2" fill="{t["text"]}" shape-rendering="crispEdges"/>')
    p.append(beveled_box(876, 9, 16, 16, t["warm"], t["warm_hi"], t["warm_sh"], t["ink"], 1))
    p.append(f'<rect x="880" y="13" width="8" height="8" fill="none" stroke="{t["ink"]}" stroke-width="2" shape-rendering="crispEdges"/>')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="{esc(num + " " + label + " — " + meta)}">{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], filename), svg)


# =============================================================================
# 7. ROW 1 — UNIFIED ABOUT BENTO (900x250: 520px Profile + 16px + 364px Config)
# =============================================================================
def make_dithered_portrait_b64(t: dict[str, str], target_size: tuple[int, int] = (140, 152)) -> str:
    im = Image.open(PHOTO_PATH).convert("RGB")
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
    gray = ImageEnhance.Sharpness(gray).enhance(1.24)
    ramp_hex = t["dither_ramp"].split(",")
    ramp = np.array([[int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)] for h in ramp_hex], dtype=np.float32)
    bayer4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) + 0.5) / 16.0 - 0.5
    arr = np.asarray(gray, dtype=np.float32) / 255.0
    th, tw = arr.shape
    tile = np.tile(bayer4, (th // 4 + 1, tw // 4 + 1))[:th, :tw]
    d = np.clip(arr + tile * 0.13, 0.0, 0.9999)
    idx = np.clip(np.floor(d * len(ramp)).astype(np.int32), 0, len(ramp) - 1)
    out_im = Image.fromarray(ramp[idx].astype(np.uint8), mode="RGB")
    buf = io.BytesIO()
    out_im.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_about_bento(t: dict[str, str]) -> None:
    W, H = 900, 250
    is_dark = t["name"] == "Midnight Vinyl"
    # Left Window: 520px profile.bmp | Gutter: 16px | Right Window: 364px config.json
    lw, gx, rw = 520, 16, 364
    p_svg, (lx, ly, liw, lih) = retro_window_at(
        0, 0, lw, H, t, "01 · profile.bmp", title_icon="person", title_h=28,
        right_tag="@heyimflh", show_controls=True, body_fill=t["surface"],
    )
    r_svg, (rx, ry, riw, rih) = retro_window_at(
        lw + gx, 0, rw, H, t, "config.json", title_icon="code", title_h=28,
        right_tag="READ ONLY", show_controls=False, body_fill=t["popover"],
    )
    parts = [p_svg, r_svg]

    # Portrait sub-frame on right of profile window (gaze faces left toward bio!)
    pw, ph = 156, 178
    px, py = lx + liw - pw - 10, ly + (lih - ph) // 2
    pwin, (pix, piy, piw, pih) = retro_window_at(
        px, py, pw, ph, t, "avatar.bmp", title_h=20, show_controls=False,
        body_fill=t["scene"], drop_shadow=False,
    )
    parts.append(pwin)
    b64 = make_dithered_portrait_b64(t, (140, 152))
    parts.append(
        f'<image x="{pix}" y="{piy}" width="{piw}" height="{pih}" preserveAspectRatio="xMidYMid slice" '
        f'style="image-rendering:pixelated" href="data:image/png;base64,{b64}"/>'
    )
    # Tiny crisp status pill bottom-left of avatar
    parts.append(beveled_box(pix + 5, piy + pih - 22, 66, 18, t["popover"], t["popover_hi"], t["popover_sh"], t["ink"], 1))
    parts.append(
        f'<rect x="{pix+10}" y="{piy+pih-16}" width="5" height="5" fill="{t["secondary"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.3;1" dur="1.9s" repeatCount="indefinite"/></rect>'
    )
    parts.append(f'<text x="{pix+19}" y="{piy+pih-10}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["popover_text"]}">ONLINE</text>')

    # Left crisp bio & badges inside profile.bmp
    tx = lx + 14
    parts.append(beveled_box(tx, ly + 12, 168, 22, t["accent"], t["accent_hi"], t["accent_sh"], t["ink"], 1))
    parts.append(f'<text x="{tx+84}" y="{ly+27}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" letter-spacing="0.04em" fill="{t["btn_on_accent"]}">DEVELOPER PASS · 2026</text>')

    parts.append(pixel_text_path("Muhammad Fakhri", tx, ly + 46, scale=3, gap=1, fill=t["text"]))
    parts.append(pixel_text_path("Abdullah", tx, ly + 74, scale=3, gap=1, fill=t["accent_sh"] if not is_dark else t["accent"]))

    parts.append(f'<text x="{tx}" y="{ly+112}" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">Curious by nature, builder by habit — crafting</text>')
    parts.append(f'<text x="{tx}" y="{ly+128}" font-family="{FONT_SANS}" font-size="12" fill="{t["muted"]}">calm interfaces and practical software.</text>')

    # Role & milestone pills
    pill_specs = [
        ("UNS · Kebumen", "secondary", 112),
        ("SEFEST '26 · 1st", "warm", 122),
        ("SIC8 Indonesia", "accent", 112),
    ]
    ppx, ppy = tx, ly + 142
    for i, (lbl, ck, width_p) in enumerate(pill_specs):
        if i == 2:
            ppx = tx
            ppy += 28
        parts.append(beveled_box(ppx, ppy, width_p, 22, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], t["ink"], 1))
        parts.append(f'<rect x="{ppx+6}" y="{ppy+8}" width="6" height="6" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        parts.append(f'<text x="{ppx+17}" y="{ppy+15}" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["text"]}">{esc(lbl)}</text>')
        ppx += width_p + 8

    # Compact status footnote inside right corner of pill row 2
    parts.append(f'<text x="{tx+124}" y="{ppy+15}" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}">@heyimflh · Jakarta/Kebumen</text>')

    # Right Window: tightly filled contrast config.json terminal panel!
    k_col = t["accent"] if is_dark else "#C7BEF3"
    s_col = t["secondary"] if is_dark else "#B4D4B2"
    v_col = t["warm"] if is_dark else "#F2CFA0"
    m_col = t["popover_muted"]
    json_lines = [
        ("01", [("{", m_col)]),
        ("02", [('  "name"', k_col), (": ", m_col), ('"Fakhri Abdullah"', s_col), (",", m_col)]),
        ("03", [('  "campus"', k_col), (": ", m_col), ('"UNS PSDKU Kebumen"', s_col), (",", m_col)]),
        ("04", [('  "focus"', k_col), (": [", m_col), ('"Web"', v_col), (", ", m_col), ('"Mobile"', v_col), (", ", m_col), ('"Geo"', v_col), ("],", m_col)]),
        ("05", [('  "award"', k_col), (": ", m_col), ('"SEFEST 2026 1st"', v_col), (",", m_col)]),
        ("06", [('  "program"', k_col), (": ", m_col), ('"SIC8 Indonesia"', s_col), (",", m_col)]),
        ("07", [('  "status"', k_col), (": ", m_col), ('"open_to_collab"', s_col)]),
        ("08", [("}", m_col)]),
    ]
    for i, (ln, segs) in enumerate(json_lines):
        yy = ry + 26 + i * 21
        parts.append(f'<text x="{rx+10}" y="{yy}" font-family="{FONT_MONO}" font-size="10.5" fill="{m_col}" opacity="0.65">{ln}</text>')
        spans = "".join(f'<tspan fill="{c}">{esc(txt)}</tspan>' for txt, c in segs)
        parts.append(f'<text x="{rx+32}" y="{yy}" font-family="{FONT_MONO}" font-size="11.5">{spans}</text>')
    # Blinking pixel cursor after "}"
    parts.append(
        f'<rect x="{rx+43}" y="{ry+162}" width="7" height="13" fill="{v_col}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0;1" dur="1.05s" repeatCount="indefinite"/></rect>'
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="About bento row: profile.bmp dithered portrait card and config.json terminal panel for Muhammad Fakhri Abdullah (@heyimflh)">'
        f'{"".join(parts)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "about-bento.svg"), svg)


# =============================================================================
# 8. ROW 2A — REAL SCREENSHOTS IN MATCHING 440x310 (880x620 @2x) BROWSER CARDS
# =============================================================================
def build_project_browser_png(
    t: dict[str, str], raw_name: str, out_name: str,
    url: str, title: str, badge: str, stack_tags: list[str],
    badge_key: str, veil_rgba: tuple[int, int, int, int] | None = None,
) -> None:
    raw_path = SCRATCH_DIR / raw_name
    raw = Image.open(raw_path).convert("RGBA")

    def hr(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    W, H = 880, 620
    title_h = 48
    meta_h = 70
    pad_x = 16
    pad_top = title_h + 14
    sw = W - pad_x * 2 - 4  # 844
    sh = 474  # Exact 16:9 fit (844 * 9 / 16 = 474.75)

    ink, frame, hi, sh_c = hr(t["ink"]), hr(t["frame"]), hr(t["bevel_hi"]), hr(t["bevel_sh"])
    surf, txt, muted = hr(t["surface"]), hr(t["text"]), hr(t["muted"])
    b_col, b_hi, b_sh = hr(t[badge_key]), hr(t[f"{badge_key}_hi"]), hr(t[f"{badge_key}_sh"])

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)

    def draw_ch(x0, y0, x1, y1, c, fill):
        d.polygon([(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)], fill=fill)

    draw_ch(5, 5, W - 1, H - 1, 8, ink + (255,))
    draw_ch(0, 0, W - 6, H - 6, 8, ink + (255,))
    draw_ch(3, 3, W - 9, H - 9, 5, frame + (255,))
    d.rectangle([8, 3, W - 14, 6], fill=hi + (255,))
    d.rectangle([3, 8, 6, H - 14], fill=hi + (255,))
    d.rectangle([8, H - 12, W - 14, H - 9], fill=sh_c + (255,))
    d.rectangle([W - 12, 8, W - 9, H - 14], fill=sh_c + (255,))
    tb_y = 6 + title_h
    d.rectangle([8, tb_y, W - 14, tb_y + 3], fill=ink + (255,))
    d.rectangle([8, tb_y + 3, W - 14, tb_y + 6], fill=hi + (255,))

    f_url = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 20)
    f_title = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 22)
    f_small = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 16)

    # URL bar
    d.rectangle([18, 14, 590, 46], fill=ink + (255,))
    d.rectangle([21, 17, 587, 43], fill=surf + (255,))
    d.rectangle([29, 25, 39, 35], fill=b_col + (255,))
    d.text((48, 20), url, font=f_url, fill=txt + (255,))

    # Window controls
    bx = W - 22 - 28
    for ch_lbl in ["×", "□", "_"]:
        d.rectangle([bx, 16, bx + 28, 44], fill=ink + (255,))
        d.rectangle([bx + 2, 18, bx + 26, 42], fill=frame + (255,))
        d.rectangle([bx + 2, 18, bx + 26, 20], fill=hi + (255,))
        d.rectangle([bx + 2, 40, bx + 26, 42], fill=sh_c + (255,))
        d.text((bx + 9, 20), ch_lbl, font=f_small, fill=txt + (255,))
        bx -= 34

    # Crop-fit real screenshot preserving crisp clarity
    src_ar, dst_ar = raw.width / raw.height, sw / sh
    if src_ar > dst_ar:
        nw = int(raw.height * dst_ar)
        off = (raw.width - nw) // 2
        raw = raw.crop((off, 0, off + nw, raw.height))
    else:
        nh = int(raw.width / dst_ar)
        raw = raw.crop((0, 0, raw.width, nh))
    shot = raw.resize((sw, sh), Image.Resampling.LANCZOS)
    if veil_rgba:
        shot = Image.alpha_composite(shot, Image.new("RGBA", shot.size, veil_rgba))
    d.rectangle([pad_x - 3, pad_top - 3, pad_x + sw + 2, pad_top + sh + 2], fill=ink + (255,))
    canvas.paste(shot, (pad_x, pad_top))

    # Crisp bottom metadata strip
    my = pad_top + sh + 8
    d.rectangle([pad_x - 3, my - 3, W - pad_x - 3, my + meta_h - 4], fill=ink + (255,))
    d.rectangle([pad_x, my, W - pad_x - 6, my + meta_h - 7], fill=surf + (255,))
    d.rectangle([pad_x, my, W - pad_x - 6, my + 3], fill=hi + (255,))
    d.text((pad_x + 14, my + 18), title, font=f_title, fill=txt + (255,))

    # Badge pill
    tb_bb = f_small.getbbox(badge)
    bw = tb_bb[2] - tb_bb[0] + 24
    title_bb = f_title.getbbox(title)
    bx0 = pad_x + 18 + (title_bb[2] - title_bb[0]) + 16
    d.rectangle([bx0, my + 14, bx0 + bw, my + 48], fill=ink + (255,))
    d.rectangle([bx0 + 2, my + 16, bx0 + bw - 2, my + 46], fill=b_col + (255,))
    d.rectangle([bx0 + 2, my + 16, bx0 + bw - 2, my + 18], fill=b_hi + (255,))
    d.rectangle([bx0 + 2, my + 44, bx0 + bw - 2, my + 46], fill=b_sh + (255,))
    b_txt_col = hr(t["popover"]) if t["name"] == "Daydream Desk" else hr(t["ink"])
    d.text((bx0 + 12, my + 22), badge, font=f_small, fill=b_txt_col + (255,))

    # Stack tags right-aligned
    tag_x = W - pad_x - 16
    for tag in reversed(stack_tags):
        tt = f_small.getbbox(tag)
        tw = tt[2] - tt[0] + 20
        tag_x -= tw
        d.rectangle([tag_x, my + 16, tag_x + tw, my + 46], fill=ink + (255,))
        d.rectangle([tag_x + 2, my + 18, tag_x + tw - 2, my + 44], fill=hr(t["pill_bg"]) + (255,))
        d.text((tag_x + 10, my + 22), tag, font=f_small, fill=muted + (255,))
        tag_x -= 8

    out_path = Path(t["out_dir"]) / "projects" / out_name
    out_path.parent.mkdir(parents=True, exist_ok=True)
    q = canvas.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(out_path, format="PNG", optimize=True)
    print(f"  OK {out_path.relative_to(REPO_ROOT).as_posix():44s} {os.path.getsize(out_path)/1024:5.1f} KB")


# =============================================================================
# 9. ROW 2B — UPGRADED PIXEL-ART PROJECT CARDS (440x255 each!)
# =============================================================================
def build_koshub_card(t: dict[str, str]) -> None:
    """Charming pixel boarding-house facade + bobbing map pin + cozy streetlamp!"""
    W, H = 440, 255
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "koshub.apk", title_icon="folder", title_h=26,
        right_tag="03", show_controls=True, body_fill=t["surface"],
    )
    p = [win_svg]

    # Scene viewport (cute neighborhood boarding house!)
    sx, sy, sw, sh = ix + 10, iy + 8, iw - 20, 152
    p.append(f'<rect x="{sx-2}" y="{sy-2}" width="{sw+4}" height="{sh+4}" fill="{o}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{t["scene_sky"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{sx}" y="{sy+sh-36}" width="{sw}" height="36" fill="{t["scene_sky2"]}" shape-rendering="crispEdges"/>')
    # Sidewalk / lawn strip
    p.append(f'<rect x="{sx}" y="{sy+sh-22}" width="{sw}" height="22" fill="{t["secondary_sh"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{sx}" y="{sy+sh-12}" width="{sw}" height="12" fill="{t["desk"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{sx}" y="{sy+sh-12}" width="{sw}" height="2" fill="{t["desk_hi"]}" shape-rendering="crispEdges"/>')
    # Soft clouds or twinkling stars in sky
    if is_dark:
        for stx, sty in [(36, 22), (82, 34), (318, 20), (356, 40)]:
            p.append(star4_pixel(sx + stx, sy + sty, 2, t["warm_hi"]))
    else:
        cloud = [".CCCC.", "CCCCCC", "SSSSSS"]
        p.append(draw_sprite(cloud, {"C": t["scene_cloud"], "S": t["scene_sky2"]}, sx + 28, sy + 18, scale=4))
        p.append(draw_sprite(cloud, {"C": t["scene_cloud"], "S": t["scene_sky2"]}, sx + 296, sy + 24, scale=4))

    # Crisp 2-story boarding house (kos) facade!
    hx, hy = sx + 108, sy + 36
    # Pitched tiled roof with bright eave highlight
    roof_mat = [
        "........OOOOOOOOOOOOOOOOOO........",
        "......OORRRRRRRRRRRRRRRRRROO......",
        "....OORRHHRRHHRRHHRRHHRRHHRROO....",
        "..OORRRRRRRRRRRRRRRRRRRRRRRRRROO..",
        "OOHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHOO",
        "OOSSSSSSSSSSSSSSSSSSSSSSSSSSSSSSOO",
        "OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO",
    ]
    p.append(draw_sprite(roof_mat, {"O": o, "R": t["roof"], "H": t["roof_hi"], "S": t["roof_sh"]}, hx, hy, scale=4))
    # Stucco 2-floor walls
    bx0, by0, bw0, bh0 = hx + 12, hy + 28, 112, 72
    p.append(f'<rect x="{bx0-4}" y="{by0}" width="{bw0+8}" height="{bh0}" fill="{o}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx0}" y="{by0}" width="{bw0}" height="{bh0}" fill="{t["wall_stucco"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx0+bw0-10}" y="{by0}" width="10" height="{bh0}" fill="{t["wall_sh"]}" shape-rendering="crispEdges"/>')
    # Second-floor warm glowing windows + tiny balcony railing
    for wx_off in [12, 46, 80]:
        p.append(beveled_box(bx0 + wx_off, by0 + 8, 22, 20, t["win_glow"], t["win_hi"], t["warm_sh"], o, 1))
        p.append(f'<rect x="{bx0+wx_off+10}" y="{by0+10}" width="2" height="16" fill="{o}" shape-rendering="crispEdges"/>')
    # Balcony ledge & iron pixel posts
    p.append(f'<rect x="{bx0-2}" y="{by0+32}" width="{bw0+4}" height="6" fill="{o}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx0}" y="{by0+33}" width="{bw0}" height="3" fill="{t["frame"]}" shape-rendering="crispEdges"/>')
    for rx_p in range(bx0 + 4, bx0 + bw0 - 2, 10):
        p.append(f'<rect x="{rx_p}" y="{by0+27}" width="3" height="6" fill="{o}" shape-rendering="crispEdges"/>')
    # First-floor windows + arched front door
    for wx_off in [10, 82]:
        p.append(beveled_box(bx0 + wx_off, by0 + 44, 22, 18, t["win_glow"], t["win_hi"], t["warm_sh"], o, 1))
    # Arched front door
    p.append(f'<rect x="{bx0+44}" y="{by0+44}" width="24" height="28" fill="{o}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx0+46}" y="{by0+46}" width="20" height="26" fill="{t["pot"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx0+60}" y="{by0+58}" width="3" height="3" fill="{t["warm_hi"]}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{bx0+42}" y="{by0+70}" width="28" height="4" fill="{t["desk_hi"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')

    # Cute bushy shrub right of house
    bush = [
        "..OOOO..",
        ".OGHHGO.",
        "OGGGGLGO",
        "OGGLLLGO",
        ".OOOOOO.",
    ]
    p.append(draw_sprite(bush, {"O": o, "G": t["secondary"], "H": t["secondary_hi"], "L": t["secondary_sh"]}, sx + 266, sy + sh - 40, scale=4))
    # Cute pixel streetlamp left of house
    lx_p = sx + 56
    p.append(f'<rect x="{lx_p}" y="{sy+sh-74}" width="4" height="62" fill="{o}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{lx_p-6}" y="{sy+sh-78}" width="16" height="10" fill="{t["win_glow"]}" stroke="{o}" stroke-width="2" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{lx_p-10}" y="{sy+sh-82}" width="24" height="4" fill="{o}" shape-rendering="crispEdges"/>')
    if is_dark:
        p.append(f'<rect x="{lx_p-14}" y="{sy+sh-68}" width="32" height="24" fill="{t["win_glow"]}" opacity="0.16" shape-rendering="crispEdges"/>')

    # Bobbing crisp location map-pin floating above house!
    pin = [
        "..OOOO..",
        ".OAAAAO.",
        "OAAHHAAO",
        "OAAOOAAO",
        "OAAOOAAO",
        ".OAAAAO.",
        "..OAAO..",
        "...OO...",
    ]
    p.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="0,0;0,-6;0,0" dur="2.2s" repeatCount="indefinite"/>'
        f'{draw_sprite(pin, {"O": o, "A": t["warm"], "H": t["warm_hi"]}, sx + 188, sy + 12, scale=4)}</g>'
    )

    # Compact integrated metadata footer
    fy = iy + ih - 44
    p.append(f'<text x="{ix+12}" y="{fy+13}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{t["text"]}">03 · KosHub</text>')
    p.append(beveled_box(ix + 114, fy - 2, 108, 20, t["secondary"], t["secondary_hi"], t["secondary_sh"], o, 1))
    p.append(f'<text x="{ix+168}" y="{fy+12}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["btn_on_sec"]}">ANDROID APP</text>')
    p.append(f'<text x="{ix+12}" y="{fy+32}" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">Boarding-house search, booking &amp; owner ops.</text>')
    p.append(f'<text x="{ix+iw-12}" y="{fy+13}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["accent_sh"] if not is_dark else t["accent"]}">Java · Firebase</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="KosHub pixel boarding-house facade card (koshub.apk) — Java, Android, Firebase">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "projects", "koshub-card.svg"), svg)


def build_kelana_card(t: dict[str, str]) -> None:
    """Crisp pixel topographic island & weather-field contour map!"""
    W, H = 440, 255
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "kelana.py", title_icon="chart", title_h=26,
        right_tag="04", show_controls=True, body_fill=t["surface"],
    )
    p = [win_svg]

    sx, sy, sw, sh = ix + 10, iy + 8, iw - 20, 152
    p.append(f'<rect x="{sx-2}" y="{sy-2}" width="{sw+4}" height="{sh+4}" fill="{o}" shape-rendering="crispEdges"/>')
    p.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{t["sea_deep"]}" shape-rendering="crispEdges"/>')

    # Crisp stepped pixel topographic island elevation map (40 x 15 grid @ 10px!)
    cols, rows = 40, 15
    cw, ch = sw / cols, sh / rows
    ramp = (
        [t["sea_deep"], t["sea_mid"], t["secondary_sh"], t["secondary"], t["warm"], t["pot"]]
        if not is_dark
        else [t["sea_deep"], t["sea_mid"], t["secondary_sh"], t["secondary"], t["accent"], t["warm"]]
    )
    for ry in range(rows):
        for cx in range(cols):
            # Two smooth peaks shaping a recognizable coastal topographic island
            d1 = math.hypot((cx - 14.5) / 10.5, (ry - 7.5) / 5.5)
            d2 = math.hypot((cx - 26.5) / 8.0, (ry - 6.2) / 5.0)
            elev = max(1.0 - d1, 0.88 - d2)
            # Subtle coastal ridge wobble
            elev += 0.08 * math.sin(cx * 0.55) * math.cos(ry * 0.7)
            if elev < 0.06:
                ci = 0
            elif elev < 0.22:
                ci = 1
            elif elev < 0.42:
                ci = 2
            elif elev < 0.62:
                ci = 3
            elif elev < 0.78:
                ci = 4
            else:
                ci = 5
            p.append(f'<rect x="{sx+cx*cw:.1f}" y="{sy+ry*ch:.1f}" width="{cw+0.4:.1f}" height="{ch+0.4:.1f}" fill="{ramp[ci]}" shape-rendering="crispEdges"/>')

    # Crisp dotted coordinate grid overlay
    for gx in range(sx + 40, sx + sw, 40):
        for gy in range(sy + 14, sy + sh - 18, 16):
            p.append(f'<rect x="{gx}" y="{gy}" width="2" height="2" fill="{t["bevel_hi"]}" opacity="0.45" shape-rendering="crispEdges"/>')

    # Cute sensor pins pulsing subtly across the contour peaks
    for px_s, py_s, dly in [(142, 74, 0.0), (262, 62, 0.8)]:
        p.append(
            f'<rect x="{sx+px_s-4}" y="{sy+py_s-4}" width="8" height="8" fill="{t["warm_hi"]}" stroke="{o}" stroke-width="2" shape-rendering="crispEdges">'
            f'<animate attributeName="opacity" values="1;0.4;1" dur="2.1s" begin="{dly}s" repeatCount="indefinite"/></rect>'
        )

    # Top-left thermometer + equation badge
    bx_e, by_e = sx + 8, sy + 8
    p.append(beveled_box(bx_e, by_e, 142, 26, t["popover"], t["popover_hi"], t["popover_sh"], o, 1))
    thermo = [
        ".OO.",
        "OHHO",
        "OHRO",
        "OHRO",
        "ORRO",
        "ORRO",
        ".OO.",
    ]
    p.append(draw_sprite(thermo, {"O": o, "H": t["popover_text"], "R": t["warm"]}, bx_e + 8, by_e + 6, scale=2))
    p.append(f'<text x="{bx_e+24}" y="{by_e+17}" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["popover_text"]}">∇²T = 0 · FDM</text>')

    # Bottom crisp color legend bar (LOW -> HIGH — no invented numeric temps!)
    ly_leg = sy + sh - 22
    p.append(beveled_box(sx + 8, ly_leg, 168, 16, t["popover"], t["popover_hi"], t["popover_sh"], o, 1))
    p.append(f'<text x="{sx+16}" y="{ly_leg+11}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["popover_muted"]}">LOW</text>')
    for li, lc in enumerate(ramp):
        p.append(f'<rect x="{sx+40+li*16}" y="{ly_leg+4}" width="14" height="8" fill="{lc}" shape-rendering="crispEdges"/>')
    p.append(f'<text x="{sx+142}" y="{ly_leg+11}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["popover_text"]}">HIGH</text>')

    # Top-right mini cloud/sun weather chip
    ws = [
        "...YYYY...",
        "..YWWWWY..",
        ".OOCCOOOO.",
        "OCCCCCCCCO",
        ".OOOOOOOO.",
    ]
    p.append(beveled_box(sx + sw - 46, sy + 8, 38, 26, t["popover"], t["popover_hi"], t["popover_sh"], o, 1))
    p.append(draw_sprite(ws, {"Y": t["warm"], "W": t["warm_hi"], "C": t["scene_cloud"], "O": o}, sx + sw - 37, sy + 16, scale=2))

    # Compact integrated metadata footer
    fy = iy + ih - 44
    p.append(f'<text x="{ix+12}" y="{fy+13}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="{t["text"]}">04 · KELANA</text>')
    p.append(beveled_box(ix + 114, fy - 2, 102, 20, t["accent"], t["accent_hi"], t["accent_sh"], o, 1))
    p.append(f'<text x="{ix+165}" y="{fy+12}" text-anchor="middle" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["btn_on_accent"]}">PYTHON CLI</text>')
    p.append(f'<text x="{ix+12}" y="{fy+32}" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">2D Laplace air-temperature estimation (Kebumen).</text>')
    p.append(f'<text x="{ix+iw-12}" y="{fy+13}" text-anchor="end" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t["secondary_sh"] if not is_dark else t["secondary"]}">NumPy · pytest</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="KELANA crisp pixel topographic contour map card (kelana.py) — Python, NumPy, PyProj, pytest">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "projects", "kelana-card.svg"), svg)


# =============================================================================
# 10. ROW 3 — UNIFIED STACK & EXPLORING BENTO (900x280)
# =============================================================================
# =============================================================================
# 10. UPGRADE 1 — FULL-WIDTH STACK INVENTORY DECK (900x388) & EXPLORING DOCK (900x112)
# =============================================================================
TECH_ICONS_7: dict[str, tuple[list[str], str, str]] = {
    # (7x7 crisp pixel matrix, primary_hex_dark_or_token, secondary_hex)
    "C": (
        [".#####.", "##...##", "##.....", "##.....", "##.....", "##...##", ".#####."],
        "#7EA6E0", "#A8C6F2",
    ),
    "Java": (
        ["..A.A..", ".A.A...", ".#####.", "#.###.#", "#.#####", ".#####.", ".#####."],
        "#E69C73", "#8BB5D9",
    ),
    "Python": (
        [".####..", ".#A###.", "#####..", "..AA##.", "..####.", ".##A#..", "..###.."],
        "#6BA3D6", "#F0CF7A",
    ),
    "JavaScript": (
        ["#######", "#.##.##", "#.##.##", "#.#.###", "##...##", "#.#.##.", "#######"],
        "#F0CF7A", "#243447",
    ),
    "TypeScript": (
        ["#######", "###.###", "#..##.#", "##.#.##", "##.##.#", "##.#.##", "#######"],
        "#6FA3DF", "#F4EDE4",
    ),
    "HTML5": (
        ["#######", "#AAAAA#", "#A#####", "#AAAAA#", "##.###A", "#AAAAA#", "..###.."],
        "#E0846A", "#F6D4C9",
    ),
    "CSS3": (
        ["#######", "#AAAAA#", "#####A#", "#AAAAA#", "#####A#", "#AAAAA#", "..###.."],
        "#72A6D8", "#CFE2F6",
    ),
    "Tailwind CSS": (
        [".......", ".###...", "##.##..", "...###.", ".###...", "##.##..", "......."],
        "#6FC3C9", "#A8E1E6",
    ),
    "React": (
        ["..#.#..", ".#.A.#.", "#..#..#", ".#AAA#.", "#..#..#", ".#.A.#.", "..#.#.."],
        "#78C9E8", "#DDF3FA",
    ),
    "Next.js": (
        [".#####.", "#A###A#", "#AA##A#", "#A#A#A#", "#A##AA#", "#A###A#", ".#####."],
        "#3A4F6B", "#F4EDE4",
    ),
    "Vite": (
        ["..####.", ".###A..", "###A...", ".###A..", "...##..", "..#....", ".#....."],
        "#A89CE8", "#F6CF7A",
    ),
    "Firebase": (
        ["..#....", ".###.#.", ".##A##.", "##AAA##", "#AAAAA#", ".#####.", "..###.."],
        "#E89664", "#F6D98A",
    ),
    "Mapbox GL JS": (
        ["..###..", ".##A##.", "#AA.AA#", "#AA.AA#", ".#####.", "..###..", "...#..."],
        "#6FB39C", "#F4EDE4",
    ),
    "D3 Geo": (
        [".#####.", "##A#A##", "#######", "#A#A#A#", "#######", "##A#A##", ".#####."],
        "#7CB89E", "#E8C98A",
    ),
    "Three.js": (
        ["...#...", ".##.##.", "###A###", "#AA#AA#", "##A#A##", ".##A##.", "...#..."],
        "#94A8D6", "#F4EDE4",
    ),
    "Git": (
        ["...#...", "..#A#..", ".#####.", "#A#.#A#", ".#####.", "..#A#..", "...#..."],
        "#DE8268", "#F4EDE4",
    ),
    "GitHub": (
        [".#...#.", ".#####.", "#A#A#A#", "#######", ".#####.", "#.#.#.#", "..#.#.."],
        "#7F73AD", "#F4EDE4",
    ),
    "Android Studio": (
        [".#...#.", ".#####.", "#A###A#", "#######", "#.###.#", "#.###.#", "..#.#.."],
        "#7FA97E", "#F4EDE4",
    ),
    "pytest": (
        ["..###..", "...#...", "...#...", "..###..", ".##A##.", "#AAAAA#", "#######"],
        "#6FB5C9", "#F6CF7A",
    ),
    "Vitest": (
        ["..####.", ".#AAAA.", "#AA#...", ".#AA#..", "...#A#.", "..##...", ".#....."],
        "#C9A358", "#8BB59E",
    ),
}


def render_tech_badge(name: str, x: int, y: int, scale: int, o: str, bg: str) -> str:
    """Render a crisp outlined square socket containing a custom dual-tone pixel emblem."""
    mat, c1, c2 = TECH_ICONS_7[name]
    sz = 7 * scale + 4
    out = [
        f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" fill="{o}" shape-rendering="crispEdges"/>',
        f'<rect x="{x+1}" y="{y+1}" width="{sz-2}" height="{sz-2}" fill="{bg}" shape-rendering="crispEdges"/>',
        draw_sprite(mat, {"#": c1, "A": c2}, x + 2, y + 2, scale=scale),
    ]
    return "".join(out)


def build_tech_arsenal(t: dict[str, str]) -> None:
    """Full-width 900px Retro Pixel Inventory / Hardware Deck (Core Loadout + 2x2 Bays)."""
    W, H = 900, 388
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "stack.cfg — inventory_deck", title_icon="code", title_h=28,
        right_tag="EQUIPPED", show_controls=True, body_fill=t["surface"],
        right_dot_color=t["secondary"],
    )
    p = [win_svg]

    # Exact category bay accents per spec
    bay_accents = {
        "lang": ("#A89CE8" if is_dark else "#8E7CC3", "#C7BEF3" if is_dark else "#B1A3DC", "#7E72BF" if is_dark else "#6E5FA0"),
        "web":  ("#F0B9A8" if is_dark else "#D47E66", "#F6D4C9" if is_dark else "#E6A08C", "#C78E7C" if is_dark else "#A85D48"),
        "geo":  ("#8BB59E" if is_dark else "#5D8E70", "#AED3BE" if is_dark else "#84B396", "#648E77" if is_dark else "#456E55"),
        "tool": ("#E8C98A" if is_dark else "#C4924A", "#F4DFB0" if is_dark else "#DBB070", "#B89A5E" if is_dark else "#9A6E30"),
    }

    # --- LAYER 1: TOP STRIP — CORE LOADOUT · EQUIPPED (6 RPG/OS inventory slots) ---
    tray_x, tray_y, tray_w, tray_h = ix + 10, iy + 8, iw - 20, 96
    p.append(beveled_box(tray_x, tray_y, tray_w, tray_h, t["popover"], t["popover_hi"], t["popover_sh"], o, 2))
    p.append(
        f'<rect x="{tray_x+12}" y="{tray_y+10}" width="7" height="7" fill="{t["warm"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.35;1" dur="2.1s" repeatCount="indefinite"/></rect>'
    )
    p.append(f'<text x="{tray_x+25}" y="{tray_y+17}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.08em" fill="{t["popover_text"]}">CORE LOADOUT · EQUIPPED</text>')
    p.append(f'<text x="{tray_x+tray_w-12}" y="{tray_y+17}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["popover_muted"]}">6 PRIMARY SLOTS</text>')

    core_slots = [
        ("TypeScript",   "LANG", "lang"),
        ("React",        "WEB",  "web"),
        ("Next.js",      "WEB",  "web"),
        ("Tailwind CSS", "UI",   "web"),
        ("Python",       "LANG", "lang"),
        ("Java",         "LANG", "lang"),
    ]
    slot_gap = 10
    slot_w = (tray_w - 24 - slot_gap * 5) // 6  # ~132px each
    slot_h = 60
    for i, (name, role_tag, ak) in enumerate(core_slots):
        acc, acc_hi, acc_sh = bay_accents[ak]
        sx = tray_x + 12 + i * (slot_w + slot_gap)
        sy = tray_y + 26
        p.append(beveled_box(sx, sy, slot_w, slot_h, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], o, 2))
        # Glowing top category bar
        p.append(f'<rect x="{sx+2}" y="{sy+2}" width="{slot_w-4}" height="5" fill="{acc}" shape-rendering="crispEdges"/>')
        # Tiny corner LED / star dot
        p.append(f'<rect x="{sx+slot_w-11}" y="{sy+11}" width="5" height="5" fill="{acc}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')
        # Crisp 18x18 pixel emblem socket (7x7 @ scale 2 = 14x14 + 4px socket)
        p.append(render_tech_badge(name, sx + 8, sy + 16, scale=2, o=o, bg=t["popover"] if is_dark else t["surface"]))
        # Micro category label next to icon
        p.append(f'<text x="{sx+32}" y="{sy+29}" font-family="{FONT_MONO}" font-size="9" font-weight="700" letter-spacing="0.06em" fill="{t["muted"]}">{role_tag}</text>')
        # Bold tech name
        disp_size = 11 if len(name) >= 11 else 12
        p.append(f'<text x="{sx+9}" y="{sy+50}" font-family="{FONT_MONO}" font-size="{disp_size}" font-weight="700" fill="{t["text"]}">{esc(name)}</text>')

    # --- LAYER 2: 2x2 COLOR-CODED CATEGORY BAYS (ALL 20 VERIFIED TECHNOLOGIES) ---
    bays = [
        ("LANGUAGES",     "05", "lang", "code",    ["C", "Java", "Python", "JavaScript", "TypeScript"]),
        ("WEB & UI",      "06", "web",  "globe",   ["HTML5", "CSS3", "Tailwind CSS", "React", "Next.js", "Vite"]),
        ("BACKEND & GEO", "04", "geo",  "compass", ["Firebase", "Mapbox GL JS", "D3 Geo", "Three.js"]),
        ("TOOLS & QA",    "05", "tool", "gear",    ["Git", "GitHub", "Android Studio", "pytest", "Vitest"]),
    ]
    by0 = tray_y + tray_h + 10
    bh_tot = ih - (by0 - iy) - 10
    bgap_x, bgap_y = 12, 10
    bw = (iw - 20 - bgap_x) // 2  # ~424px each!
    bh = (bh_tot - bgap_y) // 2   # ~106px each!

    for idx, (btitle, bcount, ak, bic, items) in enumerate(bays):
        ci, ri = idx % 2, idx // 2
        bx = ix + 10 + ci * (bw + bgap_x)
        by = by0 + ri * (bh + bgap_y)
        acc, acc_hi, acc_sh = bay_accents[ak]
        p.append(beveled_box(bx, by, bw, bh, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], o, 2))
        # Color-coded header strip
        p.append(f'<rect x="{bx+2}" y="{by+2}" width="{bw-4}" height="28" fill="{t["frame"]}" shape-rendering="crispEdges"/>')
        p.append(f'<rect x="{bx+2}" y="{by+2}" width="8" height="28" fill="{acc}" shape-rendering="crispEdges"/>')
        p.append(f'<rect x="{bx+2}" y="{by+30}" width="{bw-4}" height="2" fill="{o}" shape-rendering="crispEdges"/>')
        # Category icon + bold uppercase label + subtle breathing status LED
        p.append(draw_sprite(ICONS_12[bic], {"O": o, "A": acc, "F": acc_hi, "S": acc_sh}, bx + 16, by + 8, scale=2))
        p.append(f'<text x="{bx+44}" y="{by+20}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.06em" fill="{t["text"]}">{esc(btitle)}</text>')
        p.append(
            f'<rect x="{bx+bw-58}" y="{by+13}" width="6" height="6" fill="{acc}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges">'
            f'<animate attributeName="opacity" values="1;0.3;1" dur="{2.0 + idx * 0.35:.2f}s" repeatCount="indefinite"/></rect>'
        )
        # Right-aligned count pill
        p.append(beveled_box(bx + bw - 44, by + 7, 36, 18, acc, acc_hi, acc_sh, o, 1))
        p.append(f'<text x="{bx+bw-26}" y="{by+19}" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t["popover"] if not is_dark else o}">{bcount}</text>')

        # Tactile 3D beveled keycap tiles inside each bay (2 generous rows!)
        kx, ky = bx + 12, by + 40
        for item in items:
            # Crisp dynamic width sized so every single item fits comfortably on 2 rows
            kw = max(int(len(item) * 7.6 + 44), 68)
            if kx + kw > bx + bw - 10:
                kx = bx + 12
                ky += 36
            # Drop shadow lip (chunky tactile keycap feel!)
            p.append(chamfer_rect(kx + 2, ky + 2, kw, 30, c=2, fill=o))
            p.append(beveled_box(kx, ky, kw, 29, t["surface"] if is_dark else t["surface_hi"], t["bevel_hi"], acc_sh, o, 1))
            # Thick 2px bottom shadow lip inside keycap
            p.append(f'<rect x="{kx+2}" y="{ky+25}" width="{kw-4}" height="2" fill="{acc}" opacity="0.7" shape-rendering="crispEdges"/>')
            # Custom 14x14 pixel emblem socket + bold label
            p.append(render_tech_badge(item, kx + 6, ky + 5, scale=2, o=o, bg=t["popover"] if is_dark else t["pill_bg"]))
            p.append(f'<text x="{kx+30}" y="{ky+18}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(item)}</text>')
            kx += kw + 9

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Full-width Retro Pixel Inventory Deck (stack.cfg): 6 Core Loadout slots plus 2x2 color-coded bays across 20 verified technologies">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "tech-arsenal.svg"), svg)


def build_exploring_radar(t: dict[str, str]) -> None:
    """Full-width 5-column horizontal pixel-card dock (900x112) above awards."""
    W, H = 900, 112
    o = t["ink"]
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "exploring.log — active_tracks", title_icon="compass", title_h=24,
        right_tag="LEARNING", show_controls=False, body_fill=t["surface"],
        right_dot_color=t["secondary"],
    )
    p = [win_svg]
    tracks = [
        ("ai",  "AI",            "Intelligence", "accent",    4),
        ("iot", "IoT",           "Connected",    "secondary", 3),
        ("sec", "Cybersecurity", "Foundations",  "warm",      3),
        ("swe", "Software Eng.", "Architecture", "accent",    4),
        ("num", "Numerical",     "Computing",    "secondary", 4),
    ]
    gap = 8
    cw = (iw - 16 - gap * 4) // 5  # ~167px each!
    ch = ih - 14
    for i, (spr, l1, l2, ck, lvl) in enumerate(tracks):
        cx = ix + 8 + i * (cw + gap)
        cy = iy + 7
        p.append(beveled_box(cx, cy, cw, ch, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], o, 1))
        p.append(f'<rect x="{cx+2}" y="{cy+2}" width="{cw-4}" height="4" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        spr_pal = {
            "O": o,
            "B": t[ck],
            "H": t[f"{ck}_hi"],
            "S": t[f"{ck}_sh"],
            "A": t["warm"],
            "C": t["popover"],
            "E": t["warm_hi"],
            "K": o,
            "M": t["cat_ear"],
            "W": t["secondary_hi"],
        }
        p.append(draw_sprite(SPRITES_16[spr], spr_pal, cx + 8, cy + (ch - 32) // 2 + 2, scale=2))
        p.append(f'<text x="{cx+48}" y="{cy+24}" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["text"]}">{esc(l1)}</text>')
        p.append(f'<text x="{cx+48}" y="{cy+38}" font-family="{FONT_SANS}" font-size="10" fill="{t["muted"]}">{esc(l2)}</text>')
        # 5-block star/level meter
        for bi in range(5):
            col = t[ck] if bi < lvl else t["bar_bg"]
            p.append(f'<rect x="{cx+48+bi*21}" y="{cy+45}" width="17" height="6" fill="{col}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')
        if lvl >= 4:
            p.append(star4_pixel(cx + cw - 12, cy + 16, 2, t["warm"]))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Exploring tracks: AI, Internet of Things, Cybersecurity, Software Engineering, and Numerical Computing">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "exploring-radar.svg"), svg)


# =============================================================================
# 11. ROW 4 — TELEMETRY DECK (472x195 — EXACT HEIGHT MATCH TO STREAK-STATS 418x195!)
# =============================================================================
def build_telemetry_deck(t: dict[str, str]) -> None:
    W, H = 472, 195
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "telemetry.log", title_icon="chart", title_h=24,
        right_tag="DEC 2026", show_controls=False, body_fill=t["surface"],
    )
    p = [win_svg]

    # 2x2 crisp KPI tiles
    kpis = [
        ("CONTRIBUTIONS", "339", "past 1 year", "accent"),
        ("PUBLIC REPOS",  "40",  "4 live",      "secondary"),
        ("ACTIVE DAYS",   "105", "past 1 year", "warm"),
        ("BEST STREAK",   "12d", "longest run", "accent"),
    ]
    tw = (iw - 22) // 2
    th = 46
    for idx, (lbl, val, sub, ck) in enumerate(kpis):
        ci, ri = idx % 2, idx // 2
        tx = ix + 8 + ci * (tw + 6)
        ty = iy + 6 + ri * (th + 5)
        p.append(beveled_box(tx, ty, tw, th, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], o, 1))
        p.append(f'<rect x="{tx+2}" y="{ty+2}" width="5" height="{th-4}" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        p.append(f'<text x="{tx+13}" y="{ty+15}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.04em" fill="{t["muted"]}">{lbl}</text>')
        p.append(f'<text x="{tx+13}" y="{ty+37}" font-family="{FONT_MONO}" font-size="20" font-weight="700" fill="{t["text"]}">{val}</text>')
        p.append(f'<text x="{tx+tw-10}" y="{ty+35}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" fill="{t["muted"]}">{sub}</text>')

    # Bottom sleek stacked primary languages bar (34 verified repos)
    ly = iy + 111
    lw = iw - 16
    p.append(beveled_box(ix + 8, ly, lw, 32, t["popover"], t["popover_hi"], t["popover_sh"], o, 1))
    langs = [
        ("TS", 26, "accent"),
        ("HTML", 26, "warm"),
        ("C", 18, "secondary"),
        ("Py", 9, "accent_hi"),
        ("Java", 9, "warm_sh"),
        ("JS/CSS", 12, "secondary_hi"),
    ]
    bx, bw = ix + 16, lw - 16
    for i, (ln, pct, ck) in enumerate(langs):
        seg_w = round((pct / 100) * bw)
        if i == len(langs) - 1:
            seg_w = (ix + 16 + bw) - bx
        p.append(f'<rect x="{bx}" y="{ly+6}" width="{max(seg_w-1, 4)}" height="8" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        bx += seg_w
    # Legend row below stacked bar
    lx_t = ix + 16
    for ln, pct, ck in langs:
        p.append(f'<rect x="{lx_t}" y="{ly+19}" width="6" height="6" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        p.append(f'<text x="{lx_t+9}" y="{ly+25}" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{t["popover_text"]}">{ln} {pct}%</text>')
        lx_t += int(len(f"{ln} {pct}%") * 5.6 + 16)

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Telemetry snapshot Dec 2026: 339 contributions, 40 public repos, 105 active days, 12-day longest streak, and language breakdown">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "telemetry-deck.svg"), svg)


# =============================================================================
# 12. ROW 5 — AWARDS SHOWCASE (900x124) & CRISP AMBIENCE STRIP (900x84)
# =============================================================================
def build_achievements(t: dict[str, str]) -> None:
    W, H = 900, 124
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    win_svg, (ix, iy, iw, ih) = retro_window_at(
        0, 0, W, H, t, "achievements", title_icon="trophy", title_h=24,
        right_tag="2026", show_controls=False, body_fill=t["surface"],
    )
    p = [win_svg]
    cw = (iw - 26) // 2
    cards = [
        (ix + 9,       SPRITE_TROPHY_20, "AWARD · 2026",      "1st Place · SEFEST 2026",    "SIAGA · Aerial Geospatial Platform (SDG 9)",   "warm"),
        (ix + 17 + cw, SPRITE_MEDAL_20,  "PROGRAM · ONGOING", "Samsung Innovation Campus",  "SIC8 Indonesia · Selected Participant (2026)", "secondary"),
    ]
    for cx, spr, tag, title, sub, ck in cards:
        cy, ch = iy + 7, ih - 14
        p.append(beveled_box(cx, cy, cw, ch, t["surface_hi"], t["bevel_hi"], t["bevel_sh"], o, 2))
        p.append(f'<rect x="{cx+2}" y="{cy+2}" width="7" height="{ch-4}" fill="{t[ck]}" shape-rendering="crispEdges"/>')
        p.append(beveled_box(cx + 18, cy + 10, 50, 50, t["popover"] if is_dark else t["surface"], t["bevel_hi"], t["bevel_sh"], o, 2))
        spr_pal = {
            "O": o,
            "F": t[ck],
            "H": t[f"{ck}_hi"],
            "S": t[f"{ck}_sh"],
            "A": t["warm"] if ck == "secondary" else t["accent"],
            "B": t["accent"],
            "W": t["warm_hi"],
        }
        p.append(draw_sprite(spr, spr_pal, cx + 23, cy + 17, scale=2))
        p.append(f'<text x="{cx+80}" y="{cy+20}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.06em" fill="{t[f"{ck}_sh"] if not is_dark else t[ck]}">{tag}</text>')
        p.append(pixel_text_path(title, cx + 80, cy + 28, scale=2, gap=1, fill=t["text"]))
        p.append(f'<text x="{cx+80}" y="{cy+57}" font-family="{FONT_SANS}" font-size="11" fill="{t["muted"]}">{esc(sub)}</text>')
        p.append(
            f'<g><animate attributeName="opacity" values="0.5;1;0.5" dur="2.6s" repeatCount="indefinite"/>'
            f'{star5_pixel(cx + cw - 20, cy + 18, 2, t["warm"], o)}</g>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Achievements: 1st Place SEFEST 2026 (SIAGA) and Samsung Innovation Campus 2026 (SIC8 Indonesia)">'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "achievements-showcase.svg"), svg)


def build_ambience_strip(t: dict[str, str]) -> None:
    """Crisp pixel neighborhood skyline — evening rooftops (dark) / breezy daytime (light)!"""
    W, H = 900, 84
    is_dark = t["name"] == "Midnight Vinyl"
    o = t["ink"]
    p = [
        chamfer_rect(3, 3, W - 5, H - 4, c=2, fill=o),
        chamfer_rect(0, 0, W - 3, H - 3, c=2, fill=o),
        beveled_box(2, 2, W - 7, H - 7, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2),
        f'<rect x="6" y="6" width="{W-15}" height="{H-15}" fill="{o}" shape-rendering="crispEdges"/>',
        f'<rect x="8" y="8" width="{W-19}" height="{H-19}" fill="{t["scene_sky"]}" shape-rendering="crispEdges"/>',
        f'<rect x="8" y="38" width="{W-19}" height="35" fill="{t["scene_sky2"]}" shape-rendering="crispEdges"/>',
    ]
    # Dither band across horizon
    for hx in range(8, W - 12, 12):
        p.append(f'<rect x="{hx}" y="34" width="6" height="4" fill="{t["scene_sky2"]}" shape-rendering="crispEdges"/>')

    # Clip sky contents cleanly inside window border so stars/clouds never touch frame
    sky_clip = f'<clipPath id="skyStripClip"><rect x="8" y="8" width="{W-19}" height="{H-19}"/></clipPath>'
    sky = []
    if is_dark:
        moon = ["..YY.", ".YYY.", "YYO..", ".YYY.", "..YY."]
        sky.append(draw_sprite(moon, {"Y": t["warm_hi"], "O": t["warm"]}, 814, 15, scale=4))
        for stx, sty, dly in [(62, 20, 0.0), (154, 26, 0.7), (288, 18, 1.2), (432, 24, 0.4), (566, 19, 0.9), (684, 26, 1.5), (754, 21, 0.3)]:
            sky.append(
                f'<g><animate attributeName="opacity" values="0.3;1;0.3" dur="2.8s" begin="{dly}s" repeatCount="indefinite"/>'
                f'{star4_pixel(stx, sty, 2, t["warm_hi"])}</g>'
            )
    else:
        sun = [".HHH.", "HWWWH", "HWWWH", "HWWWH", ".HHH."]
        sky.append(draw_sprite(sun, {"H": t["warm"], "W": t["warm_hi"]}, 812, 14, scale=4))
        cloud = [".CCCC.", "CCCCCC", "SSSSSS"]
        for cx0, cy0, dx_m in [(96, 16, 18), (356, 14, -16), (620, 17, 14)]:
            sky.append(
                f'<g>{draw_sprite(cloud, {"C": t["scene_cloud"], "S": t["scene_sky2"]}, cx0, cy0, scale=4)}'
                f'<animateTransform attributeName="transform" type="translate" values="0,0;{dx_m},0;0,0" dur="14s" repeatCount="indefinite"/></g>'
            )
        # Cute tiny drifting pixel bird
        bird = ["O...O", ".O.O.", "..O.."]
        sky.append(
            f'<g>{draw_sprite(bird, {"O": o}, 248, 22, scale=2)}'
            f'<animateTransform attributeName="transform" type="translate" values="0,0;48,-4;0,0" dur="10s" repeatCount="indefinite"/></g>'
        )
    p.append(f'<g clip-path="url(#skyStripClip)">{"".join(sky)}</g>')

    # Distinct gabled & stepped cozy rooftops + glowing peach-amber windows + trees
    houses = [
        (16,  56, 30, "roof", True),
        (80,  46, 38, "wall_stucco", False),
        (140, 62, 34, "roof", True),
        (220, 50, 44, "wall_stucco", False),
        (286, 58, 30, "roof", False),
        (366, 66, 40, "wall_stucco", True),
        (450, 52, 32, "roof", False),
        (518, 60, 42, "wall_stucco", True),
        (600, 48, 34, "roof", False),
        (666, 64, 38, "wall_stucco", True),
        (746, 52, 30, "roof", False),
        (808, 68, 32, "wall_stucco", True),
    ]
    base_y = 73
    for hx0, hw0, hh0, col_k, gabled in houses:
        top_y = base_y - hh0
        bcol = t["wall_stucco"] if col_k == "wall_stucco" else t["scene"]
        p.append(f'<rect x="{hx0-2}" y="{top_y}" width="{hw0+4}" height="{hh0}" fill="{o}" shape-rendering="crispEdges"/>')
        p.append(f'<rect x="{hx0}" y="{top_y}" width="{hw0}" height="{hh0}" fill="{bcol}" shape-rendering="crispEdges"/>')
        if gabled:
            p.append(f'<rect x="{hx0-4}" y="{top_y-4}" width="{hw0+8}" height="6" fill="{t["roof"]}" stroke="{o}" stroke-width="2" shape-rendering="crispEdges"/>')
            p.append(f'<rect x="{hx0+6}" y="{top_y-10}" width="{hw0-12}" height="6" fill="{t["roof_hi"]}" stroke="{o}" stroke-width="2" shape-rendering="crispEdges"/>')
        else:
            p.append(f'<rect x="{hx0-2}" y="{top_y-3}" width="{hw0+4}" height="4" fill="{t["frame"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')
        # Warm glowing windows
        for wx_o in range(hx0 + 8, hx0 + hw0 - 12, 16):
            for wy_o in range(top_y + 8, base_y - 12, 14):
                p.append(f'<rect x="{wx_o}" y="{wy_o}" width="8" height="8" fill="{t["win_glow"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')

    # Crisp round pixel trees nestled between houses
    tree = [
        "..OO..",
        ".OGHO.",
        "OGGGGO",
        "OGLLGO",
        "..TT..",
    ]
    for tx_t in [126, 202, 344, 498, 582, 722, 786]:
        p.append(draw_sprite(tree, {"O": o, "G": t["secondary"], "H": t["secondary_hi"], "L": t["secondary_sh"], "T": t["desk_sh"]}, tx_t, base_y - 20, scale=4))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Crisp pixel neighborhood skyline ambience strip ({t["name"]})">'
        f'<defs>{sky_clip}</defs>'
        f'{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "ambience-strip.svg"), svg)


# =============================================================================
# 13. ROW 6 — CONNECT BUTTONS (216x52) & COMPACT OS TASKBAR FOOTER (900x44)
# =============================================================================
def build_connect_button(t: dict[str, str], filename: str, label: str, sub: str, icon: str, ck: str) -> None:
    W, H = 216, 52
    o = t["ink"]
    p = [
        chamfer_rect(3, 3, W - 4, H - 4, c=2, fill=o),
        chamfer_rect(0, 0, W - 4, H - 4, c=2, fill=o),
        beveled_box(2, 2, W - 8, H - 8, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2),
        beveled_box(9, 9, 32, 32, t[ck], t[f"{ck}_hi"], t[f"{ck}_sh"], o, 1),
        draw_sprite(ICONS_12[icon], {"O": o, "A": t["btn_on_accent"] if ck == "accent" else t["btn_on_sec"], "F": t["warm_hi"], "S": t["secondary"]}, 13, 17, scale=2),
        f'<text x="50" y="23" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["text"]}">{esc(label)}</text>',
        f'<text x="50" y="38" font-family="{FONT_MONO}" font-size="9.5" fill="{t["muted"]}">{esc(sub)}</text>',
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="{esc(label + " — " + sub)}">{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], filename), svg)


def build_footer(t: dict[str, str]) -> None:
    W, H = 900, 44
    o = t["ink"]
    p = [
        chamfer_rect(3, 3, W - 5, H - 4, c=2, fill=o),
        chamfer_rect(0, 0, W - 3, H - 3, c=2, fill=o),
        beveled_box(2, 2, W - 7, H - 7, t["frame"], t["bevel_hi"], t["bevel_sh"], None, 2),
        beveled_box(8, 7, W - 19, H - 17, t["popover"], t["popover_hi"], t["popover_sh"], o, 1),
        f'<rect x="18" y="17" width="7" height="7" fill="{t["secondary"]}" shape-rendering="crispEdges"><animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></rect>',
        f'<text x="32" y="24" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["popover_text"]}">status: open_to_collaborate</text>',
        # Right star progress bar + tagline
        beveled_box(556, 16, 130, 10, t["popover_sh"], o, t["popover_hi"], o, 1),
        f'<rect x="558" y="18" width="126" height="6" fill="{t["accent"]}" shape-rendering="crispEdges"/>',
        star5_pixel(684, 21, 2, t["warm"], o),
        f'<text x="876" y="24" text-anchor="end" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["warm"]}">Build. Learn. Innovate.</text>',
    ]
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Status bar footer: open_to_collaborate · Build. Learn. Innovate.">{"".join(p)}</svg>'
    )
    save_svg(os.path.join(t["out_dir"], "footer-bar.svg"), svg)


def generate_theme(key: str) -> None:
    t = THEMES[key]
    print(f"\n=== Generating {key.upper()} ({t['name']}) ===")
    os.makedirs(t["out_dir"], exist_ok=True)
    build_hero(t)
    # 6 tactile pixel nav tabs
    for fname, lbl, ic, ck in [
        ("nav-about.svg",   "About",   "person",  "secondary"),
        ("nav-works.svg",   "Works",   "folder",  "accent"),
        ("nav-stack.svg",   "Stack",   "code",    "warm"),
        ("nav-stats.svg",   "Stats",   "chart",   "secondary"),
        ("nav-awards.svg",  "Awards",  "trophy",  "warm"),
        ("nav-connect.svg", "Connect", "link",    "accent"),
    ]:
        build_nav_tab(t, fname, lbl, ic, ck)
    build_divider(t)
    # Slim section headers
    build_section_header(t, "header-works.svg",     "02", "projects.dir",  "2x2 SHOWCASE",      "folder", "accent")
    build_section_header(t, "header-stack.svg",     "03", "stack.cfg",     "20 TOOLS · 4 BAYS", "code",   "accent")
    build_section_header(t, "header-telemetry.svg", "04", "telemetry.log", "DEC 2026 + LIVE",   "chart",  "secondary")
    build_section_header(t, "header-exploring.svg", "05", "awards.mem",    "SEFEST · SIC8",     "trophy", "warm")
    build_section_header(t, "header-connect.svg",   "06", "connect.lnk",   "SAY HELLO",         "mail",   "accent")
    # Unified Bento + Full-Width Showcases
    build_about_bento(t)
    build_tech_arsenal(t)
    build_exploring_radar(t)
    # Project cards (real captures @ 2x + crisp pixel-art cards)
    siaga_veil = (22, 25, 38, 28) if key == "dark" else None
    nusa_veil = (234, 227, 213, 24) if key == "light" else None
    build_project_browser_png(
        t, "siaga-raw.png", "siaga-card.png",
        "siaga-web.vercel.app", "01 · SIAGA", "1ST · SEFEST 2026",
        ["React", "Vite", "Three.js"], "warm", veil_rgba=siaga_veil,
    )
    build_project_browser_png(
        t, "nusantara-raw.png", "nusantara-card.png",
        "nusantaraya.vercel.app", "02 · NUSANTARAYA", "LIVE PROTOTYPE",
        ["Next.js", "TS", "D3 Geo"], "secondary", veil_rgba=nusa_veil,
    )
    build_koshub_card(t)
    build_kelana_card(t)
    # Telemetry + Awards + Skyline + Connect + Taskbar Footer
    build_telemetry_deck(t)
    build_achievements(t)
    build_ambience_strip(t)
    build_connect_button(t, "btn-github.svg",    "GitHub",      "@heyimflh",        "github",  "accent")
    build_connect_button(t, "btn-linkedin.svg",  "LinkedIn",    "muhammad-fakhri",  "link",    "secondary")
    build_connect_button(t, "btn-siaga.svg",     "SIAGA Demo",  "siaga-web.vercel", "globe",   "warm")
    build_connect_button(t, "btn-nusantara.svg", "NUSANTARAYA", "Live Prototype",   "compass", "accent")
    build_footer(t)


if __name__ == "__main__":
    generate_theme("dark")
    generate_theme("light")
    print("\nAll Retro Pixel OS dual-theme Bento assets generated cleanly!")
