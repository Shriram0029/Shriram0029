"""
Independent Neural Blueprint Contribution Snake Generator (Python Standard Library Only).

Reads contributionCalendar data from metrics.json (produced by fetch_github_metrics.py)
and generates snake-dark.svg and snake-light.svg with Neural Blueprint palettes.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

THEMES = {
    "dark": {
        "snake": "#38BDF8",
        "dots": ["#161B22", "#1E3A5F", "#0284C7", "#38BDF8", "#A78BFA"],
    },
    "light": {
        "snake": "#7C3AED",
        "dots": ["#EBEDF0", "#BAE6FD", "#38BDF8", "#0284C7", "#7C3AED"],
    },
}


def level_for_count(count: int, max_count: int) -> int:
    if count <= 0 or max_count <= 0:
        return 0
    ratio = count / max_count
    if ratio <= 0.25:
        return 1
    if ratio <= 0.50:
        return 2
    if ratio <= 0.75:
        return 3
    return 4


def render_snake(weeks: list[list[int]], theme_name: str, t: dict[str, Any]) -> str:
    cols = len(weeks)
    cell = 14
    gap = 3
    step = cell + gap
    width = max(100, cols * step + 24)
    height = 7 * step + 24
    max_count = max((c for w in weeks for c in w), default=1) or 1

    rects = []
    for wx, week in enumerate(weeks):
        for dy, count in enumerate(week[:7]):
            lvl = level_for_count(count, max_count)
            color = t["dots"][lvl]
            rx = 12 + wx * step
            ry = 12 + dy * step
            rects.append(f'<rect x="{rx}" y="{ry}" width="{cell}" height="{cell}" rx="3" fill="{color}" />')

    # Serpentine path across the grid
    path_pts = []
    for wx in range(cols):
        x = 12 + wx * step + cell / 2
        y_top = 12 + cell / 2
        y_bot = 12 + 6 * step + cell / 2
        if wx % 2 == 0:
            path_pts.append(f"{'M' if wx == 0 else 'L'} {x:.1f} {y_top:.1f} L {x:.1f} {y_bot:.1f}")
        else:
            path_pts.append(f"L {x:.1f} {y_bot:.1f} L {x:.1f} {y_top:.1f}")
    snake_path = " ".join(path_pts)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="snk-title snk-desc">
  <title id="snk-title">Contribution Snake — {theme_name.title()} Theme</title>
  <desc id="snk-desc">Animated Neural Blueprint contribution snake traversing the 52-week GitHub contribution grid.</desc>
  <defs>
    <path id="snake-track" d="{snake_path}" pathLength="1000" />
    <style>
      .snake-trail {{
        stroke-dasharray: 18 1000;
        animation: snakeMove 18s linear infinite;
      }}
      @keyframes snakeMove {{
        from {{ stroke-dashoffset: 0; }}
        to {{ stroke-dashoffset: -1018; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .snake-trail {{ animation: none; stroke-dasharray: none; opacity: 0.35; }}
      }}
    </style>
  </defs>

  <g>
    {chr(10).join(rects)}
  </g>

  {f'<use href="#snake-track" fill="none" stroke="{t["snake"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" class="snake-trail" /><g><animateMotion dur="18s" repeatCount="indefinite"><mpath href="#snake-track" /></animateMotion><circle r="6" fill="{t["snake"]}" /><circle r="2.2" fill="#FFFFFF" /></g>' if cols > 0 else ''}
</svg>
"""


def main() -> None:
    metrics_path = Path(os.environ.get("METRICS_IN", "assets/analytics/metrics.json"))
    out_dir = Path(os.environ.get("SNAKE_OUT_DIR", "assets/contributions"))

    if not metrics_path.exists():
        print(f"Error: Metrics file not found at {metrics_path}", file=sys.stderr)
        sys.exit(1)

    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    weeks = metrics.get("calendar_weeks") or []
    out_dir.mkdir(parents=True, exist_ok=True)

    for theme_name, t in THEMES.items():
        out = out_dir / f"snake-{theme_name}.svg"
        out.write_text(render_snake(weeks, theme_name, t), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
