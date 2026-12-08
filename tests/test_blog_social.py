import json
from pathlib import Path
import tempfile
import unittest
from creator_tools.blog import build


class SocialPublishingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.site = json.loads((Path(__file__).resolve().parents[1]/'examples/blog/site.json').read_text())

    def generate(self):
        source = self.root/'site.json'
        source.write_text(json.dumps(self.site))
        build(source, self.root/'web')
        return (self.root/'web/posts'/self.site['posts'][0]['slug']/'index.html').read_text()

    def test_platform_independent_links_and_canonical_share(self):
        self.site.update(base_url='https://example.org/journal/', social=[{'label':'Our <channel>', 'url':'https://social.example.org/@editor'}])
        self.site['posts'][0]['social'] = [{'label':'LinkedIn discussion', 'url':'https://www.linkedin.com/feed/'}]
        html = self.generate()
        canonical = 'https://example.org/journal/posts/'+self.site['posts'][0]['slug']+'/index.html'
        self.assertIn(f'<link rel="canonical" href="{canonical}">', html)
        self.assertIn('Our &lt;channel&gt;', html)
        self.assertIn('LinkedIn discussion', html)
        self.assertIn('twitter.com/intent/tweet?', html)
        self.assertIn('linkedin.com/sharing/share-offsite/?', html)
        self.assertNotIn('file://', html)

    def test_without_public_root_does_not_share_local_url(self):
        self.assertNotIn('Share this article', self.generate())

    def test_bad_social_url_rejected_before_output(self):
        self.site['posts'][-1]['social'] = [{'label':'Unsafe', 'url':'javascript:0'}]
        with self.assertRaises(ValueError):
            self.generate()
        self.assertFalse((self.root/'web').exists())
