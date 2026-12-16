"""Hợp đồng điểm vào khi dùng bộ phân giải trạm OpcOS."""

import json
from pathlib import Path

import pytest

from video_studio import _env, doctor, station
from video_studio.contract import ContractError


MANIFEST = json.loads((Path(__file__).resolve().parents[1] / "workspace.station.json").read_bytes())
MANIFEST_ERROR = "WS_BAD_MANIFEST: khai trạm không hợp lệ\n  workspace.station.json\n"


@pytest.fixture
def repo(tmp_path, monkeypatch):
    path = tmp_path / "clone"
    (path / ".git").mkdir(parents=True)
    monkeypatch.setenv("VIDEO_STUDIO_REPO", str(path))
    return path


@pytest.fixture
def opcos(tmp_path, monkeypatch, fake_opcos_resolver):
    root = tmp_path / "opcos"
    base = root / "workspaces"
    target = base / "_STUDIOS" / "agent-video-studio"
    mapping = fake_opcos_resolver(root, target)
    monkeypatch.setenv("OPCOS_ROOT", str(root))
    return base, target, mapping


@pytest.fixture
def manifest(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    path = source / "workspace.station.json"
    monkeypatch.setattr(_env, "station_manifest_path", lambda: path)
    return path


def test_repository_manifest_is_utf8_with_lf():
    raw = (Path(_env.package_repo()) / "workspace.station.json").read_bytes()
    assert raw.endswith(b"\n") and b"\r" not in raw
    assert json.loads(raw.decode("utf-8")) == MANIFEST


@pytest.mark.parametrize("change", [
    None,
    {"version": "2"},
    {"repo_key": "agent-wrong-studio"},
    {"station_env": "WS_WRONG"},
    {"area_id": "voice"},
], ids=["missing", "version", "repo_key", "station_env", "area_id"])
def test_init_rejects_bad_manifest_before_writing(opcos, manifest, tmp_path, capsys, change):
    if change is not None:
        manifest.write_text(json.dumps(MANIFEST | change), encoding="utf-8")
    before = set(tmp_path.rglob("*"))

    assert station.init_main(["--mode", "separate", "--yes", "--json"]) == 2
    out, err = capsys.readouterr()
    assert MANIFEST_ERROR in err
    assert json.loads(out)["error"] == MANIFEST_ERROR
    assert set(tmp_path.rglob("*")) == before


def test_init_uses_the_changed_map_destination(opcos, repo):
    _, target, mapping = opcos
    assert station.choose_mode(yes=True).path == str(target)
    changed = target.with_name("trạm mới")
    mapping.write_text(json.dumps({MANIFEST["repo_key"]: str(changed)}), encoding="utf-8")
    assert station.choose_mode(yes=True).path == str(changed)


def test_resolver_is_found_at_parent_of_opcos_workspaces(opcos, repo, monkeypatch):
    base, target, _ = opcos
    monkeypatch.delenv("OPCOS_ROOT")
    monkeypatch.setenv("OPCOS_WORKSPACES", str(base))
    assert station.choose_mode(yes=True).path == str(target)


def test_init_does_not_fall_back_when_explicit_opcos_root_has_no_resolver(
        opcos, tmp_path, monkeypatch, capsys):
    base, _, _ = opcos
    monkeypatch.setenv("OPCOS_WORKSPACES", str(base))
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path / "missing-root"))
    before = set(tmp_path.rglob("*"))
    assert station.init_main(["--yes", "--json"]) == 2
    assert "WS_BAD_CONFIG" in capsys.readouterr().err
    assert set(tmp_path.rglob("*")) == before


def test_explicit_choices_win_before_invalid_opcos_config(repo, tmp_path, monkeypatch):
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path / "missing-root"))
    explicit = tmp_path / "explicit"
    env_station = tmp_path / "env-station"
    old_env_station = tmp_path / "old-env-station"
    local = tmp_path / "local-station"
    env_station.mkdir()
    old_env_station.mkdir()
    (repo / _env.LOCAL_CONFIG).write_text(
        json.dumps({"mode": "separate", "station_path": str(local)}), encoding="utf-8")
    monkeypatch.setenv("VIDEO_STATION", str(env_station))
    monkeypatch.setenv("VIDEO_ROOT", str(old_env_station))
    assert station.choose_mode(station=str(explicit), yes=True).path == str(explicit)
    assert station.choose_mode(yes=True).path == str(env_station)
    monkeypatch.delenv("VIDEO_STATION")
    assert station.choose_mode(yes=True).path == str(old_env_station)
    monkeypatch.delenv("VIDEO_ROOT")
    assert station.choose_mode(yes=True).path == str(local)


def test_standalone_install_keeps_embedded_default(repo):
    assert station.choose_mode(yes=True).path == str(repo / "workspaces")
    assert _env.resolve_station() == (str(repo / "workspaces"), "workspaces")
    assert _env.opcos_station() is None


def test_regular_station_lookup_uses_opcos_destination(opcos, repo):
    _, target, _ = opcos
    assert _env.resolve_station() == (str(target), "opcos")


@pytest.mark.parametrize("code", ["WS_BAD_MANIFEST", "WS_BAD_CONFIG"])
def test_doctor_only_warns_about_resolver_failure(opcos, manifest, monkeypatch, tmp_path, code):
    if code == "WS_BAD_CONFIG":
        monkeypatch.setenv("OPCOS_ROOT", str(tmp_path / "missing-root"))
    warning, = doctor.opcos_station_check("unset")
    assert warning["level"] == "warn" and code in warning["detail"]
    assert len(warning["detail"].splitlines()) == 1


def test_migrate_rejects_bad_manifest_before_prompt_or_write(opcos, repo, manifest, tmp_path):
    (repo / "workspaces").mkdir()
    before = set(tmp_path.rglob("*"))
    with pytest.raises(ContractError) as err:
        station.migrate_to_separate(ask=lambda _: pytest.fail("asked before checking manifest"))
    assert str(err.value) == MANIFEST_ERROR
    assert set(tmp_path.rglob("*")) == before
