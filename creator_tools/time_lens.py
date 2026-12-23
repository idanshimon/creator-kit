"""Time Lens: many items over time, explored with one shared time cursor.

Input: a typed JSON spec (periods, metrics, items). Output: one offline HTML page where
  * a map places every item by two metrics, sized by a third and coloured by its score,
  * a lens reads the selected item in plain words, and
  * a history chart shows it period by period, alone or against two others.
Moving the cursor moves all three. A sortable table keeps the complete record.

Rules kept here:
  * Missing is null, never zero. Gaps stay visible and are never interpolated into data.
  * Question matches, changes and counts are derived here from the same values the page draws.
  * An expected range is drawn only for the period right after the last one, apart from actuals.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import re
from pathlib import Path

from creator_tools import styles

ASSETS = Path(__file__).resolve().parent.parent / "templates" / "time-lens"
TONES = ("stable", "system", "atRisk", "concerning", "critical", "human", "accent")
OPS = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, "<": lambda a, b: a < b}
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}")


def _obj(v, where):
    if not isinstance(v, dict):
        raise ValueError(f"{where} must be an object")
    return v


def _text(v, where, limit=400):
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{where} must be nonempty text")
    if len(v) > limit:
        raise ValueError(f"{where} is longer than {limit} characters")
    return v.strip()


def _num(v, where):
    if type(v) not in (int, float) or not math.isfinite(v):
        raise ValueError(f"{where} must be a finite number")
    return v


def _pair(v, where):
    if not isinstance(v, list) or len(v) != 2:
        raise ValueError(f"{where} must be [low, high]")
    lo, hi = _num(v[0], where), _num(v[1], where)
    if lo > hi:
        raise ValueError(f"{where}: low is above high")
    return [lo, hi]


def _unique(rows, where, least, most):
    if not isinstance(rows, list) or not least <= len(rows) <= most:
        raise ValueError(f"{where} needs {least} to {most} entries")
    seen = set()
    for i, row in enumerate(rows):
        key = _obj(row, f"{where}[{i}]").get("id")
        if not isinstance(key, str) or not ID.fullmatch(key):
            raise ValueError(f"{where}[{i}].id must match {ID.pattern}")
        if key in seen:
            raise ValueError(f"{where}: duplicate id {key!r}")
        seen.add(key)
    return seen


def validate_spec(spec: dict) -> dict:
    _obj(spec, "Time Lens spec")
    periods = spec.get("periods")
    if not isinstance(periods, list) or not 2 <= len(periods) <= 60:
        raise ValueError("periods needs 2 to 60 labels, oldest first")
    periods = [_text(p, f"periods[{i}]", 16) for i, p in enumerate(periods)]
    if len(set(periods)) != len(periods):
        raise ValueError("periods must be unique")

    known = _unique(spec.get("metrics"), "metrics", 3, 12)
    metrics = []
    for m in spec["metrics"]:
        where = f"metric {m['id']}"
        digits = m.get("decimals", 1)
        if type(digits) is not int or not 0 <= digits <= 4:
            raise ValueError(f"{where}: decimals must be 0 to 4")
        scale = m.get("scale", "linear")
        if scale not in ("linear", "asinh"):
            raise ValueError(f"{where}: scale must be linear or asinh")
        knee = _num(m.get("knee", 18), f"{where}: knee")
        if knee <= 0:
            raise ValueError(f"{where}: knee must be positive")
        metrics.append({"id": m["id"], "label": _text(m.get("label"), f"{where}: label", 28),
                        "prefix": str(m.get("prefix", ""))[:4], "suffix": str(m.get("suffix", ""))[:8],
                        "decimals": digits, "scale": scale, "knee": knee,
                        "clip": _pair(m["clip"], f"{where}: clip") if m.get("clip") is not None else None})

    def ref(value, where):
        if value not in known:
            raise ValueError(f"{where}: unknown metric {value!r}")
        return value

    view = _obj(spec.get("map"), "map")
    ys = view.get("y")
    if not isinstance(ys, list) or not 1 <= len(ys) <= 3:
        raise ValueError("map.y needs 1 to 3 metrics")
    ys = [ref(y, "map.y") for y in ys]
    corners = [_text(c, "map.corners", 30) for c in view.get("corners", [])]
    if len(corners) not in (0, 2):
        raise ValueError("map.corners is [top left, top right]")

    score = _obj(spec.get("score"), "score")
    bands = score.get("bands")
    if not isinstance(bands, list) or not 2 <= len(bands) <= 5:
        raise ValueError("score.bands needs 2 to 5 bands, highest first")
    clean = []
    for i, b in enumerate(bands):
        _obj(b, f"score.bands[{i}]")
        if b.get("tone") not in TONES:
            raise ValueError(f"score.bands[{i}].tone must be one of {', '.join(TONES)}")
        # The last band has no floor: it catches everything below the others.
        floor = None if i == len(bands) - 1 else _num(b.get("min"), f"score.bands[{i}].min")
        if clean and floor is not None and floor >= clean[-1]["min"]:
            raise ValueError("score.bands must go from highest min to lowest")
        clean.append({"min": floor, "label": _text(b.get("label"), f"score.bands[{i}].label", 14), "tone": b["tone"]})

    parts = [ref(p, "parts") for p in spec.get("parts", [])]
    if parts and not 3 <= len(parts) <= 6:
        raise ValueError("parts needs 3 to 6 metrics on a 0-100 scale")
    facts = [ref(f, "facts") for f in spec.get("facts", [])] or [view.get("size"), view.get("x"), *ys][:4]

    compare = _obj(spec.get("compare", {"periods": 1, "label": "since the period before"}), "compare")
    back = compare.get("periods")
    if type(back) is not int or not 1 <= back < len(periods):
        raise ValueError("compare.periods must be at least 1 and shorter than the timeline")

    questions = spec.get("questions", [])
    if questions:
        _unique(questions, "questions", 1, 6)
    asks = []
    for q in questions:
        where = f"question {q['id']}"
        if q["id"] == "all":
            raise ValueError("question id 'all' is reserved")
        if q.get("op") not in OPS:
            raise ValueError(f"{where}: op must be one of {', '.join(OPS)}")
        if q.get("on", "value") not in ("value", "change"):
            raise ValueError(f"{where}: on must be value or change")
        asks.append({"id": q["id"], "label": _text(q.get("label"), f"{where}: label", 24),
                     "note": _text(q.get("note"), f"{where}: note", 120), "metric": ref(q.get("metric"), where),
                     "op": q["op"], "value": _num(q.get("value"), f"{where}: value"), "on": q.get("on", "value")})

    ids = _unique(spec.get("items"), "items", 2, 60)
    items = []
    for it in spec["items"]:
        where = f"item {it['id']}"
        values = _obj(it.get("values"), f"{where}: values")
        if set(values) - known:
            raise ValueError(f"{where}: unknown metric {sorted(set(values) - known)[0]!r}")
        rows = {}
        for m in (row["id"] for row in metrics):
            series = values.get(m, [None] * len(periods))
            if not isinstance(series, list) or len(series) != len(periods):
                raise ValueError(f"{where}: {m} needs {len(periods)} values, one per period (null when missing)")
            rows[m] = [None if v is None else _num(v, f"{where}: {m}") for v in series]
        for p in parts:
            if any(v is not None and not 0 <= v <= 100 for v in rows[p]):
                raise ValueError(f"{where}: part {p} must stay within 0 to 100")
        if any(v is not None and v < 0 for v in rows[ref(view.get("size"), "map.size")]):
            raise ValueError(f"{where}: map.size cannot be negative; use null for a bad reading")
        ahead = _obj(it.get("next", {}), f"{where}: next")
        items.append({"id": it["id"], "label": _text(it.get("label", it["id"]), f"{where}: label", 12),
                      "name": _text(it.get("name", it["id"]), f"{where}: name", 60), "values": rows,
                      "next": {ref(k, f"{where}: next"): _pair(v, f"{where}: next.{k}") for k, v in ahead.items()},
                      "notes": [_text(n, f"{where}: notes", 240) for n in it.get("notes", [])][:6]})
    focus = spec.get("focus")
    if focus is not None and focus not in ids:
        raise ValueError(f"focus: unknown item {focus!r}")

    source = _obj(spec.get("source"), "source")
    return {"title": _text(spec.get("title"), "title", 60), "question": _text(spec.get("question"), "question", 90),
            "data_label": str(spec.get("data_label") or "").strip()[:40],
            "source": {"label": _text(source.get("label"), "source.label", 90), "as_of": _text(source.get("as_of"), "source.as_of", 30)},
            "noun": _text(spec.get("noun", "items"), "noun", 20), "next_label": _text(spec.get("next_label", "Next"), "next_label", 16),
            "style": str(spec.get("style") or "mission-control"), "periods": periods, "metrics": metrics,
            "map": {"x": ref(view.get("x"), "map.x"), "y": ys, "size": view["size"], "corners": corners},
            "score": {"metric": ref(score.get("metric"), "score.metric"), "bands": clean}, "parts": parts,
            "facts": [ref(f, "facts") for f in facts], "compare": {"periods": back, "label": _text(compare.get("label"), "compare.label", 40)},
            "questions": asks, "items": items, "focus": focus}


def change(series: list, at: int, back: int):
    if at < back or series[at] is None or series[at - back] is None:
        return None
    return series[at] - series[at - back]


def derive(norm: dict) -> dict:
    """Add the only calculated facts: score change and who fits each question, per period."""
    back, metric = norm["compare"]["periods"], norm["score"]["metric"]
    span = range(len(norm["periods"]))
    fits = {}
    for q in norm["questions"]:
        def reads(item, at):
            s = item["values"][q["metric"]]
            return change(s, at, back) if q["on"] == "change" else s[at]
        fits[q["id"]] = [[i["id"] for i in norm["items"] if reads(i, at) is not None and OPS[q["op"]](reads(i, at), q["value"])] for at in span]
    items = [{**i, "change": [change(i["values"][metric], at, back) for at in span]} for i in norm["items"]]
    scored = [i for i in items if i["values"][metric][-1] is not None]
    focus = norm["focus"] or (max(scored, key=lambda i: i["values"][metric][-1]) if scored else items[0])["id"]
    return {**norm, "items": items, "fits": fits, "focus": focus}


def render_html(norm: dict, style_name: str | None = None, theme: str | None = None) -> str:
    st = styles.build_style(style_name or norm["style"])
    e = lambda s: html.escape(str(s), quote=True)
    data = json.dumps(derive(norm), separators=(",", ":"), allow_nan=False)
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    names = {m["id"]: m["label"] for m in norm["metrics"]}
    ys = "".join(f'<button type="button" data-y="{y}">{e(names[y])}</button>' for y in norm["map"]["y"])
    switch = f'<div class="switch" role="group" aria-label="Height on the map">{ys}</div>' if len(norm["map"]["y"]) > 1 else ""
    floors = [("" if b["min"] is None else " {:g}+".format(b["min"]), b) for b in norm["score"]["bands"]]
    legend = "".join(f'<span class="tone-{b["tone"]}">{e(b["label"])}{floor}</span>' for floor, b in floors)
    pill = f'<span class="pill">{e(norm["data_label"])}</span>' if norm["data_label"] else ""
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme or st['default_theme']}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(norm['title'])}</title>
<style>/* style: {e(st['name'])} ({e(st['source'])}) */
{styles.style_css(st)}{(ASSETS / 'lens.css').read_text(encoding='utf-8')}</style></head>
<body>
<header><h1>{e(norm['title'])}</h1>{pill}<span class="src">{e(norm['source']['label'])} · {e(norm['source']['as_of'])}</span>
  <button id="theme" type="button" class="ux">Theme</button></header>
<main>
  <div id="asks" role="group" aria-label="Find {e(norm['noun'])} that are"></div>
  <p class="note" id="asknote"></p>
  <div class="stage">
    <section class="card" aria-labelledby="mapname"><div class="line"><h2 id="mapname">{e(norm['question'])}</h2>{switch}</div>
      <div id="map"></div><div id="time"></div>
      <p class="legend">{legend}<span class="sized">Bigger circle, more {e(names[norm['map']['size']].lower())}</span><span class="dashed">Middle of the group</span></p>
      <p class="note" id="missing"></p></section>
    <section class="card" id="lens" aria-live="polite"></section>
  </div>
  <section class="card" id="history"></section>
  <section id="record"><h2>All {e(norm['noun'])}</h2><div id="table" tabindex="0" role="region" aria-label="All {e(norm['noun'])}, scroll sideways for every column"></div></section>
</main>
<script id="lens-data" type="application/json">{data}</script>
<script>{(ASSETS / 'lens.js').read_text(encoding='utf-8')}</script>
</body></html>"""


def run(action: str, source: str | Path, output: str | Path | None = None, *, style_name: str | None = None,
        theme: str | None = None, video_output: str | Path | None = None, log=print) -> dict:
    if action not in ("validate", "render"):
        raise ValueError("choose validate or render")
    src = Path(source).expanduser().resolve()
    raw = src.read_bytes()
    norm = validate_spec(json.loads(raw))
    data = derive(norm)
    holes = {m["id"]: n for m in norm["metrics"] if (n := sum(v is None for i in norm["items"] for v in i["values"][m["id"]]))}
    summary = {"ok": True, "input": str(src), "items": len(norm["items"]), "periods": len(norm["periods"]),
               "focus": data["focus"], "missing_values": holes, "latest_matches": {q: rows[-1] for q, rows in data["fits"].items()}}
    if action == "validate":
        return summary
    if output is None:
        raise ValueError("render requires --output")
    if theme not in (None, "dark", "light"):
        raise ValueError("--theme must be dark or light")
    target = Path(output).expanduser().resolve()
    if target.suffix.lower() != ".html":
        raise ValueError("output must be .html")
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Output exists; select a new path: {target}")
    out = render_html(norm, style_name, theme).encode("utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("xb") as f:
        f.write(out)
    summary.update({"output": str(target), "style": style_name or norm["style"],
                    "input_sha256": hashlib.sha256(raw).hexdigest(), "output_sha256": hashlib.sha256(out).hexdigest()})
    if video_output:
        from creator_tools import showcase
        summary["video"] = showcase.record(f"{target}?render=1", video_output, log=log)
    return summary
