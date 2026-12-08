"""Exercise the module output, not the blog CLI. No internet or third-party test driver."""
import functools
import json
import os
import queue
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from creator_tools.blog_video import copy_videos, prepare_videos, render_videos


ROOT = Path(__file__).resolve().parents[1]
CHROME = (os.environ.get('CHROME_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
          or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
PROBE = '''<script>
(async () => {
  const results = [];
  try {
    for (const v of document.querySelectorAll('video')) {
      const ended = new Promise(resolve => v.addEventListener('ended', resolve, {once:true}));
      await v.play();
      await ended;
      results.push([v.currentTime, v.videoWidth, v.getVideoPlaybackQuality().totalVideoFrames,
                    v.textTracks[0].cues[0].text]);
    }
  } catch (e) { results.push(String(e)); }
  await fetch('/result', {method:'POST', body:JSON.stringify(results)});
})();
</script>'''


class Playback(unittest.TestCase):
    @unittest.skipUnless(shutil.which('ffmpeg') and Path(CHROME).is_file(), 'requires ffmpeg and Chrome/Chromium')
    def test_synthetic_mp4_and_webm_play_to_end_with_captions(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            root = Path(temp)
            post = {'slug': 'demo', 'videos': []}
            (root / 'captions.vtt').write_text('WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nColor bars\n')
            for ext, codec in [('mp4', 'libx264'), ('webm', 'libvpx')]:
                name = 'bars.' + ext
                subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-f', 'lavfi', '-i',
                                'testsrc2=size=96x64:rate=10', '-t', '1', '-c:v', codec, str(root / name)],
                               check=True, timeout=30)
                post['videos'].append({'src': name, 'title': 'Pattern ' + ext,
                                       'captions': {'src': 'captions.vtt', 'lang': 'en', 'label': 'English'}})
            site = root / 'site'
            plan = prepare_videos({'posts': [post]}, root)
            copy_videos(plan, site)
            article = site / 'posts/demo'
            article.mkdir(parents=True)
            (article / 'index.html').write_text('<!doctype html><meta charset=utf-8>' + render_videos(post, plan) + PROBE)
            reports = queue.Queue()

            class Handler(SimpleHTTPRequestHandler):
                def do_POST(self):
                    if self.path != '/result':
                        return self.send_error(404)
                    body = self.rfile.read(int(self.headers['Content-Length']))
                    self.send_response(204)
                    self.end_headers()
                    reports.put(json.loads(body))

                def log_message(self, format, *args):
                    pass

            handler = functools.partial(Handler, directory=str(site))
            with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
                worker = threading.Thread(target=server.serve_forever, daemon=True)
                worker.start()
                try:
                    url = f'http://127.0.0.1:{server.server_port}/posts/demo/'
                    flags = ['--headless', '--disable-background-networking', '--no-first-run', '--no-proxy-server',
                             '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1',
                             '--autoplay-policy=no-user-gesture-required', f'--user-data-dir={root / "profile"}']
                    with subprocess.Popen([CHROME, *flags, url], stderr=subprocess.DEVNULL) as browser:
                        try:
                            result = reports.get(timeout=30)
                        finally:
                            browser.terminate()
                            try:
                                browser.wait(timeout=10)
                            except subprocess.TimeoutExpired:
                                browser.kill()
                finally:
                    server.shutdown()
                    worker.join()
            self.assertEqual(len(result), 2, result)
            for elapsed, width, frames, cue in result:
                self.assertGreaterEqual(elapsed, 0.9)
                self.assertEqual(width, 96)
                self.assertGreater(frames, 1)
                self.assertEqual(cue, 'Color bars')
