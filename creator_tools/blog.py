"""Generate an offline publication from a plain-text JSON editorial spec."""
import json
import re
from html import escape
from pathlib import Path

STYLE = Path(__file__).resolve().parents[1] / 'templates/blog/style.css'
# Optional trusted theme directories: layer.css and cover.html (listing artwork).
PLATE_THEMES = ('orrery', 'relief', 'pleat')
THEMES = {'paper': None, **{name: STYLE.parent / name for name in ('strata', *PLATE_THEMES)}}
FORMATS = {'lab': 'Lab', 'explainer': 'Explainer', 'brief': 'Decision brief'}
_RESERVED = {'con', 'prn', 'aux', 'nul', *(f'{p}{i}' for p in ('com', 'lpt') for i in range(1, 10))}


def _unique_keys(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f'duplicate JSON key: {name!r}')
        result[name] = value
    return result


def _fields(value, names, location):
    if not isinstance(value, dict) or set(value) != set(names.split()):
        raise ValueError(f'{location} must be an object with fields: {names}')


def _text(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{location} must contain nonblank text')
    value.encode('utf-8')  # Reject unpaired JSON surrogate escapes before writing any output.


def _slug(value, location):
    if (not isinstance(value, str) or len(value) > 255 or value in _RESERVED
            or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', value)):
        raise ValueError(f'{location}: unsafe slug {value!r}; use lowercase words separated by hyphens')


def validate(site):
    """Reject malformed content, ambiguous references and unsafe path segments."""
    _fields(site, 'title description categories posts', 'site')
    _text(site['title'], 'title')
    _text(site['description'], 'description')
    desks = site['categories']
    if not isinstance(desks, dict) or not desks:
        raise ValueError('categories must map one or more slugs to labels')
    for slug, label in desks.items():
        _slug(slug, 'categories')
        _text(label, f'categories.{slug}')
    if not isinstance(site['posts'], list):
        raise ValueError('posts must be an array')
    seen = set()
    for i, post in enumerate(site['posts']):
        loc = f'posts[{i}]'
        _fields(post, 'slug title dek categories format sections interaction', loc)
        slug = post['slug']
        _slug(slug, loc)
        if slug in seen:
            raise ValueError(f'{loc}: duplicate post slug {slug!r}')
        seen.add(slug)
        for key in ('title', 'dek', 'format'):
            _text(post[key], f'{loc}.{key}')
        if post['format'] not in FORMATS:
            raise ValueError(f'{loc}.format must be lab, explainer or brief')
        cats = post['categories']
        if not isinstance(cats, list) or not cats or any(not isinstance(c, str) or c not in desks for c in cats):
            raise ValueError(f'{loc}.categories must list declared category slugs')
        if len(set(cats)) != len(cats):
            raise ValueError(f'{loc}.categories contains duplicate entries')
        if not isinstance(post['sections'], list) or not post['sections']:
            raise ValueError(f'{loc}.sections must contain at least one section')
        for j, section in enumerate(post['sections']):
            section_loc = f'{loc}.sections[{j}]'
            _fields(section, 'heading text', section_loc)
            for key in ('heading', 'text'):
                _text(section[key], f'{section_loc}.{key}')
        _fields(post['interaction'], 'prompt reveal', f'{loc}.interaction')
        for key in ('prompt', 'reveal'):
            _text(post['interaction'][key], f'{loc}.interaction.{key}')


def _page(site, title, classes, prefix, content):
    brand = escape(site['title'])
    chips = ''.join(f'<a href="{prefix}categories/{slug}/index.html">{escape(label)}</a>'
                    for slug, label in site['categories'].items())
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><link rel="stylesheet" href="{prefix}assets/style.css"></head>
<body class="{classes}"><header class="masthead"><a href="{prefix}index.html">{brand}</a>
<nav class="chips" aria-label="Categories">{chips}</nav></header>
<main class="wrap">{content}</main><footer><a href="{prefix}index.html">Back to {brand}</a></footer></body></html>
'''


def _listing(title, description, posts, prefix, label, cover='', finder=''):
    cards = ''.join(f'<article class="card"><p class="eyebrow">{FORMATS[p["format"]]}</p>'
                    f'<h2><a href="{prefix}posts/{p["slug"]}/index.html">{escape(p["title"])}</a></h2>'
                    f'<p>{escape(p["dek"])}</p></article>' for p in posts)
    intro = f'<p class="eyebrow">{label}</p><h1>{escape(title)}</h1>'
    if description:
        intro += f'<p class="dek">{escape(description)}</p>'
    if cover:
        intro = f'<header class="cover"><div>{intro}{finder}</div>{cover}</header>'
    elif finder:
        intro += finder
    return intro + '<div class="cards">' + (cards or '<p>No articles yet.</p>') + '</div>'


def _article(post, categories):
    fmt = post['format']
    labels = ' · '.join(escape(categories[c]) for c in post['categories'])
    body = [f'<article class="prose"><header><p class="eyebrow">{FORMATS[fmt]} · {labels}</p>',
            f'<h1>{escape(post["title"])}</h1>']
    if fmt == 'brief':
        body.append('<p class="eyebrow">Takeaway</p>')
    body.append(f'<p class="dek">{escape(post["dek"])}</p></header>')
    if fmt == 'explainer':
        body.append('<p class="eyebrow">Mechanism explained</p>')
    for i, section in enumerate(post['sections'], 1):
        step = f'<span class="step">Step {i} · </span>' if fmt == 'lab' else ''
        body.append(f'<section><h2>{step}{escape(section["heading"])}</h2>'
                    f'<p>{escape(section["text"])}</p></section>')
    activity = post['interaction']
    body.append(f'<details class="activity"><summary>Explore: {escape(activity["prompt"])}</summary>'
                f'<p>{escape(activity["reveal"])}</p></details></article>')
    return '\n'.join(body)


def _finding_panel(posts):
    # Inert DOM templates keep authored findings escaped and out of keyboard navigation.
    items = ''.join(f'<template><p>{escape(p["interaction"]["reveal"])}</p>'
                    f'<a href="posts/{p["slug"]}/index.html">{escape(p["title"])}</a></template>' for p in posts)
    return (f'<aside class="finding" hidden>{items}<button type="button" class="finding-spin">'
            '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12c0-4.4 3.6-8 8-8 2.5 0 4.6 1 6.1 2.5M20 12c0 4.4-3.6 8-8 8-2.5 0-4.6-1-6.1-2.5M9 12l3-3 3 3-3 3z"/></svg>'
            '<span>Reveal a Surprising Finding</span>'
            f'<small>{len(posts)} {"POST" if len(posts)==1 else "POSTS"}</small></button>'
            '<div class="finding-result" aria-live="polite" aria-atomic="true">Pick a finding from this issue.</div>'
            '</aside><script defer src="assets/finding.js"></script>')


def build(input_path, output_dir, *, theme='paper', finding_reveal=False):
    """Validate a local JSON file, build into a new directory and return a JSON-ready receipt."""
    site = json.loads(Path(input_path).read_text(encoding='utf-8'), object_pairs_hook=_unique_keys)
    validate(site)
    if theme not in THEMES:
        raise ValueError(f'Unknown blog theme: {theme}')
    css = STYLE.read_bytes()
    cover = ''
    if theme in PLATE_THEMES:
        css += b'\n' + (STYLE.parent/'plate-layout.css').read_bytes()
    if theme_dir := THEMES[theme]:
        css += b'\n' + (theme_dir/'layer.css').read_bytes()
        cover = (theme_dir/'cover.html').read_text(encoding='utf-8')
    finder = ''
    if finding_reveal and site['posts']:
        widget = STYLE.parent/'components'/'finding-reveal'
        css += b'\n' + (widget/'style.css').read_bytes()
        finder = _finding_panel(site['posts'])
        script = (widget/'finding.js').read_bytes()
    out = Path(output_dir).expanduser().absolute()
    posts = site['posts']
    desks = site['categories']
    out.mkdir(parents=True, exist_ok=False)

    def write_page(path, title, classes, prefix, body):
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8') as stream:
            stream.write(_page(site, title, classes, prefix, body))

    (out / 'assets').mkdir()
    (out / 'assets/style.css').write_bytes(css)
    if finder:
        (out/'assets/finding.js').write_bytes(script)
    write_page('index.html', site['title'], 'home', '',
               _listing(site['title'], site['description'], posts, '', 'Publication', cover, finder))
    by_category = {slug: [] for slug in desks}
    for post in posts:
        for slug in post['categories']:
            by_category[slug].append(post)
    for slug, label in desks.items():
        articles = by_category[slug]
        write_page(f'categories/{slug}/index.html', label, 'archive', '../../',
                   _listing(label, '', articles, '../../', 'Category archive'))
    for post in posts:
        write_page(f'posts/{post["slug"]}/index.html', post['title'], 'article ' + post['format'],
                   '../../', _article(post, desks))
    return {'index': str(out / 'index.html'), 'categories': len(desks), 'posts': len(posts)}
