"""
Neural Blueprint SVG Design System Generator.

Generates theme-aware (dark & light) SVG assets for:
- 8 numbered animated section headers (assets/headers/)
- 3 compact contact buttons (assets/contact/)
- 4 engineering focus area icons (assets/icons/)

Uses Python standard library only.
"""

from pathlib import Path
import html

BASE_DIR = Path(__file__).resolve().parent.parent

THEMES = {
    "dark": {
        "bg": "#0D1117",
        "surface": "#161B22",
        "text": "#E6EDF3",
        "muted": "#94A3B8",
        "cyan": "#38BDF8",
        "violet": "#A78BFA",
        "border": "rgba(230,237,243,0.14)",
        "line": "#E6EDF3",
        "line_opacity": "0.14",
    },
    "light": {
        "bg": "#FFFFFF",
        "surface": "#F6F8FA",
        "text": "#1F2328",
        "muted": "#475569",
        "cyan": "#0284C7",
        "violet": "#7C3AED",
        "border": "rgba(31,35,40,0.14)",
        "line": "#1F2328",
        "line_opacity": "0.14",
    },
}

SECTIONS = [
    ("01", "ENGINEERING PROFILE"),
    ("02", "FEATURED PROJECTS"),
    ("03", "TECHNOLOGY ECOSYSTEM"),
    ("04", "EXPERIENCE & LEADERSHIP"),
    ("05", "ACHIEVEMENTS & CERTIFICATIONS"),
    ("06", "CONTRIBUTION INTELLIGENCE"),
    ("07", "DEVELOPER ANALYTICS"),
    ("08", "CONNECT"),
]

CONTACT_ICONS = {
    "linkedin": (
        "LinkedIn",
        '<rect x="14" y="13" width="16" height="16" rx="2.5" fill="none" stroke="{cyan}" stroke-width="1.5"/>'
        '<circle cx="18.5" cy="18" r="1.1" fill="{cyan}"/>'
        '<line x1="18.5" y1="20.5" x2="18.5" y2="25.5" stroke="{cyan}" stroke-width="1.5" stroke-linecap="round"/>'
        '<path d="M 22 25.5 L 22 20.5 M 22 22 C 22 20.5 25.5 20.5 25.5 22.5 L 25.5 25.5" fill="none" stroke="{cyan}" stroke-width="1.5" stroke-linecap="round"/>',
    ),
    "github": (
        "GitHub",
        '<path d="M 22 13 C 17.5 13 14 16.5 14 21 C 14 24.6 16.3 27.6 19.5 28.6 C 19.9 28.7 20 28.4 20 28.2 L 20 26.6 C 17.8 27.1 17.3 25.5 17.3 25.5 C 16.9 24.6 16.4 24.3 16.4 24.3 C 15.7 23.8 16.5 23.8 16.5 23.8 C 17.3 23.9 17.7 24.6 17.7 24.6 C 18.4 25.8 19.6 25.5 20.1 25.3 C 20.2 24.8 20.4 24.4 20.6 24.2 C 18.8 24 17 23.3 17 20.3 C 17 19.4 17.3 18.7 17.8 18.1 C 17.7 17.9 17.4 17.1 17.9 16 C 17.9 16 18.6 15.8 20.1 16.8 C 20.7 16.6 21.4 16.5 22 16.5 C 22.6 16.5 23.3 16.6 23.9 16.8 C 25.4 15.8 26.1 16 26.1 16 C 26.6 17.1 26.3 17.9 26.2 18.1 C 26.7 18.7 27 19.4 27 20.3 C 27 23.3 25.2 24 23.4 24.2 C 23.7 24.5 24 25 24 25.8 L 24 28.2 C 24 28.4 24.1 28.7 24.5 28.6 C 27.7 27.6 30 24.6 30 21 C 30 16.5 26.5 13 22 13 Z" fill="none" stroke="{cyan}" stroke-width="1.4" stroke-linejoin="round"/>',
    ),
    "email": (
        "Email",
        '<rect x="13" y="15" width="18" height="12" rx="2" fill="none" stroke="{cyan}" stroke-width="1.5"/>'
        '<path d="M 14 16 L 22 22 L 30 16" fill="none" stroke="{violet}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    ),
}

FOCUS_ICONS = {
    "ai-ml": (
        "Artificial Intelligence and Machine Learning",
        '<circle cx="24" cy="24" r="16" fill="none" stroke="{cyan}" stroke-opacity="0.25" stroke-width="1.2"/>'
        '<circle cx="14" cy="18" r="2.5" fill="none" stroke="{cyan}" stroke-width="1.6"/>'
        '<circle cx="14" cy="30" r="2.5" fill="none" stroke="{cyan}" stroke-width="1.6"/>'
        '<circle cx="24" cy="24" r="3" fill="none" stroke="{violet}" stroke-width="1.8"/>'
        '<circle cx="34" cy="18" r="2.5" fill="none" stroke="{cyan}" stroke-width="1.6"/>'
        '<circle cx="34" cy="30" r="2.5" fill="none" stroke="{cyan}" stroke-width="1.6"/>'
        '<path d="M 16.5 19 L 21.5 22.5 M 16.5 29 L 21.5 25.5 M 26.5 22.5 L 31.5 19 M 26.5 25.5 L 31.5 29" stroke="{text}" stroke-opacity="0.55" stroke-width="1.2"/>',
    ),
    "backend": (
        "Backend and API Development",
        '<rect x="10" y="11" width="28" height="8" rx="2" fill="none" stroke="{cyan}" stroke-width="1.5"/>'
        '<rect x="10" y="29" width="28" height="8" rx="2" fill="none" stroke="{violet}" stroke-width="1.5"/>'
        '<circle cx="15" cy="15" r="1.2" fill="{cyan}"/>'
        '<circle cx="15" cy="33" r="1.2" fill="{violet}"/>'
        '<path d="M 24 19 L 24 29 M 20 24 L 28 24" stroke="{text}" stroke-opacity="0.6" stroke-width="1.4" stroke-linecap="round"/>',
    ),
    "data": (
        "Data and Analytics",
        '<path d="M 11 35 L 37 35 M 11 13 L 11 35" stroke="{text}" stroke-opacity="0.45" stroke-width="1.4" stroke-linecap="round"/>'
        '<rect x="16" y="24" width="4" height="8" rx="1" fill="{cyan}" fill-opacity="0.8"/>'
        '<rect x="23" y="18" width="4" height="14" rx="1" fill="{violet}" fill-opacity="0.8"/>'
        '<rect x="30" y="14" width="4" height="18" rx="1" fill="{cyan}" fill-opacity="0.8"/>',
    ),
    "swe": (
        "Software Engineering",
        '<rect x="10" y="12" width="28" height="24" rx="3" fill="none" stroke="{cyan}" stroke-width="1.5"/>'
        '<path d="M 18 20 L 14 24 L 18 28 M 30 20 L 34 24 L 30 28 M 25.5 19 L 22.5 29" fill="none" stroke="{violet}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
    ),
}


def render_section_header(num: str, title: str, theme_name: str, t: dict) -> str:
    safe_title = html.escape(title)
    # Estimate title width (~11.5px per char at 16px uppercase monospace + 105px left offset)
    line_start = 105 + len(title) * 11 + 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 56" width="1200" height="56" role="img" aria-labelledby="hdr-title hdr-desc">
  <title id="hdr-title">{num} / {safe_title}</title>
  <desc id="hdr-desc">Neural Blueprint section header for {safe_title}.</desc>
  <defs>
    <style>
      .sec-num {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 14px;
        font-weight: 700;
        letter-spacing: 1.5px;
      }}
      .sec-title {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 16px;
        font-weight: 700;
        letter-spacing: 2px;
      }}
      .sig-trace {{
        stroke-dasharray: 6 6;
        animation: traceFlow 5s linear infinite;
      }}
      .node-pulse {{
        animation: nodeGlow 3.6s ease-in-out infinite;
      }}
      @keyframes traceFlow {{
        from {{ stroke-dashoffset: 48; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes nodeGlow {{
        0%, 100% {{ opacity: 0.45; }}
        50% {{ opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .sig-trace, .node-pulse {{ animation: none; opacity: 0.85; }}
      }}
    </style>
  </defs>

  <!-- Left Blueprint Accent -->
  <rect x="0" y="14" width="3" height="28" rx="1.5" fill="{t['cyan']}" />
  <text x="16" y="33" class="sec-num" fill="{t['cyan']}">{num}</text>
  <text x="44" y="33" class="sec-num" fill="{t['violet']}">/</text>
  <text x="64" y="33" class="sec-title" fill="{t['text']}">{safe_title}</text>

  <!-- Animated Circuit Pathway -->
  <line x1="{line_start}" y1="28" x2="1120" y2="28" stroke="{t['line']}" stroke-opacity="{t['line_opacity']}" stroke-width="1" />
  <line x1="{line_start}" y1="28" x2="1120" y2="28" stroke="{t['cyan']}" stroke-opacity="0.45" stroke-width="1.2" class="sig-trace" />
  <circle cx="{line_start}" cy="28" r="3" fill="{t['cyan']}" class="node-pulse" />
  <circle cx="1120" cy="28" r="2.5" fill="{t['violet']}" class="node-pulse" />
  <path d="M 1120 28 L 1144 28 L 1156 18 L 1184 18" fill="none" stroke="{t['violet']}" stroke-opacity="0.45" stroke-width="1.2" />
  <circle cx="1184" cy="18" r="2.5" fill="{t['cyan']}" />
</svg>
"""


def render_contact_button(key: str, label: str, icon_markup: str, t: dict) -> str:
    formatted_icon = icon_markup.format(**t)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 42" width="180" height="42" role="img" aria-labelledby="btn-title btn-desc">
  <title id="btn-title">{label}</title>
  <desc id="btn-desc">Contact button for {label}.</desc>
  <defs>
    <style>
      .btn-label {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 14px;
        font-weight: 600;
        letter-spacing: 0.3px;
      }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="179" height="41" rx="8" fill="{t['surface']}" stroke="{t['border']}" />
  <path d="M 1 10 L 1 4 C 1 2.3 2.3 1 4 1 L 10 1" fill="none" stroke="{t['cyan']}" stroke-width="1.5" />
  {formatted_icon}
  <text x="42" y="26" class="btn-label" fill="{t['text']}">{label}</text>
  <circle cx="164" cy="21" r="2" fill="{t['violet']}" fill-opacity="0.8" />
</svg>
"""


def render_focus_icon(key: str, title: str, icon_markup: str, t: dict) -> str:
    formatted_icon = icon_markup.format(**t)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" role="img" aria-labelledby="ico-title ico-desc">
  <title id="ico-title">{html.escape(title)}</title>
  <desc id="ico-desc">Technical icon for {html.escape(title)}.</desc>
  <rect x="0.5" y="0.5" width="47" height="47" rx="10" fill="{t['surface']}" stroke="{t['border']}" />
  {formatted_icon}
</svg>
"""


def main() -> None:
    headers_dir = BASE_DIR / "headers"
    contact_dir = BASE_DIR / "contact"
    icons_dir = BASE_DIR / "icons"
    for d in (headers_dir, contact_dir, icons_dir):
        d.mkdir(parents=True, exist_ok=True)

    count = 0
    for theme_name, t in THEMES.items():
        for num, title in SECTIONS:
            out = headers_dir / f"{num}-{theme_name}.svg"
            out.write_text(render_section_header(num, title, theme_name, t), encoding="utf-8")
            count += 1

        for key, (label, markup) in CONTACT_ICONS.items():
            out = contact_dir / f"{key}-{theme_name}.svg"
            out.write_text(render_contact_button(key, label, markup, t), encoding="utf-8")
            count += 1

        for key, (title, markup) in FOCUS_ICONS.items():
            out = icons_dir / f"{key}-{theme_name}.svg"
            out.write_text(render_focus_icon(key, title, markup, t), encoding="utf-8")
            count += 1

    print(f"Generated {count} SVG assets.")


if __name__ == "__main__":
    main()
