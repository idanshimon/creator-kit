from pathlib import Path
import shutil
import tempfile
import unittest
from creator_tools.linkedin_cover import artwork, build


class LinkedInCoverTests(unittest.TestCase):
    def test_seed_and_copy(self):
        self.assertEqual(artwork('execute', 17), artwork('execute', 17))
        self.assertNotEqual(artwork('execute', 17), artwork('execute', 18))
        self.assertIn('&gt; execute_', artwork('execute', 17))
        for bad in ['', '<image/>', 'a'*15]:
            with self.assertRaises(ValueError):
                artwork(bad, 17)

    @unittest.skipUnless(shutil.which('rsvg-convert'), 'librsvg is optional')
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/'cover'
            result = build('ship', 3, out)
            self.assertEqual(result['pixels'], [1584,396])
            self.assertLess(Path(result['upload']).stat().st_size, 8_000_000)
            with self.assertRaises(FileExistsError):
                build('ship', 4, out)
