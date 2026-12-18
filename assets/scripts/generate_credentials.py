"""
Neural Blueprint Engineering Credentials Showcase Generator.

Generates assets/achievements/credentials-dark.svg and credentials-light.svg
using Python standard library only.
"""

from pathlib import Path
import html

BASE_DIR = Path(__file__).resolve().parent.parent / "achievements"

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "text": "#E6EDF3",
        "muted": "#94A3B8",
        "cyan": "#38BDF8",
        "violet": "#A78BFA",
        "gold": "#F59E0B",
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
        "gold": "#B45309",
        "border": "rgba(31,35,40,0.14)",
        "grid": "#1F2328",
        "grid_op": "0.045",
        "line": "#1F2328",
        "line_op": "0.14",
    },
}

CREDENTIALS = [
    {
        "category": "ACADEMIC EXCELLENCE",
        "title_1": "2× Department Topper",
        "title_2": "",
        "issuer": "Rajalakshmi Engineering College",
        "accent_key": "gold",
        "emblem": (
            '<polygon points="0,-13 11,0 0,13 -11,0" fill="none" stroke="{accent}" stroke-width="1.6"/>'
            '<circle r="4" fill="{accent}" fill-opacity="0.3" stroke="{accent}" stroke-width="1.2"/>'
        ),
    },
    {
        "category": "CERTIFICATION",
        "title_1": "Oracle Cloud Infrastructure",
        "title_2": "2025 AI Foundations Associate",
        "issuer": "Oracle",
        "accent_key": "cyan",
        "emblem": (
            '<polygon points="0,-13 11,-6.5 11,6.5 0,13 -11,6.5 -11,-6.5" fill="none" stroke="{accent}" stroke-width="1.5"/>'
            '<circle r="4.5" fill="none" stroke="{accent}" stroke-width="1.4"/>'
        ),
    },
    {
        "category": "CERTIFICATION",
        "title_1": "SnowPro Associate:",
        "title_2": "Platform Certification",
        "issuer": "Snowflake",
        "accent_key": "violet",
        "emblem": (
            '<path d="M 0 -13 L 0 13 M -11.2 -6.5 L 11.2 6.5 M -11.2 6.5 L 11.2 -6.5" stroke="{accent}" stroke-width="1.4" stroke-linecap="round"/>'
            '<circle r="3.5" fill="{surface}" stroke="{accent}" stroke-width="1.4"/>'
        ),
    },
]


def render_credentials(theme_name: str, t: dict) -> str:
    cards_svg = []
    for i, cred in enumerate(CREDENTIALS):
        x = 36 + i * 384
        accent = t[cred["accent_key"]]
        emblem = cred["emblem"].format(accent=accent, surface=t["surface"])
        t1 = html.escape(cred["title_1"])
        t2 = html.escape(cred["title_2"])
        issuer = html.escape(cred["issuer"])
        cat = html.escape(cred["category"])

        title_block = (
            f'<text x="22" y="96" class="cred-title" fill="{t["text"]}">{t1}</text>'
            if not t2
            else f'<text x="22" y="90" class="cred-title" fill="{t["text"]}">{t1}</text>'
            f'<text x="22" y="110" class="cred-title" fill="{t["text"]}">{t2}</text>'
        )

        cards_svg.append(
            f"""  <g transform="translate({x}, 28)">
    <rect width="360" height="164" rx="10" fill="{t['surface']}" stroke="{t['border']}" />
    <rect x="0" y="18" width="3" height="128" rx="1.5" fill="{accent}" />

    <!-- Geometric Emblem -->
    <g transform="translate(42, 42)">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{28 + i * 6}s" repeatCount="indefinite" />
        <circle r="20" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="1" stroke-dasharray="4 6" />
      </g>
      {emblem}
    </g>

    <text x="76" y="40" class="cred-cat" fill="{accent}">{cat}</text>
    <line x1="22" y1="68" x2="338" y2="68" stroke="{t['line']}" stroke-opacity="0.08" stroke-width="1" />

    {title_block}
    <text x="22" y="142" class="cred-issuer" fill="{t['muted']}">{issuer}</text>
  </g>"""
        )

    cards_block = "\n\n".join(cards_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 220" width="1200" height="220" role="img" aria-labelledby="cred-title cred-desc">
  <title id="cred-title">Engineering Credentials &amp; Academic Excellence — Shriram Narayanan</title>
  <desc id="cred-desc">Showcase of academic excellence (2x Department Topper at Rajalakshmi Engineering College) and professional certifications (Oracle Cloud Infrastructure 2025 AI Foundations Associate and SnowPro Associate: Platform Certification).</desc>

  <defs>
    <linearGradient id="cr-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}" />
      <stop offset="100%" stop-color="{t['surface']}" />
    </linearGradient>
    <pattern id="cr-grid-{theme_name}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{t['grid']}" stroke-opacity="{t['grid_op']}" stroke-width="1" />
    </pattern>
    <style>
      .cred-cat {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 1.6px;
      }}
      .cred-title {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 15.5px;
        font-weight: 600;
      }}
      .cred-issuer {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 12px;
        font-weight: 500;
      }}
      .bus-flow {{
        stroke-dasharray: 6 6;
        animation: busDash 4s linear infinite;
      }}
      @keyframes busDash {{
        from {{ stroke-dashoffset: 48; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .bus-flow {{ animation: none; }}
      }}
    </style>
  </defs>

  <!-- Canvas -->
  <rect width="1200" height="220" rx="12" fill="url(#cr-bg-{theme_name})" />
  <rect width="1200" height="220" rx="12" fill="url(#cr-grid-{theme_name})" />
  <rect x="0.5" y="0.5" width="1199" height="219" rx="11.5" fill="none" stroke="{t['border']}" />

  <!-- Connecting Circuit Bus -->
  <line x1="396" y1="110" x2="420" y2="110" stroke="{t['cyan']}" stroke-opacity="0.55" stroke-width="1.5" class="bus-flow" />
  <line x1="780" y1="110" x2="804" y2="110" stroke="{t['violet']}" stroke-opacity="0.55" stroke-width="1.5" class="bus-flow" />

  <!-- Credential Modules -->
{cards_block}
</svg>
"""


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    for theme_name, t in THEMES.items():
        out = BASE_DIR / f"credentials-{theme_name}.svg"
        out.write_text(render_credentials(theme_name, t), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
