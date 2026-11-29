"""genvideo generate: argv, environment, media, exit codes, error filtering and cleanup — no GPU, no network."""
import json
import os
import shutil
from pathlib import Path

import pytest

from conftest import last_json
from genvideo_harness import flag, rig  # noqa: F401  (fixture)
from video_studio import genvideo
from video_studio.contract import EngineError
from video_studio.genvideo import cli
from video_studio.genvideo import run as gen_run
from video_studio.musetalk.process import WorkerOutcome

FLAGS_NO_IMAGE = ["--prompt-file", "--out", "--width", "--height", "--seconds", "--seed"]


def gen(rig, capsys, *extra, out=None):
    out = out or rig.station / "out"
    out.mkdir(exist_ok=True)
    rc = cli.main(["generate", "--prompt-file", str(rig.station / "scene.prompt.txt"), "--out", str(out),
                   "--json", *map(str, extra)])
    return rc, last_json(capsys.readouterr().out)


def tmp_dirs(rig):
    root = rig.engine / "tmp"
    return list(root.glob("genvideo-*")) if root.exists() else []


# ── argv ────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("preset, width, height, seconds, upscale", [
    ("draft", "960", "544", "5", None),
    ("final", "1344", "768", "8", None),
    ("quality", "1344", "768", "8", "1.5"),
])
def test_argv_matches_the_engine_contract_for_each_preset(rig, capsys, preset, width, height, seconds, upscale):
    rc, data = gen(rig, capsys, "--preset", preset)
    assert rc == 0 and data["ok"] is True
    argv = rig.calls[0].argv
    assert argv[:9] == [str(rig.engine / "home/envs/unified/Scripts/python.exe"), "-B", "-X", "utf8",
                        str(rig.engine / "src/freevideo_engine/installed_entry.py"),
                        "freevideo_engine.managed", "--root", str(rig.engine / "home"), "generate"]
    names = [a for a in argv[9:] if a.startswith("--")]
    assert names == FLAGS_NO_IMAGE + (["--upscale-factor"] if upscale else [])
    assert (flag(argv, "--width"), flag(argv, "--height"), flag(argv, "--seconds")) == (width, height, seconds)
    assert flag(argv, "--seed") == "1247"
    if upscale:
        assert flag(argv, "--upscale-factor") == upscale
    assert "--task" not in argv and "--media" not in argv
    assert rig.calls[0].total == 2400 and rig.calls[0].idle == 900


def test_default_preset_is_final_and_seconds_can_be_set(rig, capsys):
    rc, data = gen(rig, capsys, "--seconds", 6, "--seed", 7)
    assert rc == 0 and data["preset"] == "final" and data["seed"] == 7
    assert flag(rig.calls[0].argv, "--seconds") == "6"


def test_timeout_is_passed_to_the_supervisor(rig, capsys):
    gen(rig, capsys, "--timeout", 600)
    assert rig.calls[0].total == 600


# ── environment ─────────────────────────────────────────────────────────────────────────

def test_child_env_is_built_from_a_whitelist_and_never_leaks_tokens(rig, capsys, monkeypatch):
    for name in ("GH_TOKEN", "GITHUB_TOKEN", "HF_TOKEN", "HUGGING_FACE_HUB_TOKEN", "HF_ENDPOINT", "AWS_SECRET",
                 "HF_TOKEN_PATH"):
        monkeypatch.setenv(name, "sentinel-secret")
    extra_ok = {"SystemDrive": "C:", "ComSpec": "cmd.exe", "ProgramData": "pd", "ProgramFiles": "pf",
                "ProgramFiles(x86)": "pf86", "ProgramW6432": "pf64", "CUDA_PATH": "cuda"}
    for name, value in extra_ok.items():
        monkeypatch.setenv(name, value)
    gen(rig, capsys)
    env, engine = rig.calls[0].env, rig.engine
    assert {k: env.get(k) for k in extra_ok} == extra_ok
    from_os = {"SystemRoot", "WINDIR", "PATH", "PATHEXT", "USERNAME", "NUMBER_OF_PROCESSORS",
               "PROCESSOR_ARCHITECTURE", "SystemDrive", "ComSpec", "ProgramData", "ProgramFiles",
               "ProgramFiles(x86)", "ProgramW6432", "CUDA_PATH"}
    render = {"FREEVIDEO_HOME", "FREEVIDEO_AGENT", "FREEVIDEO_RUNTIME_ALIAS", "HOME", "USERPROFILE",
              "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TORCH_HOME", "XDG_CACHE_HOME", "PIP_CACHE_DIR", "HF_HOME",
              "TRITON_CACHE_DIR", "CUDA_CACHE_PATH", "TORCHINDUCTOR_CACHE_DIR", "HF_HUB_OFFLINE",
              "TRANSFORMERS_OFFLINE", "PYTHONUTF8"}
    assert set(env) <= from_os | render
    assert render <= set(env)
    assert not [k for k in env if "TOKEN" in k.upper()] and "HF_ENDPOINT" not in env and "AWS_SECRET" not in env
    assert "sentinel-secret" not in env.values()
    assert env["FREEVIDEO_HOME"] == str(engine / "home") and env["FREEVIDEO_AGENT"] == "0"
    assert env["FREEVIDEO_RUNTIME_ALIAS"] == "0"
    assert env["HOME"] == env["USERPROFILE"] == str(engine / "profile")
    assert env["TEMP"] == env["TMP"] == str(engine / "tmp")
    assert env["HF_HUB_OFFLINE"] == env["TRANSFORMERS_OFFLINE"] == env["PYTHONUTF8"] == "1"
    assert env["LOCALAPPDATA"] == str(engine / "profile" / "AppData" / "Local")
    assert env["APPDATA"] == str(engine / "profile" / "AppData" / "Roaming")
    assert env["TORCH_HOME"] == str(engine / "home" / "torch-home")
    assert env["TRITON_CACHE_DIR"] == str(engine / "home" / "kernel-cache" / "triton")


# ── media ───────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("extra, task, media", [
    ({"--first-frame": "first.png"}, "i2va", {"version": 1, "first": "first.png"}),
    ({"--last-frame": "last.jpg"}, "l2va", {"version": 1, "last": "last.jpg"}),
    ({"--first-frame": "first.png", "--last-frame": "last.jpg"}, "fl2va",
     {"version": 1, "first": "first.png", "last": "last.jpg"}),
])
def test_images_produce_media_json_and_task(rig, capsys, extra, task, media):
    args = [x for key, name in extra.items() for x in (key, rig.station / name)]
    rc, data = gen(rig, capsys, *args)
    assert rc == 0
    argv = rig.calls[0].argv
    assert flag(argv, "--task") == task and argv.index("--task") < argv.index("--media")
    assert rig.media_seen == [media]
    assert bool(data["inputs"]["first_frame_sha256"]) == ("first" in media)
    assert bool(data["inputs"]["last_frame_sha256"]) == ("last" in media)
    assert not tmp_dirs(rig)


# ── exit code 2 ─────────────────────────────────────────────────────────────────────────

def test_paths_outside_the_station_are_rejected(rig, capsys, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "p.txt").write_text("x", encoding="utf-8")
    (outside / "f.png").write_bytes(b"1")
    for key in ("--first-frame", "--last-frame"):
        rc, data = gen(rig, capsys, key, outside / "f.png")
        assert rc == 2 and data["ok"] is False and data["code"] == 2
    rc = cli.main(["generate", "--prompt-file", str(outside / "p.txt"), "--out", str(rig.station), "--json"])
    assert rc == 2 and last_json(capsys.readouterr().out)["code"] == 2
    rc = cli.main(["generate", "--prompt-file", str(rig.station / "scene.prompt.txt"), "--out", str(outside),
                   "--json"])
    assert rc == 2 and last_json(capsys.readouterr().out)["code"] == 2
    assert rig.calls == []


@pytest.mark.parametrize("extra", [
    ["--preset", "draft", "--seconds", 6], ["--preset", "draft", "--seconds", 3],
    ["--preset", "final", "--seconds", 9], ["--preset", "quality", "--seconds", 3],
    ["--preset", "ultra"], ["--seed", -1], ["--seed", "abc"], ["--scene-id", "../x"], ["--scene-id", "-x"],
    ["--timeout", 59], ["--timeout", 14401],
])
def test_bad_parameters_are_rejected_before_the_engine(rig, capsys, extra):
    rc, data = gen(rig, capsys, *extra)
    assert rc == 2 and data["ok"] is False and data["code"] == 2
    assert rig.calls == [] and not tmp_dirs(rig)


def test_missing_image_bad_suffix_and_prompt_rules(rig, capsys):
    (rig.station / "a.gif").write_bytes(b"1")
    assert gen(rig, capsys, "--first-frame", rig.station / "missing.png")[0] == 2
    assert gen(rig, capsys, "--first-frame", rig.station / "a.gif")[0] == 2
    (rig.station / "empty.txt").write_text("", encoding="utf-8")
    (rig.station / "big.txt").write_text("a" * (64 * 1024 + 1), encoding="utf-8")
    for name in ("empty.txt", "big.txt", "nope.txt"):
        rc = cli.main(["generate", "--prompt-file", str(rig.station / name), "--out", str(rig.station), "--json"])
        assert rc == 2
        capsys.readouterr()
    assert rig.calls == []


def test_existing_destination_is_rejected_before_the_engine(rig, capsys):
    out = rig.station / "out"
    out.mkdir()
    (out / "S01-1247.mp4").write_bytes(b"old")
    rc, data = gen(rig, capsys, "--scene-id", "S01", out=out)
    assert rc == 2 and rig.calls == []
    assert (out / "S01-1247.mp4").read_bytes() == b"old"


def test_low_free_ram_is_exit_2_with_a_hint(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "ram_gib", lambda: (63.8, 23.9))
    rc, data = gen(rig, capsys)
    assert rc == 2 and "RAM" in data["hint"] and rig.calls == []


def test_ram_threshold_override_and_bad_format(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "ram_gib", lambda: (63.8, 10.0))
    monkeypatch.setenv("VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB", "8")
    assert gen(rig, capsys)[0] == 0
    for bad in ("abc", "0", "-3"):
        monkeypatch.setenv("VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB", bad)
        rc, data = gen(rig, capsys, "--scene-id", "bad")
        assert rc == 2 and data["code"] == 2


# ── exit code 3 ─────────────────────────────────────────────────────────────────────────

def test_not_windows_is_exit_3(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo, "platform_ok", lambda: False)
    rc, data = gen(rig, capsys)
    assert rc == 3 and data["code"] == 3 and rig.calls == []


def test_missing_engine_is_exit_3(rig, capsys, monkeypatch, tmp_path):
    monkeypatch.setenv("OPCOS_RUNTIME", str(tmp_path / "empty-runtime"))
    rc, data = gen(rig, capsys)
    assert rc == 3 and "hint" in data and rig.calls == []


@pytest.mark.parametrize("rel", [
    "machine.json", "models/encoder/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
    "models/vdn/latent_upscaler/minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors",
    "models/vdn/h3-base/model_index.json", "models/vdn/sampling-cache", "src/freevideo_engine/installed_entry.py",
])
def test_each_required_engine_file_is_checked(rig, capsys, rel):
    target = rig.engine / ("" if rel.startswith("src") else "home") / rel
    shutil.rmtree(target) if target.is_dir() else target.unlink()
    rc, data = gen(rig, capsys)
    assert rc == 3 and rig.calls == []


def test_machine_json_must_be_ready(rig, capsys):
    (rig.engine / "home" / "machine.json").write_text(json.dumps({"ready": False}), encoding="utf-8")
    assert gen(rig, capsys)[0] == 3


def test_missing_ffmpeg_and_gpu_tool_are_exit_3(rig, capsys, monkeypatch):
    monkeypatch.setattr(genvideo._env, "musetalk_ffmpeg_tools", lambda: ("ffmpeg", None))
    assert gen(rig, capsys)[0] == 3
    monkeypatch.setattr(genvideo._env, "musetalk_ffmpeg_tools", lambda: ("ffmpeg", "ffprobe"))
    monkeypatch.setattr(genvideo, "gpu_info", lambda: None)
    assert gen(rig, capsys)[0] == 3
    assert rig.calls == []


def test_missing_station_is_exit_3(rig, capsys, monkeypatch):
    from video_studio.avatar import common
    monkeypatch.setattr(common._env, "resolve_station", lambda: (None, "none"))
    assert gen(rig, capsys)[0] == 3


# ── exit code 1 ─────────────────────────────────────────────────────────────────────────

def _fail(rig, code=1, stderr="", timeout=None, spawn_failed=False):
    rig.outcome = lambda argv: WorkerOutcome(code, 3.0, timeout, "", stderr, spawn_failed=spawn_failed)


def test_engine_failure_filters_paths_and_keeps_only_a_short_tail(rig, capsys):
    bits = [str(rig.engine), str(rig.station), os.path.expanduser("~"), str(rig.station / "out")]
    _fail(rig, 7, "x" * 600 + "\nTraceback in " + " ".join(bits) + " boom")
    rc, data = gen(rig, capsys)
    assert rc == 1 and data["ok"] is False and data["code"] == 1
    for bit in bits:
        assert bit not in data["error"] and bit not in data["hint"]
    assert "[local path]" in data["error"] and "exit 7" in data["error"]
    assert len(data["error"]) < 700 and not tmp_dirs(rig)
    assert not (rig.station / "out" / "clip-1247.mp4").exists()


@pytest.mark.parametrize("text", ["torch.OutOfMemoryError: CUDA", "CUDA out of memory. Tried"])
def test_out_of_memory_gets_a_named_hint(rig, capsys, text):
    _fail(rig, 1, text)
    rc, data = gen(rig, capsys)
    assert rc == 1 and "OOM" in data["error"] and "draft" in data["hint"]


def test_engine_busy_is_named(rig, capsys):
    _fail(rig, 1, "error: another process is already using this installation/GPU lock")
    rc, data = gen(rig, capsys)
    assert rc == 1 and "ENGINE_BUSY" in data["error"] and "đợi job đang chạy xong rồi chạy lại" in data["hint"]


@pytest.mark.parametrize("kwargs, word", [({"timeout": "total"}, "total"), ({"timeout": "idle"}, "inactivity"),
                                          ({"spawn_failed": True}, "could not start")])
def test_timeout_and_spawn_failure_are_exit_1(rig, capsys, kwargs, word):
    _fail(rig, None, "", **kwargs)
    rc, data = gen(rig, capsys)
    assert rc == 1 and word in data["error"] and not tmp_dirs(rig)


def test_missing_output_is_exit_1(rig, capsys):
    rig.writes_output = False
    rc, data = gen(rig, capsys)
    assert rc == 1 and not tmp_dirs(rig)


def test_bad_probe_removes_the_moved_file(rig, capsys, monkeypatch):
    def boom(ffprobe, path):
        raise EngineError("ffprobe could not read the clip")

    monkeypatch.setattr(gen_run, "probe_output", boom)
    rc, data = gen(rig, capsys)
    assert rc == 1 and not (rig.station / "out" / "clip-1247.mp4").exists() and not tmp_dirs(rig)


# ── temp folder ─────────────────────────────────────────────────────────────────────────

def test_temp_folder_is_under_engine_tmp_and_always_removed(rig, capsys):
    gen(rig, capsys)
    directory, existed = rig.tmp_seen[0]
    assert existed and directory.parent == rig.engine / "tmp" and directory.name.startswith("genvideo-")
    assert not directory.exists() and not tmp_dirs(rig)
    assert flag(rig.calls[0].argv, "--out") == str(directory / "out.mp4")


@pytest.mark.parametrize("exc", [KeyboardInterrupt(), RuntimeError("boom")])
def test_temp_folder_removed_on_interrupt_and_crash(rig, exc):
    rig.raises = exc
    out = rig.station / "out"
    out.mkdir()
    with pytest.raises(type(exc)):
        gen_run.generate(prompt_file=rig.station / "scene.prompt.txt", out=out, preset="final")
    assert rig.tmp_seen and not tmp_dirs(rig)


# ── success ─────────────────────────────────────────────────────────────────────────────

def test_success_moves_only_the_mp4_and_reports_it(rig, capsys):
    out = rig.station / "out"
    rc, data = gen(rig, capsys, "--scene-id", "S03", "--seed", 99, "--first-frame", rig.station / "first.png",
                   out=out)
    assert rc == 0
    target = out / "S03-99.mp4"
    assert target.read_bytes() == b"MP4" and [p.name for p in out.iterdir()] == ["S03-99.mp4"]
    assert data["outputs"][0] == {"kind": "genvideo", "path": str(target), "duration": 8.0, "width": 1344,
                                  "height": 768, "fps": 24.0, "audio_channels": 2}
    assert data["scene_id"] == "S03" and data["preset"] == "final" and data["seed"] == 99
    assert data["inputs"]["prompt_sha256"] and data["inputs"]["last_frame_sha256"] is None
    assert data["license_note"] == gen_run.LICENSE_NOTE
    assert gen_run.LICENSE_NOTE == ("MiniMax H3 Community License — public posting allowed, global platforms included without "
                                    "geo-blocking (owner decision 2026-11-29, accepting the V.4 territory risk: EU, UK, KR, US "
                                    "excluded by the licence): label it as AI-generated, never impersonate real people or "
                                    "brands; third-party use of generation (V.2/V.5) is not set up")
    assert data["engine"]["contract"] == "1.0.0" and "total" in data["timings"]
    text = json.dumps(data).replace("\\\\", "\\")
    assert str(rig.engine) not in text and str(rig.runtime) not in text
    assert "[local path]" in data["engine_argv"] and "--prompt-file" in data["engine_argv"]


def test_default_scene_id_is_clip(rig, capsys):
    rc, data = gen(rig, capsys)
    assert data["scene_id"] == "clip" and Path(data["outputs"][0]["path"]).name == "clip-1247.mp4"


def test_redactor_handles_repr_doubled_backslashes_and_case(rig):
    from video_studio.genvideo.run import redactor
    target = str(rig.engine / "home" / "machine.json")
    redact = redactor([rig.engine])
    text = str(FileNotFoundError(2, "No such file", target))
    cleaned = redact(text)
    assert "[local path]" in cleaned
    assert rig.engine.parent.name not in cleaned and "freevideo-h3" not in cleaned
    assert "freevideo-h3" not in redact(repr(target)) and "freevideo-h3" not in redact(target.replace("\\", "/"))
    if os.name == "nt":
        assert "freevideo-h3" not in redact(target.upper())
