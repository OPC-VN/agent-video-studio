import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import last_json
from test_env import _fake_voice_repo
from video_studio import _env, doctor
from video_studio.contract import ContractError, StationMissing


REPO = Path(__file__).resolve().parents[1]


def _write_json(path, payload):
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_canonical_env_wins(tmp_path, monkeypatch):
    canonical = tmp_path / "selected"
    monkeypatch.setenv("WS_AGENT_VIDEO_STUDIO", str(canonical))
    monkeypatch.setenv("VIDEO_STATION", str(tmp_path / "old"))
    assert _env.resolve_station() == (str(canonical), "WS_AGENT_VIDEO_STUDIO")


def test_root_precedence(tmp_path, monkeypatch, fake_opcos_resolver):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    monkeypatch.setenv("VIDEO_STUDIO_REPO", str(repo))
    paths = {name: tmp_path / name for name in ("explicit", "canonical", "entity", "local", "one", "two", "opcos")}
    for path in paths.values():
        path.mkdir()
    config = repo / "studio.local.json"
    _write_json(config, {"station": str(paths["local"]), "entities": {"unit": str(paths["entity"])}})
    fake_opcos_resolver(tmp_path, paths["opcos"])
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path))
    canon = "WS_AGENT_VIDEO_STUDIO"
    monkeypatch.setenv(canon, str(paths["canonical"]))
    monkeypatch.setenv("VIDEO_STATION", str(paths["one"]))
    monkeypatch.setenv("VIDEO_ROOT", str(paths["two"]))

    assert _env.resolve_station(paths["explicit"], entity="unit") == (str(paths["explicit"]), "--station")
    assert _env.resolve_station(entity="unit") == (str(paths["canonical"]), canon)
    monkeypatch.delenv(canon)
    assert _env.resolve_station(entity="unit") == (str(paths["entity"]), "studio.local.json")
    for name, path in (("VIDEO_STATION", paths["one"]), ("VIDEO_ROOT", paths["two"])):
        with pytest.warns(DeprecationWarning, match=name):
            assert _env.resolve_station() == (str(path), name)
        monkeypatch.delenv(name)
    assert _env.resolve_station() == (str(paths["local"]), "studio.local.json")
    config.unlink()
    assert _env.resolve_station() == (str(paths["opcos"]), "opcos")
    monkeypatch.delenv("OPCOS_ROOT")
    assert _env.resolve_station() == (str(repo / "workspaces"), "workspaces")


@pytest.mark.parametrize("name", ["VIDEO_STATION", "VIDEO_ROOT"])
def test_stale_legacy_root(tmp_path, monkeypatch, name):
    monkeypatch.setenv(name, str(tmp_path / "missing"))
    with pytest.raises(ContractError, match="WS_STALE_LEGACY_ENV") as err:
        _env.resolve_station()
    assert err.value.code == 2


@pytest.mark.parametrize("kind", [
    ".claude/plugins/cache", ".codex/plugins", ".gemini/config/plugins", "site-packages",
])
def test_cached_install_needs_station(tmp_path, monkeypatch, kind):
    repo = tmp_path / kind / "video"
    (repo / ".git").mkdir(parents=True)
    monkeypatch.setenv("VIDEO_STUDIO_REPO", str(repo))
    assert _env.resolve_station() == (None, "unset")
    with pytest.raises(StationMissing, match="WS_STATION_UNSET") as err:
        _env.station_dir()
    assert err.value.code == 3
    with pytest.raises(StationMissing, match="WS_STATION_UNSET"):
        _env.resolve_station(repo / "data")
    assert not (repo / "workspaces").exists()


@pytest.mark.parametrize("repo_key", ["video", "voice"])
@pytest.mark.parametrize("kind", ["relative", "multiline"])
def test_opcos_checks_output(tmp_path, monkeypatch, repo_key, kind):
    resolver = tmp_path / "system/operations/lib/ws_resolve.py"
    resolver.parent.mkdir(parents=True)
    stdout = "relative/path" if kind == "relative" else f"{tmp_path}\n{tmp_path}"
    resolver.write_text(f"print({stdout!r})\n", encoding="utf-8")
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path))
    _fake_voice_repo(monkeypatch, lambda: (None, "unset"))
    lookup = _env.resolve_station if repo_key == "video" else _env.voice_station
    with pytest.raises(ContractError, match="đúng một đường tuyệt đối"):
        lookup()


@pytest.mark.parametrize("source", ["WS_AGENT_VOICE_STUDIO", "opcos"])
def test_new_voice_source_label(tmp_path, monkeypatch, source):
    _fake_voice_repo(monkeypatch, lambda: (str(tmp_path), source))
    assert _env.voice_station() == str(tmp_path)


def test_voice_precedence(tmp_path, monkeypatch, fake_opcos_resolver):
    vid = tmp_path / "framework" / "agent-video-studio"
    fake_opcos_resolver(tmp_path, vid)
    monkeypatch.setenv("OPCOS_WORKSPACES", str(tmp_path / "workspaces"))
    _fake_voice_repo(monkeypatch, lambda: (str(tmp_path / "repo-voice"), "studio.local.json"))
    expected = (("WS_AGENT_VOICE_STUDIO", tmp_path / "selected", tmp_path / "selected"),
                ("VOICE_STATION", tmp_path / "legacy", tmp_path / "legacy"),
                ("OMNIVOICE_DIR", tmp_path / "engine" / "omnivoice", tmp_path / "engine"))
    for name, value, _ in expected:
        monkeypatch.setenv(name, str(value))
    for name, _, station in expected:
        assert _env.voice_station() == str(station)
        monkeypatch.delenv(name)
    assert _env.voice_station() == str(tmp_path / "repo-voice")
    _fake_voice_repo(monkeypatch, lambda: (None, "unset"))
    assert _env.voice_station() == str(vid.with_name("agent-voice-studio"))


def test_doctor_prints_changed_destination(tmp_path, monkeypatch, capsys, fake_opcos_resolver):
    first, second = tmp_path / "first", tmp_path / "second"
    for station in (first, second):
        station.mkdir()
        _write_json(station / "station.json", {"contract": doctor.API_VERSION})
    mapping = fake_opcos_resolver(tmp_path, first)
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path))
    for check in ("node_checks", "tool_checks", "reference_checks", "runtime_libs_checks"):
        monkeypatch.setattr(doctor, check, lambda *args: [])
    for check in ("chromium_check", "font_check", "telemetry_check", "voice_check", "skills_check",
                  "render_check"):
        monkeypatch.setattr(doctor, check, lambda *args: doctor._check("fixture", True, "ok"))
    for station in (first, second):
        _write_json(mapping, {"agent-video-studio": str(station)})
        assert doctor.main(["--offline", "--json"]) == 0
        printed = capsys.readouterr()
        assert last_json(printed.out)["station"] == str(station)
        assert any(f"{station} (opcos)" in line for line in printed.err.splitlines())
        if station == second:
            assert f"{first} (opcos)" not in printed.err


@pytest.fixture
def resolver_tree(tmp_path):
    root = tmp_path / "plugin"
    (root / "scripts").mkdir(parents=True)
    script = root / "scripts/station_resolve.py"
    shutil.copyfile(REPO / "scripts/station_resolve.py", script)
    manifest = root / "workspace.station.json"
    shutil.copyfile(REPO / manifest.name, manifest)
    station = tmp_path / "video-station"
    station.mkdir()
    return script, manifest, station


def _slot(resolver_tree, *args):
    script, _, station = resolver_tree
    return subprocess.run(
        [sys.executable, "-B", str(script), "slot", "projects", "--station", str(station), *args],
        capture_output=True, encoding="utf-8", timeout=30,
    )


def test_projects_slot_script(resolver_tree, monkeypatch):
    _, _, station = resolver_tree
    default_dir = station / "projects"
    default_dir.mkdir()
    default = _slot(resolver_tree)
    assert default.returncode == 0, default.stderr
    assert default.stdout.splitlines() == [str(default_dir)]
    custom = station / "work" / "episodes"
    _write_json(station / "station.json", {"slots": {"projects": "work/episodes"}})
    result = _slot(resolver_tree, "--ensure")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(custom)]
    assert custom.is_dir()
    assert _env.projects_dir(station) == str(custom)
    monkeypatch.setenv("WS_AGENT_VIDEO_STUDIO__SLOT_PROJECTS", str(default_dir))
    assert _env.projects_dir(station) == str(default_dir)


@pytest.mark.parametrize(("mutation", "code", "label"), [
    ("no-manifest", 2, "WS_BAD_MANIFEST"),
    ("invalid-json", 2, "WS_BAD_MANIFEST"),
    ("duplicate-key", 2, "WS_BAD_MANIFEST"),
    ("outside", 2, "WS_SLOT_OUTSIDE_STATION"),
    ("no-directory", 3, "WS_SLOT_MISSING"),
])
def test_resolver_mutations(resolver_tree, mutation, code, label):
    _, manifest, station = resolver_tree
    if mutation == "no-manifest":
        manifest.unlink()
    elif mutation == "invalid-json":
        manifest.write_text("{", encoding="utf-8")
    elif mutation == "duplicate-key":
        manifest.write_text('{"version": 2, "version": 2}', encoding="utf-8")
    elif mutation == "outside":
        _write_json(station / "station.json", {"slots": {"projects": "../escape"}})
    result = _slot(resolver_tree)
    assert result.returncode == code, (result.stdout, result.stderr)
    assert result.stdout == ""
    assert label in result.stderr


def test_distributed_manifest_matches_source():
    assert (REPO / "video_studio/workspace.station.json").read_bytes() == (
        REPO / "workspace.station.json").read_bytes()
