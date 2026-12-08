"""Local, seeded terminal/constellation cover for a personal LinkedIn profile."""
import math
from pathlib import Path
import random
import re
import shutil
import struct
import subprocess

WIDTH, HEIGHT = 1584, 396


def artwork(word, seed):
    word = word.strip()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9 -]{0,13}', word):
        raise ValueError('word must be 1–14 ASCII letters, digits, spaces or hyphens')
    rng = random.Random(seed)
    points = [(x+rng.randint(-38,38), y+rng.randint(-28,28))
              for x in range(960,1750,105) for y in range(-50,500,91)]
    ink = []
    for i,(x,y) in enumerate(points):
        for xx,yy in points[i+1:]:
            dist = math.hypot(xx-x, yy-y)
            if dist < 153:
                alpha = max(.04, (1-dist/220)*.53*min(1,(x-880)/380))
                ink.append(f'<path d="M{x} {y}L{xx} {yy}" opacity="{alpha:.3f}"/>')
    nodes = ''.join(f'<circle cx="{x}" cy="{y}" r="{rng.uniform(1,2.7):.2f}" opacity="{rng.uniform(.24,.62):.2f}"/>' for x,y in points)
    size = min(91, 850//(len(word)+3))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1584" height="396" viewBox="0 0 1584 396"><title>Terminal prompt: {word}</title>
<defs><linearGradient id="ground" x2="1" y2=".18" gradientUnits="objectBoundingBox"><stop stop-color="#050a12"/><stop offset=".6" stop-color="#0c1726"/><stop offset="1" stop-color="#14283a"/></linearGradient></defs>
<rect width="1584" height="396" fill="url(#ground)"/><g fill="none" stroke="#72acd2" stroke-width="1.15">{''.join(ink)}</g><g fill="#a2cde1">{nodes}</g>
<text x="276" y="168" font-family="Helvetica Neue,Arial,sans-serif" font-size="{size}" font-weight="700" letter-spacing="-2" fill="#f2f6fa">&gt; {word}_</text></svg>'''


def build(word, seed, output):
    source = artwork(word, seed)
    tool = shutil.which('rsvg-convert')
    if not tool:
        raise ValueError('PNG export requires rsvg-convert (librsvg) on PATH')
    png = subprocess.run([tool, '--format=png'], input=source.encode(), stdout=subprocess.PIPE, check=True).stdout
    if png[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', png[16:24]) != (WIDTH, HEIGHT) or len(png) >= 8_000_000:
        raise ValueError('Export did not meet the personal cover PNG requirements')
    out = Path(output).expanduser().absolute()
    out.mkdir(parents=True, exist_ok=False)
    (out/'cover.svg').write_text(source, encoding='utf-8')
    (out/'cover.png').write_bytes(png)
    return {'upload':str(out/'cover.png'), 'source':str(out/'cover.svg'), 'pixels':[WIDTH,HEIGHT], 'bytes':len(png)}
