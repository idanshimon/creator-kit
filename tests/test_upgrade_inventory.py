import tempfile
import unittest
from pathlib import Path
from scripts.upgrade_inventory import component, new_plan, check, inventory


class UpgradeTests(unittest.TestCase):
    def test_all_skills(self):
        groups = inventory()
        for path in (Path(__file__).resolve().parents[1]/'skills').glob('*/SKILL.md'):
            self.assertIn('skills/'+path.parent.name, groups)
        self.assertNotEqual(component('creator_tools/blog.py'), component('creator_tools/icons.py'))

    def test_resolution(self):
        groups = {'skills/foo':['skills/foo/SKILL.md']}
        p = new_plan(groups)
        self.assertTrue(check(p, groups))
        p['model_selection'] = 'test fixture only'; row = p['components']['skills/foo']
        row.update(status='retained', freshness='a', opportunity='b', decision='c', evidence='d')
        self.assertEqual(check(p, groups), [])
        self.assertTrue(check(p, {**groups, 'new':['new/a']}))
        del row['evidence']; self.assertTrue(check(p, groups))
