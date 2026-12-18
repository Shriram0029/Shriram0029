"""
Neural Blueprint Engineering Journey Timeline Generator.

Generates assets/experience/timeline-dark.svg and timeline-light.svg
using Python standard library only.
"""

from pathlib import Path
import html

BASE_DIR = Path(__file__).resolve().parent.parent / "experience"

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
        "line": "#E6EDF3",
        "line_op": "0.14",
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
        "line": "#1F2328",
        "line_op": "0.14",
    },
}

MILESTONES = [
    # (org, role, dates, category, accent_key)
    ("IEEE Computational Intelligence Society", "Machine Learning Head", "2025 – June 2026", "LEADERSHIP", "violet"),
    ("SixthKenS Pvt. Ltd.", "AI/ML Engineering Intern", "June – July 2025", "INTERNSHIP", "cyan"),
    ("IEEE Computational Intelligence Society", "Data Science Junior Associate", "2024 – 2025", "LEADERSHIP", "violet"),
    ("Corizo", "Web Development Intern", "January – March 2024", "INTERNSHIP", "cyan"),
]


def render_timeline(theme_name: str, t: dict) -> str:
    nodes_svg = []
    cards_svg = []

    for i, (org, role, dates, cat, accent_key) in enumerate(MILESTONES):
        cy = 74 + i * 84
        card_y = cy - 33
        accent = t[accent_key]

        nodes_svg.append(
            f'<line x1="88" y1="{cy}" x2="140" y2="{cy}" stroke="{accent}" stroke-opacity="0.4" stroke-width="1.2" />'
            f'<circle cx="88" cy="{cy}" r="6.5" fill="{t["bg"]}" stroke="{accent}" stroke-width="2" />'
            f'<circle cx="88" cy="{cy}" r="11" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="1" class="node-pulse-{i+1}" />'
        )

        cards_svg.append(
            f"""  <g transform="translate(140, {card_y})">
    <rect width="1000" height="66" rx="8" fill="{t['surface']}" stroke="{t['border']}" />
    <rect x="0" y="12" width="3" height="42" rx="1.5" fill="{accent}" />
    <text x="24" y="28" class="org-txt" fill="{t['text']}">{html.escape(org)}</text>
    <text x="24" y="48" class="role-txt" fill="{t['muted']}">{html.escape(role)}</text>
    <text x="976" y="28" text-anchor="end" class="date-txt" fill="{t['text']}">{html.escape(dates)}</text>
    <rect x="876" y="38" width="100" height="18" rx="4" fill="{t['bg']}" stroke="{accent}" stroke-opacity="0.5" />
    <text x="926" y="50.5" text-anchor="middle" class="cat-txt" fill="{accent}">{cat}</text>
  </g>"""
        )

    nodes_block = "\n    ".join(nodes_svg)
    cards_block = "\n\n".join(cards_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 400" width="1200" height="400" role="img" aria-labelledby="tl-title tl-desc">
  <title id="tl-title">Engineering Journey — Shriram Narayanan</title>
  <desc id="tl-desc">Chronological timeline of internships and leadership roles at IEEE Computational Intelligence Society, SixthKenS Pvt. Ltd., and Corizo.</desc>

  <defs>
    <linearGradient id="tl-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}" />
      <stop offset="100%" stop-color="{t['surface']}" />
    </linearGradient>
    <pattern id="tl-grid-{theme_name}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{t['grid']}" stroke-opacity="{t['grid_op']}" stroke-width="1" />
    </pattern>
    <path id="spine-path" d="M 88 74 L 88 326" />
    <style>
      .org-txt {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 16px;
        font-weight: 600;
      }}
      .role-txt {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 13.5px;
        font-weight: 400;
      }}
      .date-txt {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 12.5px;
        font-weight: 600;
      }}
      .cat-txt {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 9.5px;
        font-weight: 700;
        letter-spacing: 1.2px;
      }}
      .spine-flow {{
        stroke-dasharray: 6 6;
        animation: spineDash 4s linear infinite;
      }}
      .node-pulse-1 {{ animation: nPulse 4s ease-in-out 0s infinite; transform-box: fill-box; transform-origin: center; }}
      .node-pulse-2 {{ animation: nPulse 4s ease-in-out 1s infinite; transform-box: fill-box; transform-origin: center; }}
      .node-pulse-3 {{ animation: nPulse 4s ease-in-out 2s infinite; transform-box: fill-box; transform-origin: center; }}
      .node-pulse-4 {{ animation: nPulse 4s ease-in-out 3s infinite; transform-box: fill-box; transform-origin: center; }}
      @keyframes spineDash {{
        from {{ stroke-dashoffset: 48; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes nPulse {{
        0%, 100% {{ opacity: 0.3; transform: scale(1); }}
        50% {{ opacity: 0.9; transform: scale(1.18); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .spine-flow, .node-pulse-1, .node-pulse-2, .node-pulse-3, .node-pulse-4 {{
          animation: none;
          opacity: 0.6;
        }}
      }}
    </style>
  </defs>

  <!-- Canvas -->
  <rect width="1200" height="400" rx="12" fill="url(#tl-bg-{theme_name})" />
  <rect width="1200" height="400" rx="12" fill="url(#tl-grid-{theme_name})" />
  <rect x="0.5" y="0.5" width="1199" height="399" rx="11.5" fill="none" stroke="{t['border']}" />

  <!-- Vertical Circuit Spine -->
  <g fill="none">
    <use href="#spine-path" stroke="{t['line']}" stroke-opacity="{t['line_op']}" stroke-width="1.5" />
    <use href="#spine-path" stroke="{t['cyan']}" stroke-opacity="0.55" stroke-width="1.5" class="spine-flow" />
    <circle r="3" fill="{t['cyan']}">
      <animateMotion dur="4.5s" repeatCount="indefinite">
        <mpath href="#spine-path" />
      </animateMotion>
    </circle>
    {nodes_block}
  </g>

  <!-- Milestone Cards -->
{cards_block}
</svg>
"""


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    for theme_name, t in THEMES.items():
        out = BASE_DIR / f"timeline-{theme_name}.svg"
        out.write_text(render_timeline(theme_name, t), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
