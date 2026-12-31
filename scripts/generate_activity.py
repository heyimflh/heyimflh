#!/usr/bin/env python3
"""
Custom Retro Pixel OS `activity.scope` Generator (Auto-Synced Daily via GitHub Actions)
Repository: heyimflh (Muhammad Fakhri Abdullah)

Generates dual-theme live GitHub contribution visualizations:
  - ./assets/activity-live.svg       (Dark Mode — Midnight Vinyl)
  - ./assets/light/activity-live.svg (Light Mode — Daydream Desk)

Data Fetching Priority (zero fabricated numbers):
  1. GitHub GraphQL API (if GITHUB_TOKEN or GH_TOKEN is set)
  2. Official public endpoint: https://github.com/users/heyimflh/contributions
  3. Cached local snapshot: ./scripts/activity_cache.json (offline dev fallback)

Usage:
    python scripts/generate_activity.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CACHE_PATH = REPO_ROOT / "scripts" / "activity_cache.json"
USERNAME = "heyimflh"
FONT_MONO = "'Cascadia Code', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES: dict[str, dict[str, object]] = {
    "dark": {
        "name": "Midnight Vinyl",
        "out": REPO_ROOT / "assets" / "activity-live.svg",
        "frame": "#2D324A",
        "bevel_hi": "#484E70",
        "bevel_sh": "#1E2233",
        "ink": "#161926",
        "surface": "#353249",
        "surface_hi": "#423E59",
        "popover": "#231E30",
        "popover_hi": "#372F4A",
        "popover_sh": "#191523",
        "popover_text": "#E8E1D9",
        "popover_muted": "#A7A2BA",
        "text": "#E8E1D9",
        "muted": "#A7A2BA",
        "accent": "#A89CE8",
        "secondary": "#8BB59E",
        "warm": "#F0B9A8",
        "warm_hi": "#F6D4C9",
        "heat": ["#252236", "#4F4B7A", "#7872B8", "#76AC96", "#F0B9A8"],
        "eq_ramp": ["#4F4B7A", "#68629E", "#7872B8", "#72999E", "#76AC96", "#98BEA0", "#C8BE9C", "#E0B69C", "#F0B9A8", "#F6D4C9"],
        "cell_hi": "#5A567C",
        "badge_fg": "#161926",
    },
    "light": {
        "name": "Daydream Desk",
        "out": REPO_ROOT / "assets" / "light" / "activity-live.svg",
        "frame": "#C8D8F0",
        "bevel_hi": "#E8EFFA",
        "bevel_sh": "#A8BDD9",
        "ink": "#3A4F6B",
        "surface": "#EAE3D5",
        "surface_hi": "#F2ECE0",
        "popover": "#3C3144",
        "popover_hi": "#53455E",
        "popover_sh": "#2D2434",
        "popover_text": "#F4EDE4",
        "popover_muted": "#C9BFC8",
        "text": "#243447",
        "muted": "#4E647D",
        "accent": "#8E7CC3",
        "secondary": "#7FA17E",
        "warm": "#F2CFA0",
        "warm_hi": "#F7E2C4",
        "heat": ["#D9D0C0", "#B4C6E0", "#8E7CC3", "#6C9C7E", "#E2926E"],
        "eq_ramp": ["#B4C6E0", "#9EAED2", "#8E7CC3", "#7E94AE", "#6C9C7E", "#7FA886", "#B3B28A", "#D4AE84", "#E2926E", "#EAB092"],
        "cell_hi": "#EFEAE0",
        "badge_fg": "#243447",
    },
}

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch_graphql(token: str) -> dict | None:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "heyimflh-activity-scope",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    cal = data.get("data", {}).get("user", {}).get("contributionsCollection", {}).get("contributionCalendar")
    if not cal:
        return None
    days = []
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            days.append({
                "date": d["date"],
                "count": int(d["contributionCount"]),
                "level": level_map.get(d["contributionLevel"], 0),
            })
    return {
        "source": "github_graphql",
        "synced_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "total": int(cal["totalContributions"]),
        "days": days,
    }


def fetch_public_html() -> dict | None:
    url = f"https://github.com/users/{USERNAME}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "heyimflh-activity-scope"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8")

    # Map tooltip text by target td id
    tips: dict[str, int] = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html):
        tid, text = m.group(1), m.group(2).strip()
        if text.lower().startswith("no contribution"):
            tips[tid] = 0
        else:
            mc = re.match(r"(\d+)\s+contribution", text)
            tips[tid] = int(mc.group(1)) if mc else 0

    days = []
    for m in re.finditer(r"<td[^>]*>", html):
        tag = m.group(0)
        md = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', tag)
        if not md:
            continue
        ml = re.search(r'data-level="(\d)"', tag)
        mi = re.search(r'id="([^"]+)"', tag)
        date_str = md.group(1)
        level = int(ml.group(1)) if ml else 0
        count = tips.get(mi.group(1), 0) if mi else 0
        days.append({"date": date_str, "count": count, "level": level})

    if not days:
        return None
    days.sort(key=lambda x: x["date"])
    return {
        "source": "github_public_html",
        "synced_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
        "total": sum(d["count"] for d in days),
        "days": days,
    }


def load_activity_data() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            data = fetch_graphql(token)
            if data and data.get("days"):
                CACHE_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                print(f"[live] Fetched {len(data['days'])} days via GitHub GraphQL (total={data['total']})")
                return data
        except Exception as e:
            print(f"[warn] GraphQL fetch failed ({e}); falling back to public HTML...", file=sys.stderr)

    try:
        data = fetch_public_html()
        if data and data.get("days"):
            CACHE_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            print(f"[live] Fetched {len(data['days'])} days via public GitHub HTML (total={data['total']})")
            return data
    except Exception as e:
        print(f"[warn] Public HTML fetch failed ({e}); checking cache...", file=sys.stderr)

    if CACHE_PATH.exists():
        data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        print(f"[cache] Loaded {len(data['days'])} days from {CACHE_PATH.name} (total={data['total']}, synced={data['synced_at']})")
        return data

    raise RuntimeError("Could not fetch GitHub contributions and no activity_cache.json exists.")


def chamfer_rect(x: int, y: int, w: int, h: int, c: int, fill: str) -> str:
    d = f"M{x+c},{y} H{x+w-c} V{y+c} H{x+w} V{y+h-c} H{x+w-c} V{y+h} H{x+c} V{y+h-c} H{x} V{y+c} H{x+c} Z"
    return f'<path d="{d}" fill="{fill}" shape-rendering="crispEdges"/>'


def beveled_box(x: int, y: int, w: int, h: int, fill: str, hi: str, sh: str, ink: str, bevel: int = 1) -> str:
    return (
        chamfer_rect(x, y, w, h, 2, ink)
        + f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{h-4}" fill="{fill}" shape-rendering="crispEdges"/>'
        + f'<rect x="{x+2}" y="{y+2}" width="{w-4}" height="{bevel}" fill="{hi}" shape-rendering="crispEdges"/>'
        + f'<rect x="{x+2}" y="{y+2}" width="{bevel}" height="{h-4}" fill="{hi}" shape-rendering="crispEdges"/>'
        + f'<rect x="{x+2}" y="{y+h-2-bevel}" width="{w-4}" height="{bevel}" fill="{sh}" shape-rendering="crispEdges"/>'
        + f'<rect x="{x+w-2-bevel}" y="{y+2}" width="{bevel}" height="{h-4}" fill="{sh}" shape-rendering="crispEdges"/>'
    )


def star4(cx: float, cy: float, s: int, fill: str) -> str:
    pts = [
        (cx, cy - 2 * s), (cx, cy - s),
        (cx - 2 * s, cy), (cx - s, cy), (cx, cy), (cx + s, cy), (cx + 2 * s, cy),
        (cx, cy + s), (cx, cy + 2 * s),
    ]
    d = "".join(f"M{px:.0f},{py:.0f}h{s}v{s}h-{s}Z" for px, py in pts)
    return f'<path d="{d}" fill="{fill}" shape-rendering="crispEdges"/>'


def star5(cx: int, cy: int, s: int, fill: str, outline: str) -> str:
    mat = ["...O...", "..OFO..", "OOOFOOO", "OFFFFFO", ".OFOFO.", ".OF.FO.", ".O...O."]
    op, fp = [], []
    ox, oy = cx - 3 * s, cy - 3 * s
    for ry, row in enumerate(mat):
        for rx, ch in enumerate(row):
            if ch == "O":
                op.append(f"M{ox+rx*s},{oy+ry*s}h{s}v{s}h-{s}Z")
            elif ch == "F":
                fp.append(f"M{ox+rx*s},{oy+ry*s}h{s}v{s}h-{s}Z")
    return (
        f'<path d="{"".join(op)}" fill="{outline}" shape-rendering="crispEdges"/>'
        f'<path d="{"".join(fp)}" fill="{fill}" shape-rendering="crispEdges"/>'
    )


def build_svg(theme_key: str, data: dict) -> None:
    t = THEMES[theme_key]
    o = str(t["ink"])
    heat: list[str] = list(t["heat"])
    eq_ramp: list[str] = list(t["eq_ramp"])

    days = data["days"]
    total = int(data["total"])
    synced_at = data["synced_at"]

    # Organize into week columns aligned to Sunday=0..Saturday=6
    day_objs = [(dt.date.fromisoformat(d["date"]), d["count"], d["level"]) for d in days]
    day_objs.sort(key=lambda x: x[0])

    # Build continuous weekly grid (up to 53 weeks)
    first_date = day_objs[0][0]
    first_sun = first_date - dt.timedelta(days=(first_date.weekday() + 1) % 7)
    lookup = {d: (c, l) for d, c, l in day_objs}
    last_date = day_objs[-1][0]
    total_weeks = min(53, ((last_date - first_sun).days // 7) + 1)
    if ((last_date - first_sun).days // 7) + 1 > 53:
        first_sun += dt.timedelta(days=7 * (((last_date - first_sun).days // 7) + 1 - 53))

    # Best day
    best_date, best_count, _ = max(day_objs, key=lambda x: (x[1], x[0]))

    # Rolling 12 monthly totals ending at last_date month
    month_totals_map: dict[tuple[int, int], int] = defaultdict(int)
    for d, c, _ in day_objs:
        month_totals_map[(d.year, d.month)] += c

    rolling_months: list[tuple[int, int, int]] = []
    cur_y, cur_m = last_date.year, last_date.month
    for _ in range(12):
        rolling_months.append((cur_y, cur_m, month_totals_map.get((cur_y, cur_m), 0)))
        cur_m -= 1
        if cur_m == 0:
            cur_m = 12
            cur_y -= 1
    rolling_months.reverse()
    peak_y, peak_m, peak_m_total = max(rolling_months, key=lambda x: x[2])
    peak_month_lbl = f"{MONTH_NAMES[peak_m - 1]} {peak_m_total}"

    # --- SVG LAYOUT (900x240 exact canonical width!) ---
    W, H = 900, 240
    p = [
        chamfer_rect(3, 3, W - 5, H - 4, 3, o),
        chamfer_rect(0, 0, W - 3, H - 3, 3, o),
        f'<path d="M2,4 H{W-7} V2 H{W-5} V{H-7} H{W-7} V{H-5} H4 V{H-7} H2 Z" fill="{t["frame"]}" shape-rendering="crispEdges"/>',
        f'<rect x="4" y="2" width="{W-11}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>',
        f'<rect x="2" y="4" width="2" height="{H-11}" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>',
        f'<rect x="4" y="{H-7}" width="{W-11}" height="2" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>',
        f'<rect x="{W-7}" y="4" width="2" height="{H-11}" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>',
        # Title bar separator
        f'<rect x="6" y="32" width="{W-15}" height="2" fill="{o}" shape-rendering="crispEdges"/>',
        f'<rect x="6" y="34" width="{W-15}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>',
    ]

    # Title icon (pixel pulse dot) + name
    p.append(f'<rect x="14" y="12" width="12" height="12" fill="{t["popover"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')
    p.append(f'<path d="M16,19h2v-2h2v4h2v-6h2v4h1" fill="none" stroke="{t["secondary"]}" stroke-width="1.6" shape-rendering="crispEdges"/>')
    p.append(f'<text x="33" y="22" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t["text"]}">activity.scope</text>')

    # LIVE · AUTO-SYNC pill badge
    pill_x = 696
    p.append(beveled_box(pill_x, 9, 122, 19, str(t["popover"]), str(t["popover_hi"]), str(t["popover_sh"]), o, 1))
    p.append(
        f'<rect x="{pill_x+8}" y="15" width="6" height="6" fill="{t["secondary"]}" shape-rendering="crispEdges">'
        f'<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></rect>'
    )
    p.append(f'<text x="{pill_x+19}" y="22" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.04em" fill="{t["popover_text"]}">LIVE · AUTO-SYNC</text>')

    # Window controls (*, _, [], x)
    bx = W - 12 - 18
    for draw_ctrl in ["x", "max", "min"]:
        p.append(beveled_box(bx, 9, 18, 18, str(t["frame"]), str(t["bevel_hi"]), str(t["bevel_sh"]), o, 1))
        if draw_ctrl == "x":
            p.append(f'<path d="M{bx+5},14h2v2h2v-2h2v2h-2v2h2v2h-2v-2h-2v2h-2v-2h2v-2h-2Z" fill="{t["text"]}" shape-rendering="crispEdges"/>')
        elif draw_ctrl == "max":
            p.append(f'<rect x="{bx+5}" y="14" width="8" height="8" fill="none" stroke="{t["text"]}" stroke-width="2" shape-rendering="crispEdges"/>')
        else:
            p.append(f'<rect x="{bx+5}" y="20" width="8" height="2" fill="{t["text"]}" shape-rendering="crispEdges"/>')
        bx -= 21

    # --- LEFT MAIN CONSOLE (570px): 52-53 Week Beveled Pixel Heat-Matrix ---
    lx, ly, lw, lh = 12, 42, 570, 158
    p.append(beveled_box(lx, ly, lw, lh, str(t["surface"]), str(t["bevel_hi"]), str(t["bevel_sh"]), o, 2))
    p.append(f'<text x="{lx+12}" y="{ly+17}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.05em" fill="{t["muted"]}">CONTRIBUTION HEAT-MATRIX · 53 WEEKS</text>')

    # Grid geometry
    grid_x = lx + 34
    grid_y = ly + 39
    cell = 8
    gap = 2
    step = cell + gap  # 10px -> 53*10 = 530px (fits comfortably in 570px!)

    # Weekday labels (Mon / Wed / Fri)
    for dow, dlbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        p.append(f'<text x="{grid_x-5}" y="{grid_y + dow * step + 7}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["muted"]}">{dlbl}</text>')

    # Month labels cleanly aligned at week boundaries
    prev_m = None
    last_lbl_x = -999
    for w in range(total_weeks):
        wd = first_sun + dt.timedelta(days=w * 7)
        if wd.month != prev_m:
            wx = grid_x + w * step
            if wx - last_lbl_x >= 30 and w < total_weeks - 1:
                p.append(f'<text x="{wx}" y="{grid_y-6}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["muted"]}">{MONTH_NAMES[wd.month-1]}</text>')
                last_lbl_x = wx
            prev_m = wd.month

    # Render beveled pixel LED tiles
    peak_xy = None
    for w in range(total_weeks):
        for r in range(7):
            d = first_sun + dt.timedelta(days=w * 7 + r)
            if d > last_date:
                continue
            cnt, lvl = lookup.get(d, (0, 0))
            lvl = max(0, min(4, lvl))
            cx = grid_x + w * step
            cy = grid_y + r * step
            p.append(f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="{heat[lvl]}" stroke="{o}" stroke-width="0.6" shape-rendering="crispEdges"/>')
            if lvl >= 1:
                p.append(f'<rect x="{cx+1}" y="{cy+1}" width="{cell-3}" height="1" fill="{t["warm_hi"] if lvl == 4 else t["cell_hi"]}" opacity="0.55" shape-rendering="crispEdges"/>')
            if d == best_date and cnt > 0:
                peak_xy = (cx, cy)

    # Highlight peak day tile with crisp pixel sparkle glint
    if peak_xy:
        px, py = peak_xy
        p.append(
            f'<g><animate attributeName="opacity" values="0.6;1;0.6" dur="2.2s" repeatCount="indefinite"/>'
            f'<rect x="{px-1}" y="{py-1}" width="{cell+2}" height="{cell+2}" fill="none" stroke="{t["warm_hi"]}" stroke-width="1.5" shape-rendering="crispEdges"/>'
            f'{star4(px + cell, py, 1, str(t["warm_hi"]))}</g>'
        )

    # Legend bar underneath heat-matrix
    leg_y = ly + lh - 22
    p.append(f'<text x="{lx+12}" y="{leg_y+8}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["muted"]}">BEST DAY: {best_date.strftime("%b %d")} ({best_count})</text>')
    leg_x = lx + lw - 114
    p.append(f'<text x="{leg_x-6}" y="{leg_y+8}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["muted"]}">Less</text>')
    for li, lc in enumerate(heat):
        p.append(f'<rect x="{leg_x+li*12}" y="{leg_y}" width="9" height="9" fill="{lc}" stroke="{o}" stroke-width="0.8" shape-rendering="crispEdges"/>')
    p.append(f'<text x="{leg_x+64}" y="{leg_y+8}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["muted"]}">More</text>')

    # --- RIGHT SIDE CONSOLE (290px): 12-Month Pixel EQ Spectrum VU Meter ---
    rx, ry, rw, rh = lx + lw + 12, 42, 290, 158
    p.append(beveled_box(rx, ry, rw, rh, str(t["popover"]), str(t["popover_hi"]), str(t["popover_sh"]), o, 2))
    # Computed live mini-stats row at top of EQ console
    stats = [
        ("YEAR", str(total), str(t["accent"])),
        ("PEAK MO", peak_month_lbl, str(t["secondary"])),
        ("BEST", str(best_count), str(t["warm"])),
    ]
    sw = (rw - 24) // 3
    for si, (slbl, sval, scol) in enumerate(stats):
        sx = rx + 10 + si * (sw + 2)
        p.append(f'<rect x="{sx}" y="{ry+8}" width="{sw-2}" height="32" fill="{t["popover_sh"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')
        p.append(f'<text x="{sx+6}" y="{ry+19}" font-family="{FONT_MONO}" font-size="8" font-weight="700" letter-spacing="0.05em" fill="{t["popover_muted"]}">{slbl}</text>')
        p.append(f'<text x="{sx+6}" y="{ry+34}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{scol}">{sval}</text>')

    # Stacked LED equalizer blocks (10 levels max!)
    max_mo = max((m[2] for m in rolling_months), default=1) or 1
    eq_x0 = rx + 16
    eq_w = 16
    eq_gap = 6
    eq_base = ry + rh - 24
    blk_h = 6
    blk_gap = 2
    max_blocks = 10
    for mi, (my, mm, mc) in enumerate(rolling_months):
        bx_e = eq_x0 + mi * (eq_w + eq_gap)
        n_blk = 0 if mc == 0 else max(1, min(max_blocks, round((mc / max_mo) * max_blocks)))
        # Draw dim background slots for crisp hardware VU meter aesthetic
        for bi in range(max_blocks):
            by_e = eq_base - (bi + 1) * blk_h - bi * blk_gap
            if bi < n_blk:
                p.append(f'<rect x="{bx_e}" y="{by_e}" width="{eq_w}" height="{blk_h}" fill="{eq_ramp[bi]}" shape-rendering="crispEdges"/>')
            else:
                p.append(f'<rect x="{bx_e}" y="{by_e}" width="{eq_w}" height="{blk_h}" fill="{t["popover_hi"]}" opacity="0.35" shape-rendering="crispEdges"/>')
        # Tiny floating peak-cap pixel marker above active bar!
        if n_blk > 0:
            cap_y = eq_base - n_blk * (blk_h + blk_gap) - 3
            anim = '<animate attributeName="opacity" values="0.65;1;0.65" dur="2.1s" repeatCount="indefinite"/>' if (my, mm) == (peak_y, peak_m) else ""
            p.append(f'<rect x="{bx_e}" y="{cap_y}" width="{eq_w}" height="2" fill="{t["warm_hi"] if (my, mm) == (peak_y, peak_m) else t["popover_text"]}" shape-rendering="crispEdges">{anim}</rect>')
        # Month initial underneath
        p.append(f'<text x="{bx_e + eq_w // 2}" y="{ry+rh-10}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["warm"] if (my, mm) == (peak_y, peak_m) else t["popover_muted"]}">{MONTH_NAMES[mm-1][0]}</text>')

    # --- COMPACT BOTTOM STATUS BAR ---
    sy_bar = 207
    p.append(beveled_box(12, sy_bar, W - 27, 23, str(t["popover"]), str(t["popover_hi"]), str(t["popover_sh"]), o, 1))
    p.append(f'<text x="22" y="{sy_bar+15}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["popover_muted"]}">source: github.com/{USERNAME} · 365-day matrix</text>')
    p.append(f'<text x="{W-44}" y="{sy_bar+15}" text-anchor="end" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t["popover_text"]}">synced: {synced_at} UTC</text>')
    p.append(star5(W - 30, sy_bar + 11, 2, str(t["warm"]), o))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Live GitHub activity.scope for {USERNAME}: {total} contributions in the past year, peak month {peak_month_lbl}, best day {best_count} on {best_date.isoformat()}">'
        f'{"".join(p)}</svg>\n'
    )
    ET.fromstring(svg.encode("utf-8"))
    out: Path = t["out"]  # type: ignore[assignment]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8", newline="\n")
    print(f"  OK {out.relative_to(REPO_ROOT).as_posix():44s} {len(svg.encode('utf-8'))/1024:5.1f} KB")


def main() -> None:
    data = load_activity_data()
    build_svg("dark", data)
    build_svg("light", data)
    print("activity.scope dual-theme SVGs generated cleanly!")


if __name__ == "__main__":
    main()
