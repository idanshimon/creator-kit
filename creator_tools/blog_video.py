"""Preflight, copy and render optional offline blog videos (no network I/O)."""
import os
import re
import shutil
import stat
from contextlib import contextmanager, ExitStack
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


@dataclass
class _Plan:
    root: Path
    files: dict  # spec-relative path -> generated basename
    posts: dict  # post slug -> normalized entries, in editorial order


def _text(value, where):
    if not isinstance(value, str) or not value.strip() or '\x00' in value:
        raise ValueError(f'{where}: expected nonblank text')
    value.encode('utf-8')
    return value


@contextmanager
def _directory(path, parent=None, create=False):
    if create:
        try:
            os.mkdir(path, dir_fd=parent)
        except FileExistsError:
            pass
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _source(root, path):
    # Walk from a trusted parent; never follow a checked-then-swapped symlink.
    parts = path.split('/')
    with ExitStack() as stack:
        fd = stack.enter_context(_directory(root))
        for part in parts[:-1]:
            fd = stack.enter_context(_directory(part, fd))
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(parts[-1], flags, dir_fd=fd), 'rb') as src:
            if not stat.S_ISREG(os.fstat(src.fileno()).st_mode):
                raise ValueError(f'{path}: expected a regular file')
            yield src


def _asset(value, extensions, plan, where):
    path = _text(value, where)
    if any(not re.fullmatch(r'[A-Za-z0-9_-][A-Za-z0-9_. -]*', p) for p in path.split('/')):
        raise ValueError(f'{where}: expected a relative local media path')
    ext = Path(path).suffix.lower()
    if ext not in extensions:
        raise ValueError(f'{where}: unsupported extension {ext!r}')
    if path not in plan.files:
        try:
            with _source(plan.root, path) as src:
                if ext == '.vtt':
                    header = src.readline(4096).decode('utf-8-sig').rstrip('\r\n')
                    if not re.fullmatch(r'WEBVTT(?:[ \t].*)?', header):
                        raise ValueError(f'{where}: missing WEBVTT header')
        except OSError as exc:
            raise ValueError(f'{where}: cannot read local file {path!r}') from exc
        plan.files[path] = f'{len(plan.files) + 1}{ext}'
    return plan.files[path]


def _watch_url(value, where):
    url = _text(value, where)
    parts = urlsplit(url)
    if (parts.scheme != 'https' or not parts.hostname or parts.username is not None
            or any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c == '\\' for c in url)):
        raise ValueError(f'{where}: expected an absolute HTTPS watch URL without credentials')
    _ = parts.port  # Reject malformed and out-of-range ports.
    return url


def _entry(item, plan, where):
    if not isinstance(item, dict):
        raise ValueError(f'{where}: expected a video object')
    title = _text(item.get('title'), f'{where}.title')
    if set(item) == {'title', 'url'}:
        return {'title': title, 'url': _watch_url(item['url'], f'{where}.url')}
    if 'src' not in item or set(item) - {'title', 'src', 'poster', 'captions'}:
        raise ValueError(f'{where}: specify title and either url or src (optionally poster, captions)')
    entry = {'title': title, 'src': _asset(item['src'], {'.mp4', '.webm'}, plan, f'{where}.src')}
    if 'poster' in item:
        entry['poster'] = _asset(item['poster'], {'.png', '.jpg', '.jpeg', '.webp'}, plan, f'{where}.poster')
    if 'captions' in item:
        track = item['captions']
        if not isinstance(track, dict) or set(track) != {'src', 'lang', 'label'}:
            raise ValueError(f'{where}.captions: expected src, lang and label')
        lang = _text(track['lang'], f'{where}.captions.lang')
        if not re.fullmatch(r'[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*', lang):
            raise ValueError(f'{where}.captions.lang: expected a language tag such as en-US')
        entry['captions'] = (_asset(track['src'], {'.vtt'}, plan, f'{where}.captions.src'),
                             lang, _text(track['label'], f'{where}.captions.label'))
    return entry


def prepare_videos(site, input_dir):
    """Validate all video declarations without writing output. Site slugs must be unique."""
    plan = _Plan(Path(input_dir).absolute(), {}, {})
    for i, post in enumerate(site['posts']):
        entries = post.get('videos', [])
        if not isinstance(entries, list):
            raise ValueError(f'posts[{i}].videos: expected an array')
        plan.posts[post['slug']] = [_entry(item, plan, f'posts[{i}].videos[{j}]')
                                    for j, item in enumerate(entries)]
    return plan


def copy_videos(plan, out):
    """Copy referenced files once into a fresh output's videos/ directory. Never overwrite."""
    if not plan.files:
        return
    with _directory(out, create=True) as root, _directory('videos', root, create=True) as dest:
        for path, name in plan.files.items():
            with _source(plan.root, path) as src:
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                with os.fdopen(os.open(name, flags, 0o644, dir_fd=dest), 'wb') as target:
                    shutil.copyfileobj(src, target)


def render_videos(post, plan, prefix='../../'):
    """Return the article HTML fragment, using the caller's relative site-root prefix."""
    if not re.fullmatch(r'(?:\.\./)*', prefix):
        raise ValueError('prefix must be empty or a sequence of ../ segments')
    base = prefix + 'videos/'
    fragments = []
    for entry in plan.posts[post['slug']]:
        title = escape(entry['title'])
        if 'url' in entry:
            fragments.append(f'<p><a href="{escape(entry["url"])}" rel="noreferrer">Watch: {title}</a></p>')
            continue
        src = base + entry['src']
        mime = 'video/mp4' if src.endswith('.mp4') else 'video/webm'
        poster = f' poster="{base}{entry["poster"]}"' if 'poster' in entry else ''
        track = ''
        if 'captions' in entry:
            name, lang, label = entry['captions']
            track = f'<track kind="captions" src="{base}{name}" srclang="{lang}" label="{escape(label)}" default>'
        fragments.append(f'<figure><video controls playsinline preload="none" aria-label="{title}"{poster} '
                         f'style="max-width:100%;height:auto"><source src="{src}" type="{mime}">{track}'
                         f'<a href="{src}">Open video: {title}</a></video><figcaption>{title}</figcaption></figure>')
    return '\n'.join(fragments)
