#!/usr/bin/env python3
"""
Modular Retro Pixel OS `activity.scope` Generator (Auto-Synced Daily via GitHub Actions)
Repository: heyimflh (Muhammad Fakhri Abdullah)

Generates TWO independent responsive SVGs per theme (desktop side-by-side 462+332=794px,
phone auto-stacks cleanly with 4px top/bottom transparent buffer):
  - ./assets/activity-heatmap.svg       & ./assets/light/activity-heatmap.svg (462x205)
  - ./assets/activity-eq.svg            & ./assets/light/activity-eq.svg      (332x205)

Data Fetching Priority (zero fabricated numbers):
  1. GitHub GraphQL API (if GITHUB_TOKEN or GH_TOKEN is set)
  2. Official public endpoint: https://github.com/users/heyimflh/contributions
  3. Cached local snapshot: ./scripts/activity_cache.json (offline dev fallback)
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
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
        "dir": REPO_ROOT / "assets",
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
    },
    "light": {
        "name": "Daydream Desk",
        "dir": REPO_ROOT / "assets" / "light",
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
              contributionDays { date contributionCount contributionLevel }
            }
          }
        }
      }
    }
    """
    level_map = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "heyimflh-activity-scope"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    cal = data.get("data", {}).get("user", {}).get("contributionsCollection", {}).get("contributionCalendar")
    if not cal:
        return None
    days = [
        {"date": d["date"], "count": int(d["contributionCount"]), "level": level_map.get(d["contributionLevel"], 0)}
        for w in cal["weeks"] for d in w["contributionDays"]
    ]
    return {"source": "github_graphql", "synced_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"), "total": int(cal["totalContributions"]), "days": days}


def fetch_public_html() -> dict | None:
    req = urllib.request.Request(f"https://github.com/users/{USERNAME}/contributions", headers={"User-Agent": "heyimflh-activity-scope"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8")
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
        days.append({"date": md.group(1), "count": tips.get(mi.group(1), 0) if mi else 0, "level": int(ml.group(1)) if ml else 0})
    if not days:
        return None
    days.sort(key=lambda x: x["date"])
    return {"source": "github_public_html", "synced_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"), "total": sum(d["count"] for d in days), "days": days}


def load_activity_data() -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            data = fetch_graphql(token)
            if data and data.get("days"):
                CACHE_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                print(f"[live] Fetched {len(data['days'])} days via GraphQL (total={data['total']})")
                return data
        except Exception as e:
            print(f"[warn] GraphQL fetch failed ({e}); falling back to public HTML...", file=sys.stderr)
    try:
        data = fetch_public_html()
        if data and data.get("days"):
            CACHE_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            print(f"[live] Fetched {len(data['days'])} days via public HTML (total={data['total']})")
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


def window_shell(w: int, h: int, t: dict[str, object], title: str, right_lbl: str, live_dot: bool = False) -> list[str]:
    """Retro OS window inside (0, 4) .. (w, h-4) with 4px top & 4px bottom transparent buffer."""
    o = str(t["ink"])
    y0, ch = 4, h - 8
    ww, wh = w - 3, ch - 3
    p = [
        chamfer_rect(3, y0 + 3, ww, wh, 3, o),
        chamfer_rect(0, y0, ww, wh, 3, o),
        f'<path d="M2,{y0+2} H{ww-4} V{y0+2} H{ww-2} V{y0+wh-2} H{ww-4} V{y0+wh-2} H2 Z" fill="{t["frame"]}" shape-rendering="crispEdges"/>',
        f'<rect x="4" y="{y0+2}" width="{ww-8}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>',
        f'<rect x="2" y="{y0+4}" width="2" height="{wh-8}" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>',
        f'<rect x="4" y="{y0+wh-4}" width="{ww-8}" height="2" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>',
        f'<rect x="{ww-4}" y="{y0+4}" width="2" height="{wh-8}" fill="{t["bevel_sh"]}" shape-rendering="crispEdges"/>',
        f'<rect x="6" y="{y0+26}" width="{ww-12}" height="2" fill="{o}" shape-rendering="crispEdges"/>',
        f'<rect x="6" y="{y0+28}" width="{ww-12}" height="2" fill="{t["bevel_hi"]}" shape-rendering="crispEdges"/>',
        # Pulse mini icon
        f'<rect x="12" y="{y0+9}" width="11" height="11" fill="{t["popover"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>',
        f'<path d="M14,{y0+15}h2v-2h2v4h2v-5h2v3" fill="none" stroke="{t["secondary"]}" stroke-width="1.4" shape-rendering="crispEdges"/>',
        f'<text x="29" y="{y0+19}" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["text"]}">{title}</text>',
    ]
    if live_dot:
        pw = int(len(right_lbl) * 5.8 + 24)
        px = ww - 10 - pw
        p.append(beveled_box(px, y0 + 6, pw, 17, str(t["popover"]), str(t["popover_hi"]), str(t["popover_sh"]), o, 1))
        p.append(f'<rect x="{px+6}" y="{y0+12}" width="5" height="5" fill="{t["secondary"]}" shape-rendering="crispEdges"><animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></rect>')
        p.append(f'<text x="{px+15}" y="{y0+18}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["popover_text"]}">{right_lbl}</text>')
    else:
        p.append(f'<text x="{ww-10}" y="{y0+18}" text-anchor="end" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["muted"]}">{right_lbl}</text>')
    return p


def star4(cx: float, cy: float, s: int, fill: str) -> str:
    pts = [(cx, cy - 2 * s), (cx, cy - s), (cx - 2 * s, cy), (cx - s, cy), (cx, cy), (cx + s, cy), (cx + 2 * s, cy), (cx, cy + s), (cx, cy + 2 * s)]
    return f'<path d="{"".join(f"M{px:.0f},{py:.0f}h{s}v{s}h-{s}Z" for px, py in pts)}" fill="{fill}" shape-rendering="crispEdges"/>'


def save_svg(out: Path, svg: str) -> None:
    ET.fromstring(svg.encode("utf-8"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8", newline="\n")
    print(f"  OK {out.relative_to(REPO_ROOT).as_posix():44s} {len(svg.encode('utf-8'))/1024:5.1f} KB")


def compute_stats(data: dict):
    day_objs = [(dt.date.fromisoformat(d["date"]), d["count"], d["level"]) for d in data["days"]]
    day_objs.sort(key=lambda x: x[0])
    last_date = day_objs[-1][0]
    best_date, best_count, _ = max(day_objs, key=lambda x: (x[1], x[0]))
    month_totals_map: dict[tuple[int, int], int] = defaultdict(int)
    for d, c, _ in day_objs:
        month_totals_map[(d.year, d.month)] += c
    rolling: list[tuple[int, int, int]] = []
    cy, cm = last_date.year, last_date.month
    for _ in range(12):
        rolling.append((cy, cm, month_totals_map.get((cy, cm), 0)))
        cm -= 1
        if cm == 0:
            cm = 12
            cy -= 1
    rolling.reverse()
    peak_y, peak_m, peak_m_total = max(rolling, key=lambda x: x[2])
    return day_objs, last_date, best_date, best_count, rolling, (peak_y, peak_m, peak_m_total)


def build_heatmap(theme_key: str, data: dict) -> None:
    """Modular activity-heatmap.svg (462x205 with 4px top/bottom transparent buffer)."""
    t = THEMES[theme_key]
    o = str(t["ink"])
    heat: list[str] = list(t["heat"])
    day_objs, last_date, best_date, best_count, _, _ = compute_stats(data)
    lookup = {d: (c, l) for d, c, l in day_objs}
    # Show 52 rolling weeks ending at last_date (fits crisply in 462px wide!)
    last_sun = last_date - dt.timedelta(days=(last_date.weekday() + 1) % 7)
    total_weeks = 52
    first_sun = last_sun - dt.timedelta(days=(total_weeks - 1) * 7)

    W, H = 462, 205
    p = window_shell(W, H, t, "activity.scope", "LIVE", live_dot=True)
    # Recessed interior panel
    ix, iy, iw, ih = 10, 38, W - 23, H - 51
    p.append(beveled_box(ix, iy, iw, ih, str(t["surface"]), str(t["bevel_hi"]), str(t["bevel_sh"]), o, 1))
    p.append(f'<text x="{ix+10}" y="{iy+16}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" letter-spacing="0.04em" fill="{t["muted"]}">52-WEEK PIXEL HEAT-MATRIX</text>')

    # 52 cols x 8px step (6px tile + 2px gap) = 416px -> fits inside 439px with 23px left axis!
    grid_x = ix + 24
    grid_y = iy + 39
    cell, gap = 6, 2
    step = cell + gap
    for dow, dlbl in [(1, "M"), (3, "W"), (5, "F")]:
        p.append(f'<text x="{grid_x-5}" y="{grid_y + dow * step + 6}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["muted"]}">{dlbl}</text>')

    prev_m, last_lx = None, -999
    for w in range(total_weeks):
        wd = first_sun + dt.timedelta(days=w * 7)
        if wd.month != prev_m:
            wx = grid_x + w * step
            if wx - last_lx >= 28 and w < total_weeks - 1:
                p.append(f'<text x="{wx}" y="{grid_y-6}" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t["muted"]}">{MONTH_NAMES[wd.month-1]}</text>')
                last_lx = wx
            prev_m = wd.month

    peak_xy = None
    for w in range(total_weeks):
        for r in range(7):
            d = first_sun + dt.timedelta(days=w * 7 + r)
            if d > last_date:
                continue
            cnt, lvl = lookup.get(d, (0, 0))
            lvl = max(0, min(4, lvl))
            cx, cy = grid_x + w * step, grid_y + r * step
            p.append(f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="{heat[lvl]}" stroke="{o}" stroke-width="0.5" shape-rendering="crispEdges"/>')
            if lvl >= 1:
                p.append(f'<rect x="{cx+1}" y="{cy+1}" width="{cell-2}" height="1" fill="{t["warm_hi"] if lvl == 4 else t["cell_hi"]}" opacity="0.55" shape-rendering="crispEdges"/>')
            if d == best_date and cnt > 0:
                peak_xy = (cx, cy)

    if peak_xy:
        px, py = peak_xy
        p.append(
            f'<g><animate attributeName="opacity" values="0.6;1;0.6" dur="2.2s" repeatCount="indefinite"/>'
            f'<rect x="{px-1}" y="{py-1}" width="{cell+2}" height="{cell+2}" fill="none" stroke="{t["warm_hi"]}" stroke-width="1.3" shape-rendering="crispEdges"/>'
            f'{star4(px + cell, py, 1, str(t["warm_hi"]))}</g>'
        )

    # Bottom mini footer row inside heatmap
    fy = iy + ih - 32
    p.append(beveled_box(ix + 8, fy, iw - 16, 24, str(t["popover"]), str(t["popover_hi"]), str(t["popover_sh"]), o, 1))
    p.append(f'<text x="{ix+16}" y="{fy+15}" font-family="{FONT_MONO}" font-size="9" font-weight="700" fill="{t["popover_text"]}">BEST: {best_date.strftime("%b %d")} ({best_count})</text>')
    lx_l = ix + iw - 98
    p.append(f'<text x="{lx_l-5}" y="{fy+15}" text-anchor="end" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["popover_muted"]}">Less</text>')
    for li, lc in enumerate(heat):
        p.append(f'<rect x="{lx_l+li*11}" y="{fy+7}" width="8" height="8" fill="{lc}" stroke="{o}" stroke-width="0.6" shape-rendering="crispEdges"/>')
    p.append(f'<text x="{lx_l+58}" y="{fy+15}" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["popover_muted"]}">More</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="Live GitHub 52-week contribution heat-matrix for {USERNAME}, best day {best_count} on {best_date.isoformat()}">'
        f'{"".join(p)}</svg>\n'
    )
    save_svg(Path(t["dir"]) / "activity-heatmap.svg", svg)  # type: ignore[arg-type]


def build_eq(theme_key: str, data: dict) -> None:
    """Modular activity-eq.svg (332x205 with 4px top/bottom transparent buffer)."""
    t = THEMES[theme_key]
    o = str(t["ink"])
    eq_ramp: list[str] = list(t["eq_ramp"])
    _, _, _, best_count, rolling, (peak_y, peak_m, peak_m_total) = compute_stats(data)
    total = int(data["total"])
    synced_at = data["synced_at"]
    peak_lbl = f"{MONTH_NAMES[peak_m - 1]} {peak_m_total}"

    W, H = 332, 205
    p = window_shell(W, H, t, "monthly.eq", f"synced {synced_at[5:]}", live_dot=False)
    ix, iy, iw, ih = 10, 38, W - 23, H - 51
    p.append(beveled_box(ix, iy, iw, ih, str(t["popover"]), str(t["popover_hi"]), str(t["popover_sh"]), o, 1))

    # Top 3 computed summary tiles
    sw = (iw - 20) // 3
    for si, (slbl, sval, scol) in enumerate([
        ("YEAR", str(total), str(t["accent"])),
        ("PEAK MO", peak_lbl, str(t["secondary"])),
        ("BEST DAY", str(best_count), str(t["warm"])),
    ]):
        sx = ix + 8 + si * (sw + 2)
        p.append(f'<rect x="{sx}" y="{iy+7}" width="{sw-2}" height="31" fill="{t["popover_sh"]}" stroke="{o}" stroke-width="1" shape-rendering="crispEdges"/>')
        p.append(f'<text x="{sx+6}" y="{iy+18}" font-family="{FONT_MONO}" font-size="8" font-weight="700" fill="{t["popover_muted"]}">{slbl}</text>')
        p.append(f'<text x="{sx+6}" y="{iy+32}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{scol}">{sval}</text>')

    # 12-month stacked LED equalizer bars (centered inside iw=309)
    max_mo = max((m[2] for m in rolling), default=1) or 1
    eq_w, eq_gap = 18, 6
    total_eq_w = 12 * eq_w + 11 * eq_gap  # 282px
    eq_x0 = ix + (iw - total_eq_w) // 2
    eq_base = iy + ih - 32
    blk_h, blk_gap, max_blocks = 6, 2, 10
    for mi, (my, mm, mc) in enumerate(rolling):
        bx_e = eq_x0 + mi * (eq_w + eq_gap)
        n_blk = 0 if mc == 0 else max(1, min(max_blocks, round((mc / max_mo) * max_blocks)))
        for bi in range(max_blocks):
            by_e = eq_base - (bi + 1) * blk_h - bi * blk_gap
            if bi < n_blk:
                p.append(f'<rect x="{bx_e}" y="{by_e}" width="{eq_w}" height="{blk_h}" fill="{eq_ramp[bi]}" shape-rendering="crispEdges"/>')
            else:
                p.append(f'<rect x="{bx_e}" y="{by_e}" width="{eq_w}" height="{blk_h}" fill="{t["popover_hi"]}" opacity="0.35" shape-rendering="crispEdges"/>')
        if n_blk > 0:
            cap_y = eq_base - n_blk * (blk_h + blk_gap) - 3
            is_pk = (my, mm) == (peak_y, peak_m)
            anim = '<animate attributeName="opacity" values="0.6;1;0.6" dur="2.1s" repeatCount="indefinite"/>' if is_pk else ""
            p.append(f'<rect x="{bx_e}" y="{cap_y}" width="{eq_w}" height="2" fill="{t["warm_hi"] if is_pk else t["popover_text"]}" shape-rendering="crispEdges">{anim}</rect>')
        p.append(f'<text x="{bx_e + eq_w // 2}" y="{eq_base+11}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" font-weight="700" fill="{t["warm"] if (my, mm) == (peak_y, peak_m) else t["popover_muted"]}">{MONTH_NAMES[mm-1][0]}</text>')

    # Synced timestamp micro-strip
    p.append(f'<text x="{ix+iw//2}" y="{iy+ih-7}" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.5" fill="{t["popover_muted"]}">source: github.com/{USERNAME} · synced {synced_at} UTC</text>')

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="12-month contribution EQ spectrum for {USERNAME}: year total {total}, peak month {peak_lbl}, best day {best_count}">'
        f'{"".join(p)}</svg>\n'
    )
    save_svg(Path(t["dir"]) / "activity-eq.svg", svg)  # type: ignore[arg-type]


def main() -> None:
    data = load_activity_data()
    for key in ("dark", "light"):
        build_heatmap(key, data)
        build_eq(key, data)
    print("Modular activity.scope SVGs (heatmap + eq) generated cleanly!")


if __name__ == "__main__":
    main()
