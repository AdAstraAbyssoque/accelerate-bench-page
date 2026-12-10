#!/usr/bin/env python3
"""Render the README / dataset-card banner using Hy Design theme-default tokens.

Usage:
  python3 scripts/make_banner.py
  uvx --from cairosvg --with cairocffi python scripts/make_banner.py

Writes dist/assets/accelerate-bench-banner.png (2400 x 1120 px) directly from pure SVG
with local Manrope and IBM Plex Mono fonts (no headless Chrome dependency).
"""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'dist' / 'assets'
OUT = ASSETS / 'accelerate-bench-banner.png'

W, H = 1800, 840
OUT_W = 2400
CW, CH = 204, 98

# Official Hy Design theme-default categorical chart palette (--chart-1 .. --chart-8)
# Matched 1:1 with assets/ab-domains.svg domain colors:
#   c1 #2D68FF: Fluids & atmosphere (area_id 1)
#   c2 #00BAFF: Numerics & graphs (area_id 4)
#   c3 #B2D1F1: Molecules & materials (area_id 0)
#   c4 #EDBF3D: Transport & astronomy (area_id 2)
#   c5 #5FCAFF: Bioinformatics (area_id 3)
#   c6 #B6EDF2: Quantum circuits (area_id 5)
#   c7 #FA938E: Machine learning (area_id 6)
#   c8 #87D8C4: Scientific I/O (area_id 7)
AREA_DOT_COLORS = [
    '#B2D1F1',  # 0: Molecules & materials (--chart-3)
    '#2D68FF',  # 1: Fluids & atmosphere (--chart-1)
    '#EDBF3D',  # 2: Transport & astronomy (--chart-4)
    '#5FCAFF',  # 3: Bioinformatics (--chart-5)
    '#00BAFF',  # 4: Numerics & graphs (--chart-2)
    '#B6EDF2',  # 5: Quantum circuits (--chart-6)
    '#FA938E',  # 6: Machine learning (--chart-7)
    '#87D8C4',  # 7: Scientific I/O (--chart-8)
]


def positions() -> list[tuple[float, float]]:
    # Symmetric precision grid (28px side margin, 16px gaps):
    # Row 1 (8 cards): x = 28 + i * 220, y = 22
    # Row 2 (7 cards): x = 138 + i * 220, y = 136
    # Row 3 (2 flanking cards): x = 28, 1568, y = 371
    # Row 4 (7 cards): x = 138 + i * 220, y = 606
    # Row 5 (8 cards): x = 28 + i * 220, y = 720
    slots: list[tuple[float, float]] = []
    for y, n, x0 in [(22, 8, 28), (136, 7, 138)]:
        slots.extend((x0 + i * 220, y) for i in range(n))
    slots.extend([(28, 371), (1568, 371)])
    for y, n, x0 in [(606, 7, 138), (720, 8, 28)]:
        slots.extend((x0 + i * 220, y) for i in range(n))
    return slots


def clean_illustration(path: Path) -> str:
    """Extract inner SVG markup from a 720x400 task schematic and harmonize strokes to Hy Design neutrals."""
    svg = path.read_text(encoding='utf-8')
    svg = re.sub(r'<title>.*?</title>|<desc>.*?</desc>', '', svg, flags=re.S)
    svg = re.sub(r'<text\b[^>]*>.*?</text>', '', svg, flags=re.S)
    svg = re.sub(r'<rect\b[^>]*width="720"[^>]*height="400"[^>]*/>', '', svg)
    match = re.search(r'<svg\b[^>]*>(.*)</svg>', svg, flags=re.S)
    assert match, f'Unexpected SVG structure in {path}'
    inner = match.group(1)

    # Harmonize legacy dark navy/slate strokes to Hy Design neutral ink (#242424 / #8A8A8A)
    recolor = {
        '#18345f': '#242424',
        '#172b45': '#0F0F0F',
        '#22364f': '#242424',
        '#2c4a73': '#404040',
        '#7d96b6': '#9A9A9A',
        '#7a91ad': '#9A9A9A',
        '#688fc9': '#2D68FF',
        '#49a077': '#009657',
        '#81a98f': '#87D8C4',
        '#e5effb': '#EDF2FF',
        '#e1f1e7': '#EAF7F1',
        '#e9e2f8': '#F5F5F5',
    }
    for old, new in recolor.items():
        inner = re.sub(re.escape(old), new, inner, flags=re.I)

    # Slightly boost ultra-thin strokes so they stay crisp at 188x48 thumbnail scale
    def bump_stroke(m: re.Match[str]) -> str:
        val = float(m.group(1))
        boosted = max(val * 1.9, 2.2)
        return f'stroke-width="{boosted:.2f}"'

    inner = re.sub(r'stroke-width="([0-9.]+)"', bump_stroke, inner)
    return inner


def build_svg(tasks: list[dict]) -> str:
    cards_svg: list[str] = []
    for idx, ((x, y), t) in enumerate(zip(positions(), tasks)):
        dot = AREA_DOT_COLORS[t['area_id']]
        name = html.escape(t['name'])
        art = clean_illustration(ROOT / 'dist' / t['diagram'])
        cards_svg.append(
            f'  <g transform="translate({x:.0f},{y:.0f})">\n'
            f'    <rect x="0" y="0" width="{CW}" height="{CH}" rx="8" fill="#FFFFFF" stroke="#E5E5E5" stroke-width="1"/>\n'
            f'    <rect x="6" y="6" width="{CW - 12}" height="56" rx="5" fill="#FAFAFA"/>\n'
            f'    <svg x="10" y="8" width="{CW - 20}" height="52" viewBox="20 96 680 156" preserveAspectRatio="xMidYMid meet">\n'
            f'      {art}\n'
            f'    </svg>\n'
            f'    <circle cx="15" cy="80" r="3.8" fill="{dot}"/>\n'
            f'    <text x="25" y="84.5" font-family="Manrope" font-weight="600" font-size="12.5" fill="#0F0F0F">{name}</text>\n'
            f'  </g>'
        )

    # Center metadata pills (Hy Design neutral secondary chips, 1px hairline border)
    pills = [
        ('32 TASKS', 102, False),
        ('8 DOMAINS', 110, False),
        ('HARBOR · HF · GITHUB', 202, False),
        ('v1.1-rc2', 106, True),
    ]
    pill_gap = 10
    total_pills_w = sum(w for _, w, _ in pills) + pill_gap * (len(pills) - 1)
    px = (W - total_pills_w) / 2
    py = 500
    pills_svg: list[str] = []
    for label, pw, has_dot in pills:
        pills_svg.append(
            f'  <rect x="{px:.1f}" y="{py}" width="{pw}" height="32" rx="6" fill="#F5F5F5" stroke="#E5E5E5" stroke-width="1"/>'
        )
        if has_dot:
            pills_svg.append(f'  <circle cx="{px + 16:.1f}" cy="{py + 16}" r="3.5" fill="#009657"/>')
            pills_svg.append(
                f'  <text x="{px + 26:.1f}" y="{py + 20.5}" font-family="IBM Plex Mono" font-size="13" fill="#0F0F0F">{html.escape(label)}</text>'
            )
        else:
            pills_svg.append(
                f'  <text x="{px + pw / 2:.1f}" y="{py + 20.5}" text-anchor="middle" font-family="IBM Plex Mono" font-size="12.5" letter-spacing="0.7" fill="#606060">{html.escape(label)}</text>'
            )
        px += pw + pill_gap

    # Brand lockup geometry: optically centered horizontally & vertically in open band (y=234..606)
    mark_x, mark_y = 439, 318

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Accelerate Bench">
  <defs>
    <pattern id="dot-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="1.05" fill="#E5E5E5"/>
    </pattern>
    <radialGradient id="center-glow" cx="50%" cy="50%" r="48%" fx="50%" fy="50%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="68%" stop-color="#FFFFFF" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#FAFAFA" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Hy Design theme-default surface background + architectural micro-dot grid -->
  <rect width="{W}" height="{H}" fill="#FAFAFA"/>
  <rect width="{W}" height="{H}" fill="url(#dot-grid)"/>
  <ellipse cx="900" cy="420" rx="680" ry="250" fill="url(#center-glow)"/>

  <!-- 32 task schematic cards (flat white, 1px neutral border, zero colored top stripes) -->
{chr(10).join(cards_svg)}

  <!-- Center hero lockup -->
  <g>
    <rect x="{mark_x}" y="{mark_y}" width="92" height="92" rx="22" fill="#0F0F0F"/>
    <g transform="translate({mark_x + 14} {mark_y + 14}) scale(2.67)" fill="none" stroke="#FFFFFF" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round">
      <path d="M5 18 18 5M7 5h11v11"/>
    </g>
    <text x="{mark_x + 118}" y="{mark_y + 79}" font-family="Manrope" font-size="98" letter-spacing="-3.2">
      <tspan font-weight="800" fill="#0F0F0F">Accelerate</tspan><tspan dx="20" font-weight="600" fill="#606060">Bench</tspan>
    </text>
  </g>

  <text x="900" y="468" text-anchor="middle" font-family="Manrope" font-weight="600" font-size="27" letter-spacing="-0.3" fill="#606060">Can coding agents make whole scientific applications faster?</text>

  <!-- Metadata chips -->
{chr(10).join(pills_svg)}
</svg>
'''


def render_png(svg_text: str, out_path: Path) -> None:
    fonts_dir = ASSETS / 'fonts'
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        conf_path = tmp_dir / 'fonts.conf'
        svg_path = tmp_dir / 'banner.svg'
        conf_path.write_text(
            f'''<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>{fonts_dir}</dir>
</fontconfig>
''',
            encoding='utf-8',
        )
        svg_path.write_text(svg_text, encoding='utf-8')
        env = dict(os.environ, FONTCONFIG_FILE=str(conf_path))
        code = (
            'import cairosvg, sys; '
            'cairosvg.svg2png(url=sys.argv[1], write_to=sys.argv[2], output_width=int(sys.argv[3]))'
        )
        try:
            import cairosvg  # noqa: F401
            cmd = [sys.executable, '-c', code, str(svg_path), str(out_path), str(OUT_W)]
        except ImportError:
            cmd = ['uvx', '--from', 'cairosvg', '--with', 'cairocffi', 'python', '-c', code, str(svg_path), str(out_path), str(OUT_W)]
        subprocess.run(cmd, env=env, check=True)


def main() -> None:
    tasks = json.loads((ASSETS / 'results.json').read_text(encoding='utf-8'))['tasks']
    assert len(tasks) == 32 and len(positions()) == 32
    svg_text = build_svg(tasks)
    render_png(svg_text, OUT)
    print(f'wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
