"""SPR-18 hardening of genvideo: prepared_format, clip checks, OSError filtering, path boundaries — no GPU, no network."""
import json
import os
import shutil

import pytest

from conftest import last_json
from genvideo_harness import rig  # noqa: F401  (fixture)
from video_studio import genvideo
from video_studio.contract import EngineError
from video_studio.genvideo import cli
from video_studio.genvideo import run as gen_run


def gen(rig, capsys, *extra, out=None):
    out = out or rig.station / "out"
    out.mkdir(exist_ok=True)
    rc = cli.main(["generate", "--prompt-file", str(rig.station / "scene.prompt.txt"), "--out", str(out),
                   "--json", *map(str, extra)])
    captured = capsys.readouterr()
    return rc, last_json(captured.out), captured.err


def set_probe(monkeypatch, **info):
    base = {"duration": 8.0, "width": 1344, "height": 768, "fps": 24.0, "audio_channels": 2}
    base.update(info)
    monkeypatch.setattr(gen_run, "probe_output", lambda ffprobe, path: dict(base))


def write_machine(rig, data):
    (rig.engine / "home" / "machine.json").write_text(json.dumps(data), encoding="utf-8")


# ── FR1 prepared_format ─────────────────────────────────────────────────────────────────

def test_lock_pins_the_prepared_format():
    assert genvideo.expected_prepared_format() == "int8_convrot"


def test_doctor_prepared_format_mismatch_exit3(rig, capsys):
    write_machine(rig, {"ready": True, "prepared_format": "int8"})
    rc = cli.main(["doctor", "--json"])
    data = last_json(capsys.readouterr().out)
    assert rc == 3 and data["code"] == 3
    assert "int8" in data["error"] and "int8_convrot" in data["error"] and "prepared_format" in data["error"]
    assert "missing" not in data["error"]
    assert data["hint"].startswith("docs/MINIMAX-H3.md")


def test_generate_prepared_format_missing_exit3_no_engine_call(rig, capsys):
    write_machine(rig, {"ready": True})
    rc, data, _ = gen(rig, capsys)
    assert rc == 3 and rig.calls == []
    assert "none" in data["error"] and "int8_convrot" in data["error"]


def test_prepared_format_problem_is_none_when_it_matches(rig):
    assert genvideo.prepared_format_problem(rig.engine / "home") is None


# ── FR2 clip checks ─────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("seconds, duration", [(5, 5.175), (5, 5.9), (8, 7.6), (8, 9.0)])
def test_check_clip_accepts_rounding_and_longer(seconds, duration):
    gen_run.check_clip({"duration": duration, "audio_channels": 2}, seconds)


@pytest.mark.parametrize("seconds, duration", [(5, 4.4), (5, 6.2), (8, 7.4), (8, 9.1)])
def test_check_clip_rejects_outside_the_window(seconds, duration):
    with pytest.raises(EngineError, match=r"lasts .* but %ds was requested" % seconds):
        gen_run.check_clip({"duration": duration, "audio_channels": 2}, seconds)


def test_generate_clip_too_short_exit1_keeps_rejected(rig, capsys, monkeypatch):
    set_probe(monkeypatch, duration=4.4)
    out = rig.station / "out"
    rc, data, _ = gen(rig, capsys, "--preset", "draft", "--seconds", 5)
    assert rc == 1 and data["code"] == 1 and "4.400s" in data["error"]
    assert not (out / "clip-1247.mp4").exists()
    assert (out / "clip-1247.rejected.mp4").read_bytes() == b"MP4"
    assert "clip-1247.rejected.mp4" in data["hint"] and "--seed" in data["hint"]
    assert str(rig.station) not in data["hint"]


def test_generate_clip_too_long_exit1(rig, capsys, monkeypatch):
    set_probe(monkeypatch, duration=9.5)
    rc, data, _ = gen(rig, capsys)
    assert rc == 1 and "9.500s" in data["error"]


def test_generate_clip_without_audio_exit1_keeps_rejected(rig, capsys, monkeypatch):
    set_probe(monkeypatch, audio_channels=0)
    out = rig.station / "out"
    rc, data, _ = gen(rig, capsys)
    assert rc == 1 and "no audio stream" in data["error"]
    assert not (out / "clip-1247.mp4").exists() and (out / "clip-1247.rejected.mp4").exists()


def test_generate_unreadable_duration_message(rig, capsys, monkeypatch):
    set_probe(monkeypatch, duration=0.0)
    rc, data, _ = gen(rig, capsys)
    assert rc == 1 and "could not be read" in data["error"] and "0.000" not in data["error"]


def test_generate_bad_clip_keeps_rejected_only(rig, capsys, monkeypatch):
    out = rig.station / "out"
    out.mkdir()
    (out / "other.mp4").write_bytes(b"KEEP")
    (out / "clip-1247.rejected.mp4").write_bytes(b"OLD")
    set_probe(monkeypatch, audio_channels=0)
    rc, data, _ = gen(rig, capsys, out=out)
    assert rc == 1
    assert sorted(p.name for p in out.iterdir()) == ["clip-1247.rejected.mp4", "other.mp4"]
    assert (out / "other.mp4").read_bytes() == b"KEEP"
    assert (out / "clip-1247.rejected.mp4").read_bytes() == b"MP4"


def test_generate_good_clip_is_unchanged(rig, capsys):
    rc, data, _ = gen(rig, capsys, "--preset", "draft", "--seconds", 5)
    assert rc == 0 and data["outputs"][0]["duration"] == 5.0


# ── FR3.1 OSError ───────────────────────────────────────────────────────────────────────

def test_generate_oserror_no_filename_no_traceback(rig, capsys, monkeypatch):
    secret = str(rig.station / "scene.prompt.txt")

    def boom(src, dst, *a, **k):
        raise OSError(28, "No space left on device", secret)

    monkeypatch.setattr(gen_run.shutil, "copyfile", boom)
    rc, data, err = gen(rig, capsys)
    assert rc == 1 and data["code"] == 1
    assert "errno 28" in data["error"] and "No space left on device" in data["error"]
    assert "scene.prompt.txt" not in data["error"] and str(rig.station) not in data["error"]
    assert "Traceback" not in err and str(rig.station) not in err
    assert not list((rig.engine / "tmp").glob("genvideo-*"))


def test_generate_mkdir_oserror_is_exit1(rig, capsys, monkeypatch):
    real_mkdir = type(rig.engine).mkdir

    def mkdir(self, *a, **k):
        if self.name.startswith("genvideo-"):
            raise PermissionError(13, "Access is denied", str(self))
        return real_mkdir(self, *a, **k)

    monkeypatch.setattr(type(rig.engine), "mkdir", mkdir)
    rc, data, err = gen(rig, capsys)
    assert rc == 1 and "PermissionError" in data["error"] and "errno 13" in data["error"]
    assert str(rig.engine) not in data["error"] and "Traceback" not in err


def test_generate_hash_happens_before_delivery(rig, capsys, monkeypatch):
    from video_studio.avatar import common
    calls = []
    real = common.sha256

    def spy(path):
        calls.append((path, (rig.station / "out" / "clip-1247.mp4").exists()))
        return real(path)

    monkeypatch.setattr(common, "sha256", spy)
    rc, data, _ = gen(rig, capsys)
    assert rc == 0 and calls and all(delivered is False for _, delivered in calls)


# ── FR3.2 boundaries ────────────────────────────────────────────────────────────────────

def test_redactor_boundary_prefix_not_matched():
    redact = gen_run.redactor(["C:\\W\\Probe"])
    assert redact("C:\\W\\Probe2\\x") == "C:\\W\\Probe2\\x"
    assert redact("C:\\W\\Probe.old\\x") == "C:\\W\\Probe.old\\x"
    assert redact("C:\\W\\Probe\\x") == "[local path]\\x"


def test_redactor_boundary_sentence_end():
    redact = gen_run.redactor(["C:\\W\\Probe"])
    assert redact("failed at C:\\W\\Probe.") == "failed at [local path]."
    assert redact("'C:\\W\\Probe'") == "'[local path]'"
    assert redact("C:\\W\\Probe: no") == "[local path]: no"


def test_redactor_trailing_separator():
    redact = gen_run.redactor(["D:\\", "C:\\Users\\me\\"])
    assert redact("D:\\video\\x") == "[local path]\\video\\x"
    assert redact("C:\\Users\\me\\a.txt") == "[local path]\\a.txt"
    assert redact("Loaded: x") == "Loaded: x"
    assert redact("load d: x and D: drive") == "load d: x and D: drive"


def test_redactor_keeps_four_slash_styles():
    redact = gen_run.redactor(["C:\\W\\Probe"])
    for text in ("C:\\W\\Probe\\a", "C:/W/Probe/a", "C:\\\\W\\\\Probe\\\\a"):
        assert "Probe" not in redact(text), text
    if os.name == "nt":
        assert "Probe" not in redact("c:\\w\\probe\\a")


# ── review round 1 (SPR-18 RF11, RF12) ──────────────────────────────────────────────────

def test_out_check_oserror_is_filtered(rig, capsys, monkeypatch):
    from video_studio.avatar import common
    bad = str(rig.station / "out<x")

    def inside(path, root):
        raise OSError(22, "The filename, directory name, or volume label syntax is incorrect", bad)

    monkeypatch.setattr(common, "inside", inside)
    rc, data, err = gen(rig, capsys)
    assert rc == 1 and data["code"] == 1 and "errno 22" in data["error"]
    assert str(rig.station) not in data["error"] and "out<x" not in data["error"]
    assert "Traceback" not in err and str(rig.station) not in err


def test_rejected_rename_failure_keeps_reason_and_removes_target(rig, capsys, monkeypatch):
    set_probe(monkeypatch, audio_channels=0)

    def locked(src, dst):
        raise PermissionError(13, "The process cannot access the file", str(dst))

    monkeypatch.setattr(gen_run.os, "replace", locked)
    out = rig.station / "out"
    rc, data, _ = gen(rig, capsys)
    assert rc == 1 and "no audio stream" in data["error"]
    assert not (out / "clip-1247.mp4").exists()
    assert "rejected" in data["hint"] and str(rig.station) not in data["hint"]
