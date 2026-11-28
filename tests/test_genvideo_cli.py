"""genvideo doctor, plan, presets, lock and the CLI wiring — no GPU, no network."""
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from conftest import last_json
from genvideo_harness import SHA, rig  # noqa: F401  (fixture)
from video_studio import cli as top_cli
from video_studio import genvideo
from video_studio.contract import ContractError, StationMissing
from video_studio.genvideo import cli, presets
from video_studio.genvideo import run as gen_run

ROOT = Path(__file__).resolve().parent.parent


def call(capsys, *argv):
    rc = cli.main([*argv, "--json"])
    return rc, last_json(capsys.readouterr().out)


# ── doctor ──────────────────────────────────────────────────────────────────────────────

def test_doctor_reports_engine_gpu_ram_and_lock_match(rig, capsys):
    rc, data = call(capsys, "doctor")
    assert rc == 0 and data["ok"] is True
    assert data["engine"] == {"freevideo": "0.6.15", "commit": SHA, "lock_match": True,
                              "prepared_format": "int8_convrot"}
    assert data["gpu"] == {"name": "Fake GPU", "vram_gib": 12.0, "vram_free_gib": 9.0}
    assert data["ram_gib"] == 63.8 and data["ram_available_gib"] == 40.0 and data["ram_ok"] is True
    assert data["models_ok"] is True and data["ffmpeg"] is True and data["contract"] == "1.0.0"
    assert rig.calls == []


def test_doctor_flags_a_lock_mismatch_without_failing(rig, capsys):
    (rig.engine / "src" / ".git" / "HEAD").write_text("0" * 40 + "\n", encoding="utf-8")
    rc, data = call(capsys, "doctor")
    assert rc == 0 and data["engine"]["lock_match"] is False and data["engine"]["commit"] == "0" * 40


def test_doctor_low_ram_is_reported_not_fatal(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "ram_gib", lambda: (63.8, 5.0))
    rc, data = call(capsys, "doctor")
    assert rc == 0 and data["ram_ok"] is False


def test_doctor_without_nvidia_gpu_is_exit_3(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "gpu_info", lambda: None)
    rc, data = call(capsys, "doctor")
    assert rc == 3 and data["code"] == 3 and data["hint"]


def test_doctor_bad_ram_override_is_exit_2(rig, capsys, monkeypatch):
    monkeypatch.setenv("VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB", "lots")
    assert call(capsys, "doctor")[0] == 2


def test_doctor_missing_engine_or_platform_is_exit_3(rig, capsys, monkeypatch, tmp_path):
    monkeypatch.setattr(genvideo, "platform_ok", lambda: False)
    assert call(capsys, "doctor")[0] == 3
    monkeypatch.setattr(genvideo, "platform_ok", lambda: True)
    monkeypatch.setenv("OPCOS_RUNTIME", str(tmp_path / "nothing"))
    rc, data = call(capsys, "doctor")
    assert rc == 3 and data["hint"]


def test_doctor_missing_models_or_ffmpeg_is_exit_3(rig, capsys, monkeypatch):
    (rig.engine / "home" / "models" / "vdn" / "h3-base" / "model_index.json").unlink()
    assert call(capsys, "doctor")[0] == 3
    monkeypatch.setattr(genvideo._env, "musetalk_ffmpeg_tools", lambda: (None, None))
    assert call(capsys, "doctor")[0] == 3


# ── plan ────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("preset, width, height, seconds, upscale, expected", [
    ("draft", 960, 544, 5, 2, 441), ("final", 1344, 768, 8, 2, 480), ("quality", 1344, 768, 8, 1.5, 541),
])
def test_plan_describes_each_preset(rig, capsys, preset, width, height, seconds, upscale, expected):
    rc, data = call(capsys, "plan", "--preset", preset)
    assert rc == 0
    assert (data["preset"], data["width"], data["height"], data["seconds"]) == (preset, width, height, seconds)
    assert data["two_pass"] is True and data["base_steps"] == 8 and data["refine_steps"] == 3
    assert data["upscale_factor"] == upscale and data["fits"] is True
    assert data["gpu"]["vram_gib"] == 12.0 and data["measured_on"] == "RTX 4070 12 GB, RAM 64 GB"
    assert data["expected_seconds"] == expected and data["source"] == "BENCH.md 2026-11-28"
    assert data["new_prompt_extra_seconds"] == 75
    assert rig.calls == []


def test_plan_fits_false_when_vram_below_threshold(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "gpu_info", lambda: {"name": "Small GPU", "vram_gib": 8.0, "vram_free_gib": 7.0})
    rc, data = call(capsys, "plan")
    assert rc == 0 and data["fits"] is False and "VRAM" in data["reason"] and data["gpu"]["name"] == "Small GPU"


def test_plan_fits_null_when_gpu_unreadable(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "gpu_info", lambda: None)
    rc, data = call(capsys, "plan")
    assert rc == 0 and data["fits"] is None and data["reason"] and "gpu" not in data


def test_plan_default_is_final_and_needs_no_engine(rig, capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("OPCOS_RUNTIME", str(tmp_path / "nothing"))
    rc, data = call(capsys, "plan")
    assert rc == 0 and data["preset"] == "final" and data["seconds"] == 8


def test_plan_rejects_bad_input_and_low_ram(rig, capsys, monkeypatch):
    assert call(capsys, "plan", "--preset", "draft", "--seconds", "6")[0] == 2
    assert call(capsys, "plan", "--preset", "nope")[0] == 2
    monkeypatch.setattr(genvideo, "ram_gib", lambda: (63.8, 1.0))
    rc, data = call(capsys, "plan")
    assert rc == 2 and "RAM" in data["hint"]


# ── presets, lock, resources, helpers ───────────────────────────────────────────────────

def test_preset_table_matches_the_plan():
    assert set(presets.PRESETS) == {"draft", "final", "quality"} and presets.DEFAULT == "final"
    with pytest.raises(ContractError):
        presets.resolve("bogus", None)
    assert presets.resolve("draft", None)["seconds"] == 5
    assert presets.resolve("final", 4)["seconds"] == 4
    with pytest.raises(ContractError):
        presets.resolve("final", True)


def test_lock_ships_inside_the_package():
    path = ROOT / "video_studio" / "locks" / "freevideo-h3.json"
    assert path.is_file() and not (ROOT / "locks" / "freevideo-h3.json").exists()
    assert genvideo.load_lock()["upstream"]["sha"] == SHA


def test_resources_return_python_entry_home(rig):
    python, entry, home = genvideo.resources()
    assert isinstance(python, str) and python.endswith("python.exe")
    assert entry == rig.engine / "src" / "freevideo_engine" / "installed_entry.py" and home == rig.engine / "home"


def test_resources_raise_station_missing_without_runtime(tmp_path, monkeypatch):
    monkeypatch.setenv("OPCOS_RUNTIME", str(tmp_path / "none"))
    with pytest.raises(StationMissing):
        genvideo.resources()


def test_ram_reader_returns_gib_pair_or_none():
    value = genvideo.ram_gib()
    if sys.platform == "win32":
        total, free = value
        assert total > 0 and 0 < free <= total
    else:
        assert value is None


def test_gpu_info_parses_nvidia_smi(monkeypatch):
    monkeypatch.setattr(genvideo.shutil, "which", lambda name: "nvidia-smi")
    monkeypatch.setattr(genvideo.subprocess, "run", lambda argv, **kw: SimpleNamespace(
        returncode=0, stdout="NVIDIA GeForce RTX 4070, 12282, 9421\n"))
    assert genvideo.gpu_info() == {"name": "NVIDIA GeForce RTX 4070", "vram_gib": 12.0, "vram_free_gib": 9.2}
    monkeypatch.setattr(genvideo.subprocess, "run", lambda argv, **kw: SimpleNamespace(returncode=1, stdout=""))
    assert genvideo.gpu_info() is None
    monkeypatch.setattr(genvideo.shutil, "which", lambda name: None)
    assert genvideo.gpu_info() is None


def test_probe_output_parses_ffprobe_and_rejects_bad_output(monkeypatch):
    from video_studio.contract import EngineError
    streams = {"streams": [{"codec_type": "video", "width": 1344, "height": 768, "r_frame_rate": "24/1"},
                           {"codec_type": "audio", "channels": 2}], "format": {"duration": "8.04"}}
    seen = {}

    def fake(argv, **kw):
        seen["argv"] = argv
        return SimpleNamespace(returncode=0, stdout=json.dumps(streams), stderr="")

    monkeypatch.setattr(gen_run.subprocess, "run", fake)
    info = gen_run.probe_output("ffprobe", Path("x.mp4"))
    assert info == {"duration": 8.04, "width": 1344, "height": 768, "fps": 24.0, "audio_channels": 2}
    assert seen["argv"][:7] == ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format"]
    for bad in (SimpleNamespace(returncode=1, stdout="", stderr="bad"),
                SimpleNamespace(returncode=0, stdout="not json", stderr=""),
                SimpleNamespace(returncode=0, stdout=json.dumps({"streams": [{"codec_type": "audio"}]}), stderr="")):
        monkeypatch.setattr(gen_run.subprocess, "run", lambda argv, bad=bad, **kw: bad)
        with pytest.raises(EngineError):
            gen_run.probe_output("ffprobe", Path("x.mp4"))
    monkeypatch.setattr(gen_run.subprocess, "run", lambda argv, **kw: (_ for _ in ()).throw(OSError("gone")))
    with pytest.raises(EngineError):
        gen_run.probe_output("ffprobe", Path("x.mp4"))


# ── CLI wiring ──────────────────────────────────────────────────────────────────────────

def test_command_is_registered_and_listed():
    target, text = top_cli.COMMANDS["genvideo"]
    assert target == "video_studio.genvideo.cli" and text
    assert "genvideo" in top_cli.usage()


def test_needs_manifest_declares_the_engine():
    manifest = json.loads((ROOT / "opcos-runtime.json").read_text(encoding="utf-8"))
    assert {"scope": "own", "category": "engines", "key": "freevideo-h3",
            "install": {"kind": "files"}} in manifest["needs"]


def test_help_runs_as_a_real_process():
    env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONIOENCODING="utf-8")
    result = subprocess.run([sys.executable, "-m", "video_studio", "genvideo", "--help"], capture_output=True,
                            text=True, encoding="utf-8", errors="replace", env=env, timeout=120)
    assert result.returncode == 0, result.stderr
    assert all(word in result.stdout for word in ("doctor", "plan", "generate"))


def test_help_through_main_and_unknown_action(capsys):
    assert top_cli.main(["genvideo", "--help"]) == 0
    capsys.readouterr()
    assert cli.main(["explode", "--json"]) == 2
    assert last_json(capsys.readouterr().out)["ok"] is False
