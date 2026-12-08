import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POST = {'slug': 'first', 'title': 'Bread & butter', 'dek': 'A small experiment.',
        'categories': ['tech', 'econ'], 'format': 'lab',
        'sections': [{'heading': 'Inspect', 'text': '<script>not markup</script>'}],
        'interaction': {'prompt': 'Predict the result', 'reveal': 'A < B'}}


class Links(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.hrefs = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag in ('a', 'link'):
            self.hrefs.append(dict(attrs)['href'])


class BlogTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.source = Path(temp.name) / 'site.json'
        self.out = Path(temp.name) / 'site'
        self.spec = {'title': 'Field notes', 'description': 'Reports from the bench.',
                     'categories': {'tech': 'Technology', 'econ': 'Economics', 'other': 'Other'},
                     'posts': [copy.deepcopy(POST)]}

    def build(self):
        from creator_tools.blog import build
        self.source.write_text(json.dumps(self.spec), encoding='utf-8')
        return build(self.source, self.out)

    def cli(self, *flags):
        return subprocess.run([sys.executable, str(ROOT / 'creator.py'), 'blog', 'build',
                               '--input', str(self.source), '--output', str(self.out), *flags],
                              capture_output=True, text=True)

    def test_cli_build(self):
        self.source.write_text(json.dumps(self.spec))
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(Path(json.loads(result.stdout)['index']), self.out / 'index.html')
        self.assertEqual((self.out / 'assets/style.css').read_bytes(),
                         (ROOT / 'templates/blog/style.css').read_bytes())

    def test_signal_map_cli_counts_shared_posts_once_per_pair(self):
        self.spec['categories'].update({'arts': 'Arts & <Craft>'})
        self.spec['posts'] += [dict(POST, slug='second', categories=['econ', 'arts', 'tech'])]
        self.source.write_text(json.dumps(self.spec))
        result = self.cli('--signal-map')
        self.assertEqual(result.returncode, 0, result.stderr)
        home = (self.out / 'index.html').read_text()
        for slug, count in [('tech', 2), ('econ', 2), ('arts', 1), ('other', 0)]:
            self.assertIn(f'data-hub="{slug}"', home)
            self.assertRegex(home, rf'data-hub="{slug}"[^>]*>[^<]*<b>{count}</b>')
        self.assertIn('Arts &amp; &lt;Craft&gt;', home)
        self.assertCountEqual(re.findall(r'data-pair="([^"]+)" data-shared="(\d+)"', home),
                              [('econ tech', '2'), ('arts econ', '1'), ('arts tech', '1')])
        for page in self.out.glob('*/*/index.html'):
            self.assertNotIn('signal-map', page.read_text())

    def test_cross_listed_once_and_all_links_resolve(self):
        self.build()
        article = self.out / 'posts/first/index.html'
        for page in self.out.rglob('*.html'):
            targets = [(page.parent / href).resolve() for href in Links(page.read_text()).hrefs]
            for target in targets:
                self.assertTrue(target.is_relative_to(self.out.resolve()) and target.is_file(), target)
            if page != article:
                expected = 0 if page.parent.name == 'other' else 1
                self.assertEqual(targets.count(article.resolve()), expected)
            else:
                self.assertIn((self.out / 'index.html').resolve(), targets)

    def test_formats_escape_and_reveal(self):
        for fmt in ('explainer', 'brief'):
            self.spec['posts'].append(dict(POST, slug=fmt, format=fmt))
        self.build()
        for slug, marker in [('first', 'Step 1'), ('explainer', 'Mechanism'), ('brief', 'Takeaway')]:
            text = (self.out / 'posts' / slug / 'index.html').read_text()
            self.assertIn(marker, text)
            self.assertNotIn('<script>', text)
            self.assertIn('&lt;script&gt;', text)
            self.assertIn('<details class="activity">', text)
            self.assertIn('Predict the result', text)
            self.assertIn('A &lt; B', text)

    def test_invalid_posts_leave_output_absent(self):
        for key, value in [('slug', '../escape'), ('slug', 'A/B'), ('slug', 'aux'),
                           ('categories', ['unknown']), ('categories', ['tech', 'tech']),
                           ('categories', []), ('format', 'other'), ('sections', []),
                           ('sections', [{'heading': 'X', 'text': 1}]), ('interaction', {}),
                           ('title', '   '), ('dek', False)]:
            with self.subTest(key=key, value=value):
                self.spec['posts'] = [dict(POST, **{key: value})]
                with self.assertRaises(ValueError):
                    self.build()
                self.assertFalse(self.out.exists())

    def test_duplicate_posts(self):
        self.spec['posts'].append(POST)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.build()
        self.assertFalse(self.out.exists())

    def test_cli_duplicate_json_keys(self):
        self.source.write_text(json.dumps(self.spec).replace('"tech": "Technology"',
                                                             '"tech":"A", "tech":"B"'))
        result = self.cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('duplicate', result.stderr)
        self.assertFalse(self.out.exists())

    def test_strata_scales_without_changing_canonical_links(self):
        from creator_tools.blog import build
        self.spec['categories'] = {f'c{i}': f'Desk {i}' for i in range(25)}
        self.spec['posts'] = [dict(POST, slug=f'p{i}', categories=['c0', f'c{1+i%24}']) for i in range(250)]
        self.source.write_text(json.dumps(self.spec))
        build(self.source, self.out, theme='strata')
        home = (self.out/'index.html').read_text()
        self.assertIn('Separate layers', home)
        articles = [h for h in Links(home).hrefs if h.startswith('posts/')]
        self.assertEqual(len(set(articles)), 250)
        for p in self.spec['posts']:
            self.assertTrue((self.out/'posts'/p['slug']/'index.html').is_file())
        self.assertEqual(len(list((self.out/'categories').glob('*/index.html'))), 25)

    def test_existing_output_is_not_modified(self):
        self.out.mkdir()
        marker = self.out / 'index.html'
        marker.write_text('untouched')
        with self.assertRaises(FileExistsError):
            self.build()
        self.assertEqual(list(self.out.iterdir()), [marker])
        self.assertEqual(marker.read_text(), 'untouched')
