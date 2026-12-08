import json
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest

from creator_tools.blog import build
from tests.test_blog import POST


class Listing(HTMLParser):
    """Read navigation and story links separately from decorative/widget links."""
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.cards = []
        self.pager = {}
        self.in_title = False
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'h2':
            self.in_title = 'story-title' in (attrs.get('class') or '').split()
        if tag == 'a':
            target = (self.path.parent / attrs['href']).resolve()
            if self.in_title:
                self.cards.append(target)
            if attrs.get('rel') in ('prev', 'next'):
                self.pager[attrs['rel']] = target

    def handle_endtag(self, tag):
        if tag == 'h2':
            self.in_title = False


class PaginationTests(unittest.TestCase):
    def edition(self, n, **kwargs):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        posts = [dict(POST, slug=f'p{i}', categories=['tech'] + (['econ'] if i % 2 else []))
                 for i in range(n)]
        source = base / 'issue.json'
        source.write_text(json.dumps({'title': 'Bench', 'description': 'Lab notes', 'posts': posts,
                                      'categories': {'tech': 'Tech', 'econ': 'Economics', 'empty': 'Empty'}}))
        build(source, base / 'site', **kwargs)
        return base / 'site'

    def test_listing_chains(self):
        for options in ({}, {'page_size': 7}):
            size = options.get('page_size', 24)
            root = self.edition(49, **options)
            for base, ids in [(root, range(49)), (root/'categories/tech', range(49)),
                              (root/'categories/econ', range(1, 49, 2)), (root/'categories/empty', [])]:
                path = base/'index.html'
                prev = None
                for start in range(0, max(1, len(ids)), size):
                    assert path is not None, 'missing next page'
                    page = Listing(path)
                    self.assertEqual(page.cards, [root/f'posts/p{i}/index.html' for i in ids[start:start+size]])
                    self.assertEqual(page.pager.get('prev'), prev)
                    self.assertFalse((base/'page/1/index.html').exists())
                    if len(ids) > size:
                        self.assertIn(f'{start+1}–{min(start+size, len(ids))} of {len(ids)}', path.read_text())
                        self.assertIn('aria-label="Pagination"', path.read_text())
                    prev, path = path, page.pager.get('next')
                self.assertIsNone(path)

    def test_stack_links_and_finding_scope(self):
        for theme in ('strata-stack', 'strata-stack-light'):
            for n in (24, 25):
                root = self.edition(n, theme=theme, finding_reveal=True)
                home = (root/'index.html').read_text()
                self.assertEqual(home.count('<template>'), 24)
                self.assertEqual('src="assets/stack.js"' in home, n == 24)
                self.assertIn('href="categories/econ/index.html" data-topic="econ"', home)
                if n > 24:
                    self.assertIn('on this page', home.lower())
                    self.assertNotIn('<template>', (root/'page/2/index.html').read_text())
