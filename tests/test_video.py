import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, ok=True):
    p = subprocess.run(
        [sys.executable, str(ROOT / "creator.py"), "video", *map(str, args)],
        check=False,
        capture_output=True,
        text=True,
    )
    assert (p.returncode == 0) == ok, p.stderr
    return json.loads(p.stdout) if ok else p.stderr


@pytest.fixture
def source(tmp_path):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        pytest.skip("needs ffmpeg + ffprobe")
    path = tmp_path / "test clip.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=black:s=320x240:d=1",
            "-f",
            "lavfi",
            "-i",
            "color=white:s=320x240:d=1",
            "-filter_complex",
            "[0:v][1:v]concat=n=2:v=1:a=0",
            "-c:v",
            "mpeg4",
            str(path),
        ],
        check=True,
    )
    return path


def test_inventory():
    assert run("capabilities")["network_requests"] == 0


def test_review(source, tmp_path):
    out = tmp_path / "out"
    sub = tmp_path / "a.srt"
    sub.write_text("1\n00:00:00,600 --> 00:00:01,400\nשלום\n", encoding="utf-8")
    review = run("analyze", source, "--srt", sub, "--output", out)
    assert review["scene_cuts"] == [1.0] and not review["has_audio"]
    assert [s["cue_ids"] for s in review["shots"]] == [[0], [0]]
    assert all(
        (out / s["frame"]).read_bytes().startswith(b"\xff\xd8") for s in review["shots"]
    )
    assert run("describe", out)["mode"] == "local"
    assert run("highlights", out, "--limit", 1)["candidates"][0]["id"] == 1
    plan = tmp_path / "edit.json"
    run("plan", out, "--pick", 2, 1, "--output", plan)
    assert [c["start"] for c in json.loads(plan.read_text())["clips"]] == [1, 0]
    run("analyze", source, "--output", out, ok=False)
    run("plan", out, "--pick", 99, "--output", tmp_path / "bad", ok=False)
    source.write_bytes(b"changed")
    assert "changed" in run(
        "plan", out, "--pick", 1, "--output", tmp_path / "stale", ok=False
    )


def test_consent_and_degradation(source, tmp_path):
    adapter = tmp_path / "adapter"
    adapter.write_text('#!/bin/sh\ntouch "$0.used"\nexit 1\n')
    adapter.chmod(0o700)
    out = tmp_path / "review"
    args = ["analyze", source, "--output", out, "--adapter", adapter, "--max-frames", 1]
    assert "allow-cloud" in run(*args, ok=False)
    assert not (tmp_path / "adapter.used").exists()
    data = run(*args, "--allow-cloud")
    assert (tmp_path / "adapter.used").exists()
    assert data["mode"] == "local" and data["warnings"]
    assert sum(bool(s["frame"]) for s in data["shots"]) == 1


def test_bad_notes(source, tmp_path):
    from creator_tools.video import validate_notes

    for note in [
        None,
        {},
        {"model": "m", "notes": [{"id": 9, "text": "bad"}]},
        {"model": "m", "notes": [{"id": 1, "text": ""}]},
    ]:
        with pytest.raises(ValueError):
            validate_notes(note, {1})
    assert (
        validate_notes({"model": "m", "notes": [{"id": 1, "text": "dark"}]}, {1})[
            "model"
        ]
        == "m"
    )


def test_no_remote_or_unbounded_samples(tmp_path):
    for count in [0, 5000]:
        run(
            "analyze",
            "https://example.invalid/a.mp4",
            "--max-frames",
            count,
            "--output",
            tmp_path / "unused",
            ok=False,
        )
    assert not (tmp_path / "unused").exists()


def test_local_vision_guard(source, tmp_path):
    review = run(
        "analyze", source, "--output", tmp_path / "local", "--ollama", "test:cloud"
    )
    assert review["mode"] == "local" and review["warnings"]
    assert "annotations" not in review


def test_unsupported_and_missing_inputs(tmp_path, source):
    run(
        "analyze",
        "https://example.invalid/a.mp4",
        "--output",
        tmp_path / "remote",
        ok=False,
    )
    run(
        "analyze", source, "--output", tmp_path / "invalid", "--window", "nan", ok=False
    )
    assert not (tmp_path / "invalid").exists()


def test_failed_detectors_are_not_empty_success(monkeypatch, source):
    from creator_tools import editing

    real = subprocess.run

    def fail_analysis(command, **kwargs):
        if "-vf" in command:
            return subprocess.CompletedProcess(command, 1, stderr=b"failed")
        return real(command, **kwargs)

    monkeypatch.setattr(subprocess, "run", fail_analysis)
    with pytest.raises(editing.EditPlanError):
        editing.analyze_clip(str(source))


def test_review_retains_true_source_orientation(source, tmp_path):
    portrait = tmp_path / "portrait.mp4"
    help_text = subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-h", "full"], stderr=subprocess.STDOUT
    )
    rotation = (
        ["-display_rotation:v:0", "90", "-i", str(source)]
        if b"-display_rotation" in help_text
        else ["-i", str(source), "-metadata:s:v:0", "rotate=90"]
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", *rotation, "-c", "copy", str(portrait)], check=True
    )
    result = run("analyze", portrait, "--output", tmp_path / "portrait")
    assert (result["width"], result["height"]) == (240, 320)


def test_annotations_are_data_not_edits(source, tmp_path):
    adapter = tmp_path / "adapter"
    adapter.write_text(
        "#!/bin/sh\nprintf '%s' '"
        + json.dumps(
            {
                "model": "test-adapter",
                "notes": [{"id": 1, "text": "dark", "start": 100}],
                "path": "/another-file",
            }
        )
        + "'\n"
    )
    adapter.chmod(0o700)
    folder = tmp_path / "shots"
    result = run(
        "analyze", source, "--output", folder, "--adapter", adapter, "--allow-cloud"
    )
    assert result["mode"] == "annotated"
    adapter.unlink()
    timeline = run("describe", folder)["timeline"]
    assert timeline[0]["annotation"] == "dark" and timeline[0]["start"] == 0
    assert timeline[1]["annotation"] is None
    assert result["path"] == str(source.resolve())


def test_reordered_pixels(source, tmp_path):
    folder, plan, video = tmp_path / "shots", tmp_path / "p.json", tmp_path / "out.mp4"
    run("analyze", source, "--output", folder)
    run("plan", folder, "--pick", 2, 1, "--output", plan)
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "creator.py"),
            "edit",
            "--plan",
            str(plan),
            "--output",
            str(video),
            "--profile",
            "draft",
        ],
        check=True,
    )
    pixels = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video),
            "-vf",
            "fps=1,scale=1:1",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    assert len(pixels) == 2 and pixels[0] > 220 and pixels[1] < 35
