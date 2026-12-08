"""Generate an offline publication from a plain-text JSON editorial spec."""
import json
import re
from html import escape
from pathlib import Path
from .blog_video import prepare_videos, copy_videos, render_videos
from .blog_social import validate_social, social_links, article_social, social_head

STYLE = Path(__file__).resolve().parents[1] / 'templates/blog/style.css'
# Optional trusted theme directories: layer.css and cover.html (listing artwork).
PLATE_THEMES = ('orrery', 'relief', 'pleat')
THEMES = {'paper': None, **{name: STYLE.parent / name for name in ('strata', 'strata-stack', *PLATE_THEMES)}}
THEMES['strata-stack-light'] = THEMES['strata-stack']  # Same structure and hit targets, different materials.
FORMATS = {'lab': 'Lab', 'explainer': 'Explainer', 'brief': 'Decision brief'}
_RESERVED = {'con', 'prn', 'aux', 'nul', *(f'{p}{i}' for p in ('com', 'lpt') for i in range(1, 10))}


def _unique_keys(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError(f'duplicate JSON key: {name!r}')
        result[name] = value
    return result


def _fields(value, names, location, optional=()):
    if not isinstance(value, dict) or set(value).difference(optional) != set(names.split()):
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
    _fields(site, 'title description categories posts', 'site', ('base_url', 'social'))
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
        _fields(post, 'slug title dek categories format sections interaction', loc, ('social', 'videos'))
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


    validate_social(site)


def _page(site, title, classes, prefix, content, metadata=''):
    brand = escape(site['title'])
    chips = ''.join(f'<a href="{prefix}categories/{slug}/index.html">{escape(label)}</a>'
                    for slug, label in site['categories'].items())
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><link rel="stylesheet" href="{prefix}assets/style.css">{metadata}</head>
<body class="{classes}"><header class="masthead"><a href="{prefix}index.html">{brand}</a>
<nav class="chips" aria-label="Categories">{chips}</nav></header>
<main class="wrap">{content}</main><footer><a href="{prefix}index.html">Back to {brand}</a>{social_links(site, 'Follow')}</footer></body></html>
'''


# Decorative format marks, not charts or claims about a post's measurements.
_MARKS = {
    'lab': '<path d="M4 28h14c6 0 7-17 13-17s6 33 12 33 7-22 14-22h17"/><path class="echo" d="M5 38h14m41-26h13"/>',
    'explainer': '<ellipse cx="39" cy="27" rx="33" ry="10" transform="rotate(-22 39 27)"/><ellipse cx="39" cy="27" rx="14" ry="22" transform="rotate(-22 39 27)"/><circle cx="39" cy="27" r="3"/>',
    'brief': '<path d="m6 22 32-15 33 15-33 15z"/><path class="echo" d="m8 31 30 14 31-14M10 40l28 12 29-12"/>',
}
_ACTIONS = {'lab': 'Explore the lab', 'explainer': 'Read the explainer', 'brief': 'Read the brief'}


def _story_card(post, prefix, number):
    fmt = post['format']
    art = ('<svg class="story-mark" aria-hidden="true" focusable="false" viewBox="0 0 78 54" '
           'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
           + _MARKS[fmt] + '</svg>')
    return (f'<article class="card story-card" data-desks="{" ".join(post["categories"])}"><div class="card-folio">{art}<span>{number:02d}</span></div>'
            f'<p class="story-kind">{FORMATS[fmt]}</p><h2 class="story-title"><a href="{prefix}posts/{post["slug"]}/index.html">'
            f'{escape(post["title"])}</a></h2><p class="story-dek">{escape(post["dek"])}</p>'
            f'<div class="story-foot" aria-hidden="true">{_ACTIONS[fmt]}<svg width="19" height="19" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h15m-6-6 6 6-6 6"/></svg></div></article>')


def _listing(title, description, posts, prefix, label, cover='', finder='', *, offset=0):
    cards = ''.join(_story_card(p, prefix, n) for n, p in enumerate(posts, offset + 1))
    intro = f'<p class="eyebrow">{label}</p><h1>{escape(title)}</h1>'
    if description:
        intro += f'<p class="dek">{escape(description)}</p>'
    if cover:
        intro = f'<header class="cover"><div>{intro}{finder}</div>{cover}</header>'
    elif finder:
        intro += finder
    return intro + '<div class="cards story-index">' + (cards or '<p>No articles yet.</p>') + '</div>'


def _listing_path(base, number):
    return base / ('index.html' if number == 1 else f'page/{number}/index.html')


def _listing_pages(base, title, description, articles, label, page_size, cover='', finder=''):
    total = len(articles)
    pages = max(1, (total + page_size - 1) // page_size)
    for number in range(1, pages + 1):
        path = _listing_path(base, number)
        prefix = '../' * len(path.parent.parts)
        start = (number - 1) * page_size
        end = min(start + page_size, total)
        body = _listing(title, description, articles[start:end], prefix, label,
                        cover if number == 1 else '', finder if number == 1 else '', offset=start)
        page_title = title
        if pages > 1:
            page_title = f'{title} · Page {number} of {pages}'
            controls = []
            for dest, rel, text in [(number - 1, 'prev', 'Previous page'), (number + 1, 'next', 'Next page')]:
                if 1 <= dest <= pages:
                    href = prefix + _listing_path(base, dest).as_posix()
                    controls.append(f'<a href="{href}" rel="{rel}">{text}</a>')
            body += (f'<nav class="chips" aria-label="Pagination"><span>Page {number} of {pages} · '
                     f'Articles {start+1}–{end} of {total}</span> ' + ' '.join(controls) + '</nav>')
        elif total:
            body += f'<p class="meta">Collection total: {total} {"article" if total == 1 else "articles"}</p>'
        yield path, page_title, prefix, body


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


# Decorative micro-interactions: never report simulated signals as live telemetry.
_PLATE_INK = {
    'security': '<g opacity=".55"><circle cx="33" cy="24" r="20"/><circle cx="33" cy="24" r="12"/><path d="M10 24h6m34 0h6M33 1v5m0 36v5"/></g><g class="scan-fan"><path d="M33 24V4a20 20 0 0 1 11 3Z" fill="currentColor" opacity=".32"/><path d="M33 24V4"/></g><circle cx="48" cy="17" r="2.3" fill="currentColor"/><path class="capture" d="M40 14v-4h5m6 0h5v5m0 5v4h-5m-6 0h-5v-4"/>',
    'ai': '<g class="core-field"><ellipse cx="40" cy="24" rx="33" ry="8" opacity=".5"/><g class="gyre"><ellipse cx="40" cy="24" rx="12" ry="21" transform="rotate(50 40 24)"/><ellipse cx="40" cy="24" rx="12" ry="21" transform="rotate(-50 40 24)"/></g><g class="crystal"><path d="m40 11 12 13-12 13-12-13zM28 24h24m-12-13v26"/><circle cx="40" cy="24" r="2.5" fill="currentColor"/></g></g>',
    'decision': '<g class="shard shard-a"><path d="M31 22a10 10 0 0 1 9-15"/><circle cx="31" cy="22" r="2"/></g><g class="shard shard-b"><path d="M40 7a10 10 0 0 1 5 19l5 14H30l5-14-4-4"/><circle cx="45" cy="26" r="2"/></g><path class="doorway" d="M40 19v13m-4-4 4 4 4-4"/>',
    'economics': '<path d="M22 25a7 7 0 1 1 0-14 11 11 0 0 1 21-1 8 8 0 0 1 12 7 5 5 0 0 1-3 9H22Z"/><path class="bolt" d="m38 15-6 8h7l-6 9"/><g stroke-width="1.3"><path opacity=".38" d="M33 32v3H13v6m20-6h27v6m-20-6v8"/><path class="relay" pathLength="1" d="M33 32v3H13v6m20-6h27v6"/></g><g class="ports" fill="currentColor"><circle cx="13" cy="42" r="2.4"/><circle cx="40" cy="43" r="2.4"/><circle cx="60" cy="42" r="2.4"/></g>',
}


def _topic_signal(slug, label):
    words = set(re.findall(r'[a-z0-9]+', (slug+' '+label).lower()))
    for kind, terms in [('security', {'security','cybersecurity','crypto','cryptography'}),
                        ('decision', {'decision','decisions'}),
                        ('economics', {'cloud','economics','econ','finops','pricing'}),
                        ('ai', {'ai','agents','memory','llm','inference'})]:
        if words & terms:
            markup = _PLATE_INK[kind]
            return f'<i aria-hidden="true" data-signal="{kind}"><svg viewBox="0 0 80 48" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{markup}</svg></i>'
    return '<i aria-hidden="true"></i>'


def _topic_plates(site):
    counts = dict.fromkeys(site['categories'], 0)
    for post in site['posts']:
        for slug in post['categories']:
            counts[slug] += 1
    return ''.join(
        f'<a class="topic-plate" href="categories/{slug}/index.html">{_topic_signal(slug, label)}'
        f'<span class="topic-label"><small>SECTION {n:02}</small><strong>{escape(label)}</strong></span>'
        f'<span class="topic-count">{counts[slug]} {"post" if counts[slug] == 1 else "posts"}</span>'
        '<span class="topic-arrow" aria-hidden="true">↗</span></a>'
        for n, (slug, label) in enumerate(site['categories'].items(), 1))


def _stack(site):
    # Four layers per instrument keep every exposed edge reachable at phone widths.
    topics = list(site['categories'].items())
    groups = []
    for start in range(0, len(topics), 4):
        plates, chips = [], []
        for i, (slug, label) in enumerate(topics[start:start+4]):
            attrs = f'href="categories/{slug}/index.html" data-topic="{slug}"'
            number = f'L{start+i+1}'
            signal = _topic_signal(slug, label)
            kind = re.search(r'data-signal="([a-z]+)"', signal)
            swatch = kind[1] if kind else 'other'
            plates.append(f'<a {attrs} class="glass" style="--i:{i};z-index:{4-i}" '
                          f'tabindex="-1" aria-label="{escape(label)}">{signal}'
                          f'<span class="edge-name"><small class="edge-index">{number}</small><span class="edge-title">{escape(label)}</span></span></a>')
            chips.append(f'<a {attrs} class="desk-key" data-ink="{swatch}"><small>{number}</small> {escape(label)}</a>')
        groups.append('<div class="stack-stage" aria-hidden="true">'+''.join(plates)+'</div>'
                      '<nav class="desk-keys" aria-label="Topic filters">'+''.join(chips)+'</nav>')
    return ''.join(groups)


def _finding_panel(posts, paginated=False):
    # Inert DOM templates keep authored findings escaped and out of keyboard navigation.
    items = ''.join(f'<template><p>{escape(p["interaction"]["reveal"])}</p>'
                    f'<a href="posts/{p["slug"]}/index.html">{escape(p["title"])}</a></template>' for p in posts)
    return (f'<aside class="finding" hidden>{items}<button type="button" class="finding-spin">'
            '<svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12c0-4.4 3.6-8 8-8 2.5 0 4.6 1 6.1 2.5M20 12c0 4.4-3.6 8-8 8-2.5 0-4.6-1-6.1-2.5M9 12l3-3 3 3-3 3z"/></svg>'
            '<span>Reveal a Surprising Finding</span>'
            f'<small>{len(posts)} {"POST" if len(posts)==1 else "POSTS"}{" ON THIS PAGE" if paginated else ""}</small></button>'
            '<div class="finding-result" aria-live="polite" aria-atomic="true">Pick a finding from this issue.</div>'
            '</aside><script defer src="assets/finding.js"></script>')


def build(input_path, output_dir, *, theme='paper', finding_reveal=False, page_size=24):
    """Validate a local JSON file, build into a new directory and return a JSON-ready receipt."""
    site = json.loads(Path(input_path).read_text(encoding='utf-8'), object_pairs_hook=_unique_keys)
    validate(site)
    videos = prepare_videos(site, Path(input_path).parent)
    if theme not in THEMES:
        raise ValueError(f'Unknown blog theme: {theme}')
    if type(page_size) is not int or page_size < 1:
        raise ValueError('page_size must be a positive integer')
    posts = site['posts']
    paginated = len(posts) > page_size
    stack_theme = theme in ('strata-stack', 'strata-stack-light')
    css = STYLE.read_bytes()
    cover = ''
    if stack_theme:
        css += b'\n' + (THEMES['strata']/'layer.css').read_bytes()
    if theme in PLATE_THEMES:
        css += b'\n' + (STYLE.parent/'plate-layout.css').read_bytes()
    if theme_dir := THEMES[theme]:
        css += b'\n' + (theme_dir/'layer.css').read_bytes()
        template = 'archive-cover.html' if stack_theme and paginated else 'cover.html'
        cover = (theme_dir/template).read_text(encoding='utf-8')
        if theme in PLATE_THEMES:
            links = ''.join(f'<a href="categories/{slug}/index.html"><small>{n:02}</small> {escape(label)}</a>'
                            for n, (slug, label) in enumerate(site['categories'].items(), 1))
            cover = cover.replace('@@DESKS@@', links)
        if '@@TOPICS@@' in cover:
            cover = cover.replace('@@TOPICS@@', _topic_plates(site))
        if stack_theme:
            cover = cover.replace('@@STACK@@', _stack(site)).replace('@@COUNT@@', str(len(site['posts'])))
    finder = ''
    if finding_reveal and site['posts']:
        widget = STYLE.parent/'components'/'finding-reveal'
        css += b'\n' + (widget/'style.css').read_bytes()
        # Front-page discovery draws only from that page's cards, never a hidden site-wide deck.
        finder = _finding_panel(posts[:page_size], paginated)
        script = (widget/'finding.js').read_bytes()
    if theme == 'strata-stack-light':
        css += b'\n' + (theme_dir/'daylight.css').read_bytes()
    out = Path(output_dir).expanduser().absolute()
    desks = site['categories']
    out.mkdir(parents=True, exist_ok=False)
    copy_videos(videos, out)

    def write_page(path, title, classes, prefix, body, metadata=''):
        target = out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8') as stream:
            stream.write(_page(site, title, classes, prefix, body, metadata))

    (out / 'assets').mkdir()
    (out / 'assets/style.css').write_bytes(css)
    if stack_theme and not paginated:
        (out/'assets/stack.js').write_bytes((theme_dir/'stack.js').read_bytes())
    if finder:
        (out/'assets/finding.js').write_bytes(script)
    for path, title, prefix, body in _listing_pages(Path(), site['title'], site['description'], posts,
                                                   'Publication', page_size, cover, finder):
        write_page(path, title, 'home', prefix, body)
    by_category = {slug: [] for slug in desks}
    for post in posts:
        for slug in post['categories']:
            by_category[slug].append(post)
    for slug, label in desks.items():
        for path, title, prefix, body in _listing_pages(Path('categories')/slug, label, '', by_category[slug],
                                                       'Category archive', page_size):
            write_page(path, title, 'archive', prefix, body)
    for post in posts:
        write_page(f'posts/{post["slug"]}/index.html', post['title'], 'article ' + post['format'],
                   '../../', _article(post, desks) + render_videos(post, videos) + article_social(site, post), social_head(site, post))
    return {'index': str(out / 'index.html'), 'categories': len(desks), 'posts': len(posts)}
