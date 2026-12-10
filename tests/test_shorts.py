import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ShortsTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT/'creator.py'), 'shorts', *map(str,args)], capture_output=True, text=True)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg required')
    def test_review_then_captions_and_vertical_export(self):
        with tempfile.TemporaryDirectory() as temp:
            d = Path(temp)
            source, captions, review, movie = [d/name for name in ('input.mp4','input.srt','review.json','short.mp4')]
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=s=320x180:r=30:d=7','-f','lavfi','-i','sine=d=7','-shortest','-c:v','libx264','-c:a','aac',str(source)],check=True)
            captions.write_text('1\n00:00:02,000 --> 00:00:04,000\nHere is why this matters.\n\n2\n00:00:04,000 --> 00:00:06,000\nThe result is reproducible.\n')
            result = self.run_cli('suggest','--input',source,'--srt',captions,'--seconds',4,'--output',review)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertFalse(movie.exists())
            candidate = json.loads(review.read_text())['candidates'][0]
            self.assertEqual((candidate['start'],candidate['end']),(2,6))
            result = self.run_cli('render','--review',review,'--pick',candidate['id'],'--output',movie,'--profile','draft')
            self.assertEqual(result.returncode,0,result.stderr)
            metadata = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(movie)]))['streams']
            vid = next(s for s in metadata if s['codec_type']=='video')
            self.assertEqual((vid['width'],vid['height']),(360,640))
            self.assertAlmostEqual(float(vid['duration']),4,places=1)
            served = subprocess.check_output(['ffmpeg','-v','error','-i',str(movie),'-map','0:s:0','-f','srt','-'],text=True)
            self.assertIn('00:00:00,000 --> 00:00:02,000',served)
            self.assertIn('The result is reproducible.',served)

    def test_render_requires_explicit_pick(self):
        p = self.run_cli('render','--review','absent.json','--output','none.mp4')
        self.assertNotEqual(p.returncode,0)
        self.assertIn('--pick',p.stderr)
