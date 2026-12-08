"""Draw original stroke icons from a small, offline path vocabulary."""
from html import escape
import json
from pathlib import Path
import re

DEFAULT = Path(__file__).resolve().parents[1] / 'examples/icons/pressline.json'
ARITY = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'Q': 4, 'C': 6, 'Z': 0}


def load(path):
    icons = json.loads(Path(path).read_text(encoding='utf8'))
    if not isinstance(icons, list) or not icons:
        raise ValueError('Expected a non-empty array of icons')
    seen = set()
    for i in icons:
        if not isinstance(i, dict) or set(i) != {'name','category','label','path'} or not all(isinstance(v,str) for v in i.values()):
            raise ValueError('Each icon needs name, category, label and path strings')
        if not all(re.fullmatch(r'[a-z][a-z0-9-]{0,63}', i[k]) for k in ('name','category')) or i['name'] in seen:
            raise ValueError('Use unique lowercase icon names and slug-like categories')
        seen.add(i['name'])
        if not i['label'].strip() or not all(c.isprintable() for c in i['label']):
            raise ValueError('Expected a printable label')
        tokens = i['path'].split()
        if not tokens or tokens[0] != 'M' or not any(c in tokens for c in 'LHVQC'):
            raise ValueError('Path must start with M and draw at least one segment')
        n = 0
        while n < len(tokens):
            cmd = tokens[n]; n += 1
            if cmd not in ARITY:
                raise ValueError(f'Unsupported command: {cmd}')
            pts = tokens[n:n+ARITY[cmd]]; n += ARITY[cmd]
            if len(pts) != ARITY[cmd] or not all(re.fullmatch(r'\d+(?:\.\d+)?', p) and 2 <= float(p) <= 22 for p in pts):
                raise ValueError(f'{cmd} needs {ARITY[cmd]} space-separated coordinates in [2,22]')
    return icons


def svg(icon, size=24, decorative=False):
    a11y = 'aria-hidden="true"' if decorative else f'role="img" aria-label="{escape(icon["label"], quote=True)}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'{a11y} focusable="false" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round"><path d="{escape(icon["path"], quote=True)}"/></svg>')


def build(spec, output):
    icons = load(spec)
    out = Path(output); out.mkdir(parents=True, exist_ok=False)
    groups = {}
    for i in icons:
        (out / (i['name']+'.svg')).write_text(svg(i)+'\n', encoding='utf8')
        samples = ''.join(svg(i, s, True) for s in (16,20,24,32))
        groups.setdefault(i['category'], []).append(f'<article><div>{samples}</div><div class="night">{samples}</div><a href="{i["name"]}.svg">{escape(i["label"])}</a></article>')
    cards = ''.join(f'<section><h2>{c.title()}</h2><div class="tiles">{"".join(items)}</div></section>' for c,items in groups.items())
    css = '''*{box-sizing:border-box}body{margin:0 auto;padding:24px;max-width:1150px;background:#f6f4ee;color:#192f34;font:16px/1.5 system-ui}h1{font:500 clamp(36px,6vw,68px)/1.05 Georgia,serif;margin:12px 0}h2{font-size:15px;letter-spacing:.08em;text-transform:uppercase}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:18px}.tiles{display:grid;gap:8px}article{border:1px solid #c6cbc4;border-radius:10px;overflow:hidden;background:#fff}article div{display:flex;align-items:center;justify-content:space-around;height:44px}.night{background:#192f34;color:#eef6eb}a{display:block;color:#17564e;padding:9px 16px;font-weight:600}a:focus-visible{outline:3px solid #cf7048;outline-offset:-3px}'''
    (out/'index.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Icon proof sheet</title><style>{css}</style><header>CREATOR KIT / SPECIMEN<h1>Icon proof sheet</h1><p>16 · 20 · 24 · 32 px, on paper and ink. Select a name to open its SVG.</p></header><main class="grid">{cards}</main></html>', encoding='utf8')
    return {'icons': len(icons), 'categories': len(groups), 'preview': str(out/'index.html')}
