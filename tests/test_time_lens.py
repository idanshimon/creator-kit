import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from creator_tools import styles, time_lens as tl

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "time-lens" / "product-portfolio.lens.json"


def spec():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


def small(**over):
    """Three periods, two items, one clear mover."""
    base = {
        "title": "T", "question": "Q", "source": {"label": "s", "as_of": "d"}, "periods": ["a", "b", "c"],
        "metrics": [{"id": k, "label": k} for k in ("size", "x", "y", "score")],
        "map": {"x": "x", "y": ["y"], "size": "size"},
        "score": {"metric": "score", "bands": [{"min": 50, "label": "Good", "tone": "stable"}, {"label": "Bad", "tone": "critical"}]},
        "questions": [{"id": "up", "label": "Up", "note": "n", "metric": "score", "on": "change", "op": ">=", "value": 5},
                      {"id": "neg", "label": "Neg", "note": "n", "metric": "y", "op": "<", "value": 0}],
        "items": [{"id": "one", "values": {"size": [1, 2, 3], "x": [1, 1, 1], "y": [1, -1, None], "score": [40, 45, None]}},
                  {"id": "two", "values": {"size": [1, 1, 1], "x": [2, 2, 2], "y": [0, 0, -1], "score": [60, 64.9, 70]}}],
    }
    base.update(over)
    return base


class TimeLensTests(unittest.TestCase):
    def test_example_is_valid_and_its_growth_matches_its_revenue(self):
        res = tl.run("validate", EXAMPLE)
        self.assertEqual((res["items"], res["periods"]), (14, 12))
        for item in spec()["items"]:
            rev, growth = item["values"]["revenue"], item["values"]["growth"]
            for t in range(4, 12):
                if None not in (rev[t], rev[t - 4]):
                    self.assertAlmostEqual((rev[t] / rev[t - 4] - 1) * 100, growth[t], delta=0.06)

    def test_questions_and_changes_are_derived_per_period_and_skip_missing(self):
        data = tl.derive(tl.validate_spec(small()))
        self.assertEqual(data["fits"]["up"], [[], ["one"], ["two"]])
        self.assertEqual(data["fits"]["neg"], [[], ["one"], ["two"]])
        self.assertEqual(data["items"][0]["change"], [None, 5, None])
        self.assertEqual(data["focus"], "two")

    def test_missing_stays_null_and_is_counted(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            p.write_text(json.dumps(small()))
            self.assertEqual(tl.run("validate", p)["missing_values"], {"y": 1, "score": 1})
            page = tl.render_html(tl.validate_spec(small()))
            data = json.loads(page.split('type="application/json">')[1].split("</script>")[0])
            self.assertIsNone(data["items"][0]["values"]["y"][2])

    def test_rejects_specs_that_would_mislead(self):
        def bad(change):
            s = copy.deepcopy(small())
            change(s)
            with self.assertRaises(ValueError):
                tl.validate_spec(s)
        bad(lambda s: s["items"][0]["values"]["x"].pop())
        bad(lambda s: s["items"][0]["values"].update(x=[1, True, 1]))
        bad(lambda s: s["items"][0]["values"].update(x=[1, float("nan"), 1]))
        bad(lambda s: s["items"][0]["values"].update(size=[-1, 1, 1]))
        bad(lambda s: s["items"][0]["values"].update(typo=[1, 1, 1]))
        bad(lambda s: s["items"][1].update(id="one"))
        bad(lambda s: s["items"][0].update(next={"x": [5, 1]}))
        bad(lambda s: s["score"]["bands"].insert(0, {"min": 10, "label": "Low", "tone": "atRisk"}))
        bad(lambda s: s["map"].update(x="nope"))
        bad(lambda s: s["questions"][0].update(id="all"))
        bad(lambda s: s.update(parts=["x", "y", "score"]) or s["items"][0]["values"].update(x=[1, 101, 1]))
        bad(lambda s: s.update(periods=["a", "a", "b"]))
        bad(lambda s: s.update(compare={"periods": 3, "label": "l"}))

    def test_page_is_offline_and_escapes_supplied_text(self):
        s = small(title="</script><b>x")
        s["items"][0]["name"] = "<img src=x>"
        page = tl.render_html(tl.validate_spec(s))
        self.assertEqual(page.count("<script"), 2)
        self.assertNotIn("<img", page)
        self.assertNotRegex(page, r'(?:src|href)="|@import|url\(')

    def test_video_records_the_recording_layout(self):
        with tempfile.TemporaryDirectory() as d, mock.patch("creator_tools.showcase.record", return_value={}) as record:
            tl.run("render", EXAMPLE, Path(d) / "lens.html", video_output=Path(d) / "lens.mp4")
        self.assertTrue(record.call_args.args[0].endswith("lens.html?render=1"))

    def test_same_input_gives_the_same_bytes_in_every_process(self):
        code = "import json,sys; from creator_tools import time_lens as t; sys.stdout.write(t.render_html(t.validate_spec(json.load(open(sys.argv[1], encoding='utf-8')))))"
        pages = {subprocess.run([sys.executable, "-c", code, str(EXAMPLE)], cwd=ROOT, capture_output=True, check=True,
                                env={**os.environ, "PYTHONHASHSEED": seed}).stdout for seed in ("1", "2", "3")}
        self.assertEqual(len(pages), 1)

    def test_source_has_no_quote_reuse_that_needs_python_312(self):
        # The README promises 3.10+. Before 3.12 an f-string cannot reuse its own quote inside braces.
        for path in [ROOT / "creator.py", *sorted((ROOT / "creator_tools").glob("*.py"))]:
            for old in ("python3.10", "python3.11"):
                exe = shutil.which(old)
                if exe:
                    done = subprocess.run([exe, "-c", "import sys; compile(open(sys.argv[1], encoding='utf-8').read(), sys.argv[1], 'exec')", str(path)],
                                          capture_output=True, text=True)
                    self.assertEqual(done.returncode, 0, f"{path.name} on {old}: {done.stderr[-300:]}")

    def test_renders_in_every_built_in_style_and_never_overwrites(self):
        norm = tl.validate_spec(spec())
        for name in (*styles.BUILTINS, "claude"):
            self.assertIn(f"/* style: {name}", tl.render_html(norm, name))
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "lens.html"
            cmd = [sys.executable, str(ROOT / "creator.py"), "time-lens", "render", "--input", str(EXAMPLE), "--output", str(out)]
            first = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            before = out.read_bytes()
            self.assertNotEqual(subprocess.run(cmd, capture_output=True, text=True).returncode, 0)
            self.assertEqual(out.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
