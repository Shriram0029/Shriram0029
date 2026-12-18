"""
Neural Developer Intelligence Dashboard Generator (Python Standard Library Only).

Reads a metrics JSON file (from fetch_github_metrics.py) and renders
dashboard-dark.svg and dashboard-light.svg in the Neural Blueprint theme.
"""

from __future__ import annotations

import html
import json
import os
import sys
from pathlib import Path
from typing import Any

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "text": "#E6EDF3",
        "muted": "#94A3B8",
        "cyan": "#38BDF8",
        "violet": "#A78BFA",
        "border": "rgba(230,237,243,0.14)",
        "grid": "#E6EDF3",
        "grid_op": "0.04",
        "bar_bg": "rgba(230,237,243,0.08)",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "text": "#1F2328",
        "muted": "#475569",
        "cyan": "#0284C7",
        "violet": "#7C3AED",
        "border": "rgba(31,35,40,0.14)",
        "grid": "#1F2328",
        "grid_op": "0.045",
        "bar_bg": "rgba(31,35,40,0.08)",
    },
}


def validate_metrics_schema(metrics: dict[str, Any]) -> None:
    required_ints = [
        "total_contributions", "active_days", "public_repos",
        "total_stars", "pull_requests", "issues",
        "current_streak", "longest_streak",
    ]
    for k in required_ints:
        v = metrics.get(k)
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise ValueError(f"Invalid or missing integer metric '{k}': {v!r}")
    if not isinstance(metrics.get("username"), str) or not metrics["username"]:
        raise ValueError("Missing or invalid 'username'")
    if not isinstance(metrics.get("measurement_period"), str):
        raise ValueError("Missing or invalid 'measurement_period'")
    for lang in metrics.get("languages") or []:
        pct = lang.get("pct")
        if not isinstance(pct, (int, float)) or not (0 <= pct <= 100):
            raise ValueError(f"Invalid language percentage: {pct!r}")


def render_dashboard(metrics: dict[str, Any], theme_name: str, t: dict[str, str]) -> str:
    validate_metrics_schema(metrics)
    cards = [
        ("CONTRIBUTIONS (12M)", str(metrics["total_contributions"]), f"{metrics['active_days']} active days", t["cyan"]),
        ("PUBLIC REPOSITORIES", str(metrics["public_repos"]), f"{metrics['total_stars']} stars earned", t["violet"]),
        ("PULL REQUESTS & ISSUES", str(metrics["pull_requests"] + metrics["issues"]), f"{metrics['pull_requests']} PRs · {metrics['issues']} issues", t["cyan"]),
        ("CONTRIBUTION STREAK", f"{metrics['current_streak']}d", f"Longest (12M): {metrics['longest_streak']}d", t["violet"]),
    ]

    cards_svg = []
    for i, (label, val, sub, accent) in enumerate(cards):
        x = 32 + i * 288
        cards_svg.append(
            f"""  <g transform="translate({x}, 28)">
    <rect width="272" height="92" rx="8" fill="{t['surface']}" stroke="{t['border']}" />
    <rect x="0" y="16" width="3" height="60" rx="1.5" fill="{accent}" />
    <text x="18" y="28" class="lbl" fill="{t['muted']}">{html.escape(label)}</text>
    <text x="18" y="58" class="val" fill="{t['text']}">{html.escape(val)}</text>
    <text x="18" y="78" class="sub" fill="{accent}">{html.escape(sub)}</text>
  </g>"""
        )

    # Monthly activity bars (supports up to 13 buckets for rolling 365-day calendars)
    MONTH_ABBR = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    monthly = metrics.get("monthly_contributions") or []
    max_m = max((m["count"] for m in monthly), default=1) or 1
    bars_svg = []
    prev_yr = ""
    visible_monthly = monthly[-13:]
    step_x = 39 if len(visible_monthly) > 12 else 42
    bar_w = 22 if len(visible_monthly) > 12 else 24
    for i, m in enumerate(visible_monthly):
        bx = 24 + i * step_x
        bh = max(4, int((m["count"] / max_m) * 82))
        by = 122 - bh
        yr, mo = m["month"].split("-")
        lbl = MONTH_ABBR[int(mo)]
        if i == 0 or yr != prev_yr:
            lbl = f"{lbl}'{yr[2:]}"
        prev_yr = yr
        bars_svg.append(
            f'<rect x="{bx}" y="{by}" width="{bar_w}" height="{bh}" rx="3" fill="{t["cyan"]}" fill-opacity="0.85" />'
            f'<text x="{bx + bar_w / 2}" y="{by - 4}" text-anchor="middle" class="axis" fill="{t["muted"]}">{m["count"]}</text>'
            f'<text x="{bx + bar_w / 2}" y="138" text-anchor="middle" class="axis" fill="{t["muted"]}">{html.escape(lbl)}</text>'
        )

    # Language distribution bar + legend
    langs = metrics.get("languages") or []
    lang_colors = [t["cyan"], t["violet"], "#0EA5E9", "#8B5CF6", "#64748B", "#94A3B8"]
    seg_x = 24
    total_w = 508
    segs_svg = []
    legend_svg = []
    for i, lang in enumerate(langs):
        c = lang_colors[i % len(lang_colors)]
        sw = max(4, int((lang["pct"] / 100.0) * total_w))
        if i == len(langs) - 1:
            sw = max(4, (24 + total_w) - seg_x)
        segs_svg.append(f'<rect x="{seg_x}" y="54" width="{sw}" height="12" rx="2" fill="{c}" />')
        seg_x += sw + 2

        lx = 24 + (i % 3) * 172
        ly = 92 + (i // 3) * 24
        legend_svg.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4" fill="{c}" />'
            f'<text x="{lx + 15}" y="{ly}" class="sub" fill="{t["text"]}">{html.escape(lang["name"])} ({lang["pct"]}%)</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-labelledby="dash-title dash-desc">
  <title id="dash-title">Developer Analytics Dashboard — {html.escape(metrics['username'])}</title>
  <desc id="dash-desc">GitHub developer analytics for {html.escape(metrics['username'])} ({html.escape(metrics['measurement_period'])}).</desc>

  <defs>
    <linearGradient id="db-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}" />
      <stop offset="100%" stop-color="{t['surface']}" />
    </linearGradient>
    <pattern id="db-grid-{theme_name}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{t['grid']}" stroke-opacity="{t['grid_op']}" stroke-width="1" />
    </pattern>
    <style>
      .lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 1.4px; }}
      .val {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 26px; font-weight: 700; }}
      .sub {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 12px; font-weight: 500; }}
      .axis {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 10px; }}
    </style>
  </defs>

  <rect width="1200" height="320" rx="12" fill="url(#db-bg-{theme_name})" />
  <rect width="1200" height="320" rx="12" fill="url(#db-grid-{theme_name})" />
  <rect x="0.5" y="0.5" width="1199" height="319" rx="11.5" fill="none" stroke="{t['border']}" />

{chr(10).join(cards_svg)}

  <!-- Bottom Left: Monthly Contributions -->
  <g transform="translate(32, 140)">
    <rect width="560" height="152" rx="8" fill="{t['surface']}" stroke="{t['border']}" />
    <text x="24" y="26" class="lbl" fill="{t['muted']}">MONTHLY CONTRIBUTION ACTIVITY (12M)</text>
    {chr(10).join(bars_svg) if bars_svg else f'<text x="24" y="88" class="sub" fill="{t["muted"]}">No monthly contribution data available.</text>'}
  </g>

  <!-- Bottom Right: Language Distribution -->
  <g transform="translate(608, 140)">
    <rect width="560" height="152" rx="8" fill="{t['surface']}" stroke="{t['border']}" />
    <text x="24" y="26" class="lbl" fill="{t['muted']}">REPOSITORY LANGUAGE DISTRIBUTION (BY CODE VOLUME)</text>
    <rect x="24" y="54" width="512" height="12" rx="3" fill="{t['bar_bg']}" />
    {chr(10).join(segs_svg)}
    {chr(10).join(legend_svg) if legend_svg else f'<text x="24" y="96" class="sub" fill="{t["muted"]}">No repository language data available.</text>'}
  </g>
</svg>
"""


def main() -> None:
    metrics_path = Path(os.environ.get("METRICS_IN", "assets/analytics/metrics.json"))
    out_dir = Path(os.environ.get("ANALYTICS_OUT_DIR", "assets/analytics"))

    if not metrics_path.exists():
        print(f"Error: Metrics file not found at {metrics_path}", file=sys.stderr)
        sys.exit(1)

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)

    for theme_name, t in THEMES.items():
        out = out_dir / f"dashboard-{theme_name}.svg"
        out.write_text(render_dashboard(metrics, theme_name, t), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
