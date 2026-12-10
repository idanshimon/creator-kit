"""Offline, transcript-guided short suggestions and explicit-pick export."""
import hashlib
import json
import math
import re
from pathlib import Path

from . import editing


def _local(value, name):
    if not isinstance(value, str) or not value or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', value):
        raise ValueError(f'{name} must be a local file path')
    return Path(editing._safe_local_path(str(Path(value).expanduser().absolute()), name))


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def suggest(source, srt, seconds, limit):
    if not 3 <= seconds <= 120 or not 1 <= limit <= 12:
        raise ValueError('seconds must be 3–120 and limit 1–12')
    media = _local(source, 'input')
    captions = _local(srt, 'SRT')
    if captions.suffix.lower() != '.srt' or captions.stat().st_size > 4_000_000:
        raise ValueError('Provide an SRT transcript under 4 MB')
    data = captions.read_bytes()
    meta = editing.probe(str(media))
    if meta['width'] <= 0 or not math.isfinite(meta['duration']) or meta['duration'] <= 0:
        raise ValueError('Input must contain a video with finite duration')
    cues = sorted((c for c in editing.parse_subtitle_cues(data.decode('utf-8-sig'))
                   if c['end'] <= meta['duration']), key=lambda c: (c['start'], c['end']))
    windows = []
    for i, cue in enumerate(cues):
        start = cue['start']
        parts = []
        end = start
        for j in range(i, min(i + 120, len(cues))):
            item = cues[j]
            if item['end'] - start > seconds or (parts and item['start'] - end > 3):
                break
            if item['end'] <= end:
                continue
            parts.append(' '.join(item['text'].split()))
            end = item['end']
            duration = end - start
            if duration >= max(2, seconds * 0.45):
                text = ' '.join(parts)
                before = i == 0 or cues[i - 1]['text'].rstrip().endswith(('.', '!', '?'))
                after = text.endswith(('.', '!', '?'))
                connective = bool(re.match(r'^(and|but|so|because|then)\b', text, re.I))
                score = 3 * duration / seconds + before + after - connective
                windows.append((score, start, end, text))
    picked = []
    for _, start, end, text in sorted(windows, key=lambda w: (-w[0], w[1], -w[2])):
        if any(min(end, c['end']) > max(start, c['start']) for c in picked):
            continue
        picked.append({'id': f'clip-{len(picked) + 1}', 'start': start, 'end': end,
                       'text': text})
        if len(picked) == limit:
            break
    if not picked:
        raise ValueError('No suitable subtitle windows; try another --seconds value or check transcript timestamps')
    return {'version': 1, 'source': str(media), 'srt': str(captions),
            'source_sha256': editing._sha256(media), 'srt_sha256': _digest(data),
            'candidates': picked}


def render(review_path, pick, output, *, profile, music=None, fit='cover', soft=False):
    review = json.loads(_local(review_path, 'review').read_text(encoding='utf-8'))
    if not isinstance(review, dict) or review.get('version') != 1 or not isinstance(review.get('candidates'), list):
        raise ValueError('Expected a version 1 shorts review from shorts suggest')
    found = [c for c in review['candidates'] if isinstance(c, dict) and c.get('id') == pick]
    if len(found) != 1:
        raise ValueError('Choose one unique --pick ID listed in the review')
    source, srt = (_local(review.get(k), k) for k in ('source', 'srt'))
    if editing._sha256(source) != review.get('source_sha256') or editing._sha256(srt) != review.get('srt_sha256'):
        raise ValueError('Source or transcript changed; run shorts suggest again')
    start, end = (found[0].get(k) for k in ('start', 'end'))
    if (type(start) not in (int, float) or type(end) not in (int, float) or
            not (0 <= start < end <= start + 120)):
        raise ValueError('Invalid reviewed timestamps (maximum 120 seconds)')
    plan = {'version': 1, 'clips': [{'path': str(source), 'start': start, 'end': end}],
            'width': 1080, 'height': 1920, 'fit': fit, 'subtitles': str(srt),
            'retime_subtitles': True, 'burn_subtitles': not soft}
    if music:
        plan.update(bgm=music, bgm_duck=True)
    return editing.render(plan, output, profile=profile)
