import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET
from creator_tools import icons


class IconTests(unittest.TestCase):
    def test_artifacts(self):
        with TemporaryDirectory() as td:
            out = Path(td)/'icons'
            result = icons.build(icons.DEFAULT, out)
            for i in icons.load(icons.DEFAULT):
                icon = ET.parse(out/(i['name']+'.svg')).getroot()
                self.assertEqual(icon.attrib['aria-label'], i['label'])
                self.assertEqual(icon.attrib['stroke'], 'currentColor')
                self.assertIn(f'href="{i["name"]}.svg"', (out/'index.html').read_text())
            self.assertEqual(result['icons'], len(list(out.glob('*.svg'))))
            with self.assertRaises(FileExistsError):
                icons.build(icons.DEFAULT, out)

    def test_invalid_families_leave_no_output(self):
        with TemporaryDirectory() as td:
            spec = Path(td)/'spec'; out = Path(td)/'icons'
            base = icons.load(icons.DEFAULT)[0]
            for data in ([base, base], [dict(base,name='../escape')], [dict(base,path='M 2 2 L 23 25')], [dict(base,path='M 4 4 Q 5')]):
                spec.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    icons.build(spec, out)
                self.assertFalse(out.exists())
