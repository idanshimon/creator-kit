import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from creator_tools import blog_video as video


ROOT = Path(__file__).resolve().parents[1]


class Tags(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.tags = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def all(self, name):
        return [attrs for tag, attrs in self.tags if tag == name]


class BlogVideo(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.inputs = self.root / 'input'
        self.inputs.mkdir()
        self.out = self.root / 'site'
        self.post: dict = {'slug': 'one'}
        self.site = {'posts': [self.post]}

    def prepare(self):
        return video.prepare_videos(self.site, self.inputs)

    def test_absent_and_empty(self):
        for p in ({}, {'videos': []}):
            self.post.update(p)
            plan = self.prepare()
            self.assertEqual(video.render_videos(self.post, plan), '')
            video.copy_videos(plan, self.out)
            self.assertFalse(self.out.exists())

    def test_shared_local_assets_and_markup(self):
        for name in ('media/demo.MP4', 'other/demo.MP4', 'pic.webp', 'subtitles.vtt'):
            path = self.inputs / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b'WEBVTT\n\n' if name.endswith('.vtt') else name.encode())
        local = {'src': 'media/demo.MP4', 'title': 'A <demo> "clip"', 'poster': 'pic.webp',
                 'captions': {'src': 'subtitles.vtt', 'lang': 'en-US', 'label': 'English'}}
        self.post['videos'] = [local, dict(local, src='other/demo.MP4')]
        self.site['posts'].append({'slug': 'two', 'videos': [local]})
        plan = self.prepare()
        self.assertFalse(self.out.exists())
        video.copy_videos(plan, self.out)
        files = [p for p in self.out.rglob('*') if p.is_file()]
        self.assertCountEqual([p.read_bytes() for p in files],
                              [p.read_bytes() for p in self.inputs.rglob('*') if p.is_file()])
        html = video.render_videos(self.post, plan, prefix='')
        tags = Tags(html)
        self.assertNotIn('<demo>', html)
        self.assertEqual(len(tags.all('video')), 2)
        for player, track, source in zip(tags.all('video'), tags.all('track'), tags.all('source')):
            self.assertIn('controls', player)
            self.assertNotIn('autoplay', player)
            self.assertEqual(player['aria-label'], local['title'])
            self.assertEqual((self.out / player['poster']).read_bytes(), b'pic.webp')
            self.assertEqual(track['srclang'], 'en-US')
            self.assertEqual(track['kind'], 'captions')
            self.assertEqual(track['label'], 'English')
            self.assertTrue((self.out / track['src']).is_file())
            self.assertEqual(source['type'], 'video/mp4')
        self.assertEqual([(self.out / s['src']).read_bytes() for s in tags.all('source')],
                         [b'media/demo.MP4', b'other/demo.MP4'])

    def test_external_links_only(self):
        urls = ['https://youtu.be/abcdef', 'https://vimeo.com/123', 'https://media.example/watch?a=1&b=2']
        self.post['videos'] = [{'title': 'Watch <this>', 'url': url} for url in urls]
        plan = self.prepare()
        tags = Tags(video.render_videos(self.post, plan))
        self.assertEqual([a['href'] for a in tags.all('a')], urls)
        self.assertFalse(any('src' in a or tag == 'iframe' for tag, a in tags.tags))
        video.copy_videos(plan, self.out)
        self.assertFalse(self.out.exists())

    def test_reject_invalid_entries_before_output(self):
        (self.inputs / 'ok.webm').write_bytes(b'test')
        (self.inputs / 'bad.vtt').write_text('not a track')
        local = {'src': 'ok.webm', 'title': 'Demo'}
        bad = [None, {}, [None], [{}], [dict(local, title=' ')], [dict(local, embed=True)],
               [dict(local, url='https://vimeo.com/1')], [dict(local, poster='ok.webm')],
               [dict(local, captions={})], [dict(local, captions={'src':'bad.vtt','lang':'en','label':'English'})]]
        bad += [[dict(local, src=p)] for p in ('../ok.webm', '/ok.webm', 'C:\\ok.webm', 'https://host/ok.webm', 'missing.mp4', 'x.mov')]
        bad += [[{'url': u, 'title': 'Demo'}] for u in ('http://host/watch', '//host/watch', 'javascript:foo',
                 'https:///empty', 'https://person@host/', 'https://bad\\host/', 'https://bad host/', 'https://host:99999/')]
        for videos in bad:
            with self.subTest(videos=videos), self.assertRaises(ValueError):
                self.post['videos'] = videos
                self.prepare()
        self.assertFalse(self.out.exists())

    def test_existing_destination_is_never_followed_or_overwritten(self):
        (self.inputs / 'demo.mp4').write_bytes(b'clip')
        self.post['videos'] = [{'title': 'Demo', 'src': 'demo.mp4'}]
        plan = self.prepare()
        dest = self.out / Tags(video.render_videos(self.post, plan, '')).all('source')[0]['src']
        self.out.mkdir()
        outside = self.root / 'private'
        outside.mkdir()
        dest.parent.symlink_to(outside)
        with self.assertRaises(OSError):
            video.copy_videos(plan, self.out)
        self.assertEqual(list(outside.iterdir()), [])
        dest.parent.unlink()
        dest.parent.mkdir()
        marker = outside / 'untouched'
        marker.write_bytes(b'private')
        dest.symlink_to(marker)
        with self.assertRaises(FileExistsError):
            video.copy_videos(plan, self.out)
        self.assertEqual(marker.read_bytes(), b'private')
        dest.unlink()
        dest.write_bytes(b'original')
        with self.assertRaises(FileExistsError):
            video.copy_videos(plan, self.out)
        self.assertEqual(dest.read_bytes(), b'original')

    def test_symlinks_at_prepare_and_copy(self):
        folder = self.inputs / 'media'
        folder.mkdir()
        src = folder / 'a.mp4'
        src.write_bytes(b'original')
        (self.inputs / 'alias').symlink_to(folder)
        (self.inputs / 'alias.mp4').symlink_to(src)
        for path in ('alias/a.mp4', 'alias.mp4'):
            self.post['videos'] = [{'src': path, 'title': 'Demo'}]
            with self.assertRaises(ValueError):
                self.prepare()
        self.post['videos'][0]['src'] = 'media/a.mp4'
        plan = self.prepare()
        outside = self.root / 'outside'
        outside.mkdir()
        self.out.symlink_to(outside)
        with self.assertRaises((ValueError, OSError)):
            video.copy_videos(plan, self.out)
        self.assertEqual(list(outside.iterdir()), [])
        self.out.unlink()
        folder.rename(outside / 'moved')
        folder.symlink_to(outside / 'moved')
        with self.assertRaises((ValueError, OSError)):
            video.copy_videos(plan, self.out)
        self.assertFalse(any(p.is_file() for p in self.out.rglob('*')))
