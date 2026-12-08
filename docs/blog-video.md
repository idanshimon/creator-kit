# Video on blog posts

A post can omit `videos` or set it to `[]` for no video markup. Otherwise, supply an array in reading order. Give every entry a nonblank, descriptive `title`; this becomes the visible player caption and accessible name, or the text of the watch link.

```json
{
  "videos": [
    {
      "title": "How the pressure gauge responds",
      "src": "media/gauge.mp4",
      "poster": "media/gauge.webp",
      "captions": {"src": "media/gauge.vtt", "lang": "en-US", "label": "English"}
    },
    {"title": "The gauge in slow motion", "src": "media/slow-motion.webm"},
    {"title": "Full workshop on Vimeo", "url": "https://vimeo.com/123456789"}
  ]
}
```

- **Local player:** `title` and `src` are required. The source must have an `.mp4` or `.webm` extension. Optional `poster` accepts `.png`, `.jpg`, `.jpeg` or `.webp`. Optional `captions` describes one default WebVTT track: all three keys are required. `lang` starts with 2–8 ASCII letters and can have hyphen-separated subtags of 1–8 ASCII letters or digits. Use an actual language tag and a reader-facing label. Include captions for speech and meaningful sounds. The player uses native controls and does not autoplay.
- **External watch link:** `title` and `url` only. Use an absolute HTTPS watch-page URL, without credentials, for YouTube, Vimeo or another platform. No iframe, remote thumbnail, API lookup, player SDK or remote source is generated. The link needs internet only if a reader follows it. Neither entry form accepts extra fields.
- **Paths:** use slash-separated paths relative to the input JSON's directory. Each segment starts with an ASCII letter, digit, `_` or `-`; subsequent characters may also include spaces and dots. Extensions are case-insensitive. Paths must lead to regular files, never symlinks. No absolute paths, `..`, hidden components, URLs, query strings or backslashes. Only explicitly referenced files are copied. Reuse the same path across posts to share one output asset.
- **Validation limits:** preparation checks readability, extensions and the `WEBVTT` header, not codecs, poster pixels or caption timings. Use a browser-supported codec and test your actual files. For reliable caption loading offline, serve the generated directory on loopback; some browsers restrict text tracks opened directly from `file:` URLs.

## Builder API

```python
from creator_tools.blog_video import prepare_videos, copy_videos, render_videos

# After ordinary site validation (including unique post slugs), before creating output:
plan = prepare_videos(site, input_path.parent)
# During the build, once per site:
copy_videos(plan, out)
# Insert into each posts/<slug>/index.html:
article_video_html = render_videos(post, plan, prefix='../../')
```

The parent validator must allow the optional `videos` key. `prepare_videos` returns an opaque plan and raises `ValueError` for invalid video declarations without writing anything. `copy_videos` returns `None`; it uses `out/videos/` and never overwrites existing files. Supply a fresh build directory under an existing trusted parent. Keep inputs stable between preparation and copy. An I/O error can leave an incomplete build; discard it rather than publishing it. Local copying uses POSIX directory descriptors and no-follow opens. External-only and empty plans do not create a media directory. `render_videos` returns escaped HTML; `prefix` is the path from the article to the site root (empty or repeated `../`).

## Run the offline checks

```sh
python3 -m unittest -v tests.test_blog_video tests.test_blog_video_playback
```

The playback test generates one-second synthetic H.264 MP4 and VP8 WebM clips with FFmpeg (`libx264`, `libvpx`), copies them via the API, and serves the rendered article on `127.0.0.1`. Headless Chrome must reach `ended` for both clips, report decoded frames and load an actual caption cue. No hosted media, binary fixtures or public server are needed. Set `CHROME_PATH` if Chrome/Chromium is not detected; the playback test skips when the browser or FFmpeg is absent.
