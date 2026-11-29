"""Shared fakes for the genvideo tests: a fake engine tree, a fake station and a fake worker process.

Nothing here starts a real process, touches the GPU, the network or the real runtime folder.
"""
import json
from types import SimpleNamespace

import pytest

from video_studio.genvideo import run as gen_run
from video_studio.musetalk.process import WorkerOutcome

SHA = "a26e1ecf003702e6b098a9cc21b1cdd3d428ef9b"
MODEL_FILES = (
    "models/encoder/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
    "models/vdn/latent_upscaler/minimax_h3_latent_upscaler_3d_conv_v1_fp16.safetensors",
    "models/vdn/h3-base/model_index.json",
    "models/vdn/sampling-cache/adaln-tables-v2-test/table.bin",
)


def build_engine(root, sha=SHA):
    """Create the files `genvideo` demands under `<root>/engines/agent-video-studio/freevideo-h3`."""
    engine = root / "engines" / "agent-video-studio" / "freevideo-h3"
    home = engine / "home"
    (home / "envs" / "unified" / "Scripts").mkdir(parents=True)
    (home / "envs" / "unified" / "Scripts" / "python.exe").write_bytes(b"")
    (engine / "src" / "freevideo_engine").mkdir(parents=True)
    (engine / "src" / "freevideo_engine" / "installed_entry.py").write_text("", encoding="utf-8")
    (engine / "src" / ".git").mkdir()
    (engine / "src" / ".git" / "HEAD").write_text(sha + "\n", encoding="utf-8")
    (home / "machine.json").write_text(json.dumps({"ready": True, "prepared_format": "int8_convrot"}),
                                       encoding="utf-8")
    for rel in MODEL_FILES:
        path = home / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"x")
    return engine


def flag(argv, name):
    return argv[argv.index(name) + 1]


@pytest.fixture
def rig(tmp_path, monkeypatch):
    from video_studio import genvideo
    from video_studio.avatar import common

    runtime = tmp_path / "runtime"
    station = tmp_path / "station"
    station.mkdir()
    (station / "scene.prompt.txt").write_text("A calm lake at dawn, slow dolly in.", encoding="utf-8")
    (station / "first.png").write_bytes(b"PNG-first")
    (station / "last.jpg").write_bytes(b"JPG-last")
    engine = build_engine(runtime)
    monkeypatch.setenv("OPCOS_RUNTIME", str(runtime))
    monkeypatch.setattr(common._env, "resolve_station", lambda: (str(station), "test"))
    monkeypatch.setattr(genvideo, "platform_ok", lambda: True)
    monkeypatch.setattr(genvideo, "ram_gib", lambda: (63.8, 40.0))
    monkeypatch.setattr(genvideo, "gpu_info", lambda: {"name": "Fake GPU", "vram_gib": 12.0, "vram_free_gib": 9.0})
    monkeypatch.setattr(genvideo._env, "musetalk_ffmpeg_tools", lambda: ("ffmpeg", "ffprobe"))
    state = SimpleNamespace(
        station=station, engine=engine, runtime=runtime, calls=[], tmp_seen=[], media_seen=[],
        outcome=lambda argv: WorkerOutcome(0, 1.5, None, "", ""), writes_output=True, raises=None)

    def fake_probe(ffprobe, path):
        # The clip lasts what the last engine call asked for, like the real engine (8 s -> 8.000 s).
        seconds = float(flag(state.calls[-1].argv, "--seconds")) if state.calls else 8.0
        return {"duration": seconds, "width": 1344, "height": 768, "fps": 24.0, "audio_channels": 2}

    monkeypatch.setattr(gen_run, "probe_output", fake_probe)

    def fake_run(argv, env, directory, *, total=3600, idle=300, cwd=None):
        state.calls.append(SimpleNamespace(argv=list(argv), env=dict(env), directory=directory,
                                           total=total, idle=idle, cwd=cwd))
        state.tmp_seen.append((directory, directory.is_dir()))
        if "--media" in argv:
            with open(flag(argv, "--media"), encoding="utf-8") as handle:
                state.media_seen.append(json.load(handle))
        if state.raises:
            raise state.raises
        outcome = state.outcome(argv)
        if outcome.code == 0 and state.writes_output:
            out = flag(argv, "--out")
            with open(out, "wb") as handle:
                handle.write(b"MP4")
            with open(out + ".engine.log", "wb") as handle:
                handle.write(b"side file")
        return outcome

    monkeypatch.setattr(gen_run.worker_process, "run", fake_run)
    return state
