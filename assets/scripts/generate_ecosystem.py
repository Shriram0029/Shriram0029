"""
Neural Blueprint Technology Ecosystem Generator.

Generates assets/skills/ecosystem-dark.svg and ecosystem-light.svg
using Python standard library only.
"""

from pathlib import Path
import html

BASE_DIR = Path(__file__).resolve().parent.parent / "skills"

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "pill_bg": "#0D1117",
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
        "pill_bg": "#FFFFFF",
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

MODULES = [
    # (id, x, y, num, title, accent_key, items, path_d)
    ("m1", 44, 42, "01", "LANGUAGES", "cyan", ["Python", "Java", "C", "JavaScript"], "M 530 248 L 460 248 L 420 106 L 404 106"),
    ("m2", 44, 206, "02", "AI & MACHINE LEARNING", "violet", ["TensorFlow", "Scikit-learn", "Deep Learning", "NLP", "ML"], "M 522 270 L 404 270"),
    ("m3", 44, 370, "03", "BACKEND & APIS", "cyan", ["FastAPI", "Django", "Flask", "Node.js", "Express.js"], "M 530 292 L 460 292 L 420 434 L 404 434"),
    ("m4", 796, 42, "04", "DATABASES & STORAGE", "violet", ["PostgreSQL", "MySQL", "MongoDB", "Supabase"], "M 670 248 L 740 248 L 780 106 L 796 106"),
    ("m5", 796, 206, "05", "DEV TOOLS", "cyan", ["Git", "GitHub", "VS Code", "Postman"], "M 678 270 L 796 270"),
    ("m6", 796, 370, "06", "ENTERPRISE PLATFORMS", "violet", ["Power Apps", "SharePoint"], "M 670 292 L 740 292 L 780 434 L 796 434"),
]


def render_pills(items: list[str], t: dict) -> str:
    """Render readable technology pills inside a 360px-wide module."""
    out = []
    cx = 18
    cy = 56
    for item in items:
        w = max(56, len(item) * 8 + 22)
        if cx + w > 344:
            cx = 18
            cy += 32
        out.append(
            f'<rect x="{cx}" y="{cy}" width="{w}" height="24" rx="5" fill="{t["pill_bg"]}" stroke="{t["border"]}" />'
            f'<text x="{cx + w / 2}" y="{cy + 16}" text-anchor="middle" class="pill-txt" fill="{t["text"]}">{html.escape(item)}</text>'
        )
        cx += w + 8
    return "\n      ".join(out)


def render_ecosystem(theme_name: str, t: dict) -> str:
    paths_defs = "\n    ".join(
        f'<path id="hub-p{i+1}" d="{m[7]}" />' for i, m in enumerate(MODULES)
    )
    paths_use = "\n    ".join(
        f'<use href="#hub-p{i+1}" stroke="{t["line"]}" stroke-opacity="{t["line_op"]}" stroke-width="1.2" />'
        f'<use href="#hub-p{i+1}" stroke="{t[m[5]]}" stroke-opacity="0.5" stroke-width="1.4" class="sig-flow" />'
        for i, m in enumerate(MODULES)
    )
    pulses = "\n    ".join(
        f'<circle r="2.5" fill="{t[m[5]]}">'
        f'<animateMotion dur="{3.2 + i * 0.3:.1f}s" begin="{i * 0.5:.1f}s" repeatCount="indefinite">'
        f'<mpath href="#hub-p{i+1}" /></animateMotion></circle>'
        for i, m in enumerate(MODULES)
    )

    modules_svg = []
    for i, (mid, x, y, num, title, accent_key, items, _) in enumerate(MODULES):
        accent = t[accent_key]
        pills = render_pills(items, t)
        modules_svg.append(
            f"""  <g transform="translate({x}, {y})" class="mod-{i+1}">
    <rect width="360" height="128" rx="8" fill="{t['surface']}" stroke="{t['border']}" />
    <rect x="0" y="14" width="3" height="20" rx="1.5" fill="{accent}" />
    <text x="18" y="29" class="mod-num" fill="{accent}">{num}</text>
    <text x="42" y="29" class="mod-title" fill="{t['muted']}">/ {html.escape(title)}</text>
    <line x1="18" y1="42" x2="342" y2="42" stroke="{t['line']}" stroke-opacity="0.08" stroke-width="1" />
    {pills}
  </g>"""
        )
    modules_block = "\n\n".join(modules_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 540" width="1200" height="540" role="img" aria-labelledby="eco-title eco-desc">
  <title id="eco-title">Technology Ecosystem — Shriram Narayanan</title>
  <desc id="eco-desc">Hub-and-spoke technology ecosystem showing Languages, AI &amp; Machine Learning, Backend &amp; APIs, Databases &amp; Storage, Dev Tools, and Enterprise Platforms.</desc>

  <defs>
    <linearGradient id="eco-bg-{theme_name}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t['bg']}" />
      <stop offset="100%" stop-color="{t['surface']}" />
    </linearGradient>
    <radialGradient id="hub-glow-{theme_name}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.22" />
      <stop offset="65%" stop-color="{t['violet']}" stop-opacity="0.07" />
      <stop offset="100%" stop-color="{t['bg']}" stop-opacity="0" />
    </radialGradient>
    <pattern id="eco-grid-{theme_name}" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="{t['grid']}" stroke-opacity="{t['grid_op']}" stroke-width="1" />
    </pattern>
    {paths_defs}
    <style>
      .mod-num {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 1.4px;
      }}
      .mod-title {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 11.5px;
        font-weight: 600;
        letter-spacing: 1.5px;
      }}
      .pill-txt {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 12px;
        font-weight: 500;
      }}
      .hub-label {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 2px;
      }}
      .sig-flow {{
        stroke-dasharray: 6 6;
        animation: ecoDash 4s linear infinite;
      }}
      .core-pulse {{
        animation: ecoPulse 4s ease-in-out infinite;
        transform-box: fill-box;
        transform-origin: center;
      }}
      @keyframes ecoDash {{
        from {{ stroke-dashoffset: 48; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes ecoPulse {{
        0%, 100% {{ transform: scale(1); opacity: 0.75; }}
        50% {{ transform: scale(1.1); opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .sig-flow, .core-pulse {{ animation: none; opacity: 0.85; }}
      }}
    </style>
  </defs>

  <!-- Canvas -->
  <rect width="1200" height="540" rx="12" fill="url(#eco-bg-{theme_name})" />
  <rect width="1200" height="540" rx="12" fill="url(#eco-grid-{theme_name})" />
  <rect x="0.5" y="0.5" width="1199" height="539" rx="11.5" fill="none" stroke="{t['border']}" />

  <!-- Circuit Connections & Energy Pulses -->
  <g fill="none">
    {paths_use}
    {pulses}
  </g>

  <!-- Central Engineering Core -->
  <g transform="translate(600, 270)">
    <circle r="86" fill="url(#hub-glow-{theme_name})" />
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="40s" repeatCount="indefinite" />
      <circle r="76" fill="none" stroke="{t['cyan']}" stroke-opacity="0.25" stroke-width="1" stroke-dasharray="2 8" />
    </g>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="26s" repeatCount="indefinite" />
      <circle r="58" fill="none" stroke="{t['violet']}" stroke-opacity="0.4" stroke-width="1.2" stroke-dasharray="16 8 4 8" />
      <circle cx="58" cy="0" r="2.5" fill="{t['violet']}" />
      <circle cx="-58" cy="0" r="2.5" fill="{t['cyan']}" />
    </g>
    <g>
      <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="50s" repeatCount="indefinite" />
      <polygon points="0,-38 33,-19 33,19 0,38 -33,19 -33,-19" fill="none" stroke="{t['cyan']}" stroke-opacity="0.55" stroke-width="1.2" />
    </g>
    <circle r="22" fill="{t['surface']}" stroke="{t['cyan']}" stroke-width="1.5" class="core-pulse" />
    <text x="0" y="3.5" text-anchor="middle" class="hub-label" fill="{t['text']}">STACK</text>
  </g>

  <!-- Categorized Technology Modules -->
{modules_block}
</svg>
"""


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    for theme_name, t in THEMES.items():
        out = BASE_DIR / f"ecosystem-{theme_name}.svg"
        out.write_text(render_ecosystem(theme_name, t), encoding="utf-8")
        print(f"Generated {out}")


if __name__ == "__main__":
    main()
