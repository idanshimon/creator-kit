import subprocess
import sys
import unittest
from scripts import context_index as ci


class ContextIndexTests(unittest.TestCase):
    def test_committed_navigation(self):
        subprocess.run([sys.executable, str(ci.ROOT/'scripts/context_index.py'), '--check'], check=True)

    def test_small_entry_point(self):
        self.assertLess((ci.ROOT/'AGENTS.md').stat().st_size, 2500)

    def test_task_routes(self):
        rows = ci.collect()
        for task, path in {'write a LinkedIn post':'skills/blog-creator/SKILL.md',
                'update creator kit workflow':'skills/kit-upgrade/SKILL.md',
                'draw SVG icons':'skills/icon-designer/SKILL.md', 'update creator-kit':'skills/kit-upgrade/SKILL.md',
                'narration with kokoro':'docs/VOICES.md','trim clips':'docs/STUDIO.md',
                'TikTok shorts':'docs/REEL.md','package fabric static hosting':'docs/FABRIC-EXPORT.md'}.items():
            with self.subTest(task=task):
                self.assertEqual(ci.lookup(rows,task)[0], path)
                self.assertLessEqual(len(ci.lookup(rows,task)),3)
        self.assertFalse(ci.lookup(rows,'unobtainium'))
