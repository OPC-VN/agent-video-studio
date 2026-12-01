"""Film styles from the lemo-opuscar library: MIT-only index, pinned fetch, no script runs (RQ-081 SPR-27, SC7).

The text under tests/fixtures/lemo-mini is written for these tests; no text of the real library
is copied into this repo. The real source is reached only by `video-studio styles fetch --yes`.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from video_studio import _env, cli, styles
from video_studio.contract import ContractError, EngineError, StationMissing

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "lemo-mini" / "src"
GIT = shutil.which("git")
needs_git = pytest.mark.skipif(GIT is None, reason="git not installed")
EXCLUDED = ("archive-lighttable", "living-screencast")
INDEX_KEYS = {"slug", "en", "aka", "category_en", "uses", "by", "needs_image", "frame_sec", "dur", "style_md"}


def _git(cwd, *args):
    return subprocess.run([GIT, "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args], cwd=cwd,
                          check=True, capture_output=True, text=True).stdout.strip()


def _last_json(capsys):
    return json.loads(capsys.readouterr().out.strip().splitlines()[-1])


@pytest.fixture
def source_repo(tmp_path):
    """A local git repo shaped like the library, built from the fixture tree. -> (file URL, commit SHA)."""
    src = tmp_path / "source"
    shutil.copytree(FIXTURE, src)
    # A script a careless installer would run. Written here, not kept in the tree: a committed *.sh
    # would join the repo's shell-script gate (tests/test_ps1_portable.py).
    script = src / "plugin" / "skills" / "fixture" / "scripts" / "setup.sh"
    script.parent.mkdir(parents=True)
    script.write_bytes(b'#!/bin/sh\necho ran > "$FIXTURE_MARKER"\n')
    _git(src, "init", "-q", ".")
    _git(src, "config", "uploadpack.allowAnySHA1InWant", "true")
    _git(src, "add", "-A")
    _git(src, "commit", "-q", "-m", "fixture")
    return src.as_uri(), _git(src, "rev-parse", "HEAD")


@pytest.fixture
def fixture_lock(source_repo, monkeypatch):
    url, sha = source_repo
    lock = styles.load_lock()
    lock["upstream"] = dict(lock["upstream"], url=url, sha=sha)
    monkeypatch.setattr(styles, "load_lock", lambda path=None: lock)
    return lock


def _files(dest):
    return sorted(p.relative_to(dest).as_posix() for p in Path(dest).rglob("*")
                  if p.is_file() and ".git" not in p.relative_to(dest).parts)


# ── the index: MIT fields only ───────────────────────────────────────────────────────────

def test_index_keeps_only_the_allowed_keys_and_drops_line():
    index = styles.build_index(FIXTURE / "styles")
    assert all(set(e) == INDEX_KEYS for e in index)
    text = json.dumps(index)
    assert "must never reach the index" not in text           # the `line` sentence
    assert "Fixture film" not in text and '"cn"' not in text   # film name and Chinese fields stay out


def test_index_skips_the_template_and_flags_excluded_slugs():
    index = {e["slug"]: e for e in styles.build_index(FIXTURE / "styles")}
    assert "my-style" not in index and "_template" not in index
    assert set(index) == {"alpha-sketch", "beta-print", "gamma-craft", *EXCLUDED}
    assert all(index[s]["style_md"] is None for s in EXCLUDED)
    assert index["alpha-sketch"]["style_md"] == "styles/alpha-sketch/STYLE.md"


def test_index_field_values():
    built = styles.build_index(FIXTURE / "styles")
    index = {e["slug"]: e for e in built}
    assert index["alpha-sketch"]["aka"] == ["Alpha"] and index["beta-print"]["aka"] == []
    assert index["beta-print"]["needs_image"] is True and index["alpha-sketch"]["needs_image"] is False
    assert index["gamma-craft"]["by"] == {"name": "Fixture Author", "url": "https://example.invalid/author"}
    assert index["alpha-sketch"]["by"] is None
    assert built[0]["slug"] == "alpha-sketch"                  # ordered by num


# ── fetch: pinned SHA, allowed paths only, nothing runs ──────────────────────────────────

@needs_git
def test_fetch_checks_out_exactly_the_pinned_sha(tmp_path, source_repo):
    url, sha = source_repo
    dest = tmp_path / "runtime" / "lemo"
    result = styles.fetch(dest, source=url, sha=sha)
    assert result["sha"] == sha
    assert _git(dest, "rev-parse", "HEAD") == sha


@needs_git
def test_fetch_wrong_sha_fails_and_leaves_nothing(tmp_path, source_repo):
    url, _ = source_repo
    dest = tmp_path / "runtime" / "lemo"
    with pytest.raises((ContractError, EngineError)):
        styles.fetch(dest, source=url, sha="0" * 40)
    assert not dest.exists()


@needs_git
def test_fetch_takes_only_the_allowed_paths(tmp_path, source_repo):
    url, sha = source_repo
    dest = tmp_path / "lemo"
    styles.fetch(dest, source=url, sha=sha)
    assert _files(dest) == ["LICENSE", "REUSE.toml",
                            "styles/alpha-sketch/STYLE.md", "styles/alpha-sketch/style.json",
                            "styles/beta-print/STYLE.md", "styles/beta-print/style.json",
                            "styles/gamma-craft/STYLE.md", "styles/gamma-craft/style.json"]


@needs_git
def test_fetch_never_materialises_the_excluded_slugs(tmp_path, source_repo):
    url, sha = source_repo
    dest = tmp_path / "lemo"
    styles.fetch(dest, source=url, sha=sha)
    for slug in EXCLUDED:
        assert not (dest / "styles" / slug).exists()


@needs_git
def test_fetch_runs_no_hook_and_no_script(tmp_path, source_repo, monkeypatch):
    url, sha = source_repo
    marker = tmp_path / "marker"
    monkeypatch.setenv("FIXTURE_MARKER", str(marker))
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    for name in ("post-checkout", "post-merge", "reference-transaction", "post-update"):
        (hooks / name).write_text('#!/bin/sh\necho hook >> "$FIXTURE_MARKER"\n', encoding="utf-8", newline="\n")
        os.chmod(hooks / name, 0o755)
    template = tmp_path / "template"
    (template / "hooks").mkdir(parents=True)
    for h in hooks.iterdir():
        shutil.copy(h, template / "hooks" / h.name)
    # Every channel a hook can arrive by: template dir, hooksPath through the environment.
    monkeypatch.setenv("GIT_TEMPLATE_DIR", str(template))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.hooksPath")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", str(hooks))
    styles.fetch(tmp_path / "lemo", source=url, sha=sha)
    assert not marker.exists(), "a git hook or a library script ran"
    assert not (tmp_path / "lemo" / "plugin").exists()


@needs_git
def test_fetch_is_idempotent_and_refuses_another_sha(tmp_path, source_repo):
    url, sha = source_repo
    dest = tmp_path / "lemo"
    styles.fetch(dest, source=url, sha=sha)
    assert styles.fetch(dest, source=url, sha=sha)["already"] is True
    other = tmp_path / "source"
    (other / "styles" / "alpha-sketch" / "STYLE.md").write_text("changed\n", encoding="utf-8")
    _git(other, "commit", "-aqm", "second")
    with pytest.raises(ContractError):
        styles.fetch(dest, source=url, sha=_git(other, "rev-parse", "HEAD"))


def test_missing_git_is_exit_3(tmp_path, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda *a, **k: None)
    with pytest.raises(StationMissing):
        styles.fetch(tmp_path / "lemo", source="file:///nowhere", sha="0" * 40)


def test_dest_must_not_be_a_file(tmp_path):
    (tmp_path / "lemo").write_text("x", encoding="utf-8")
    with pytest.raises(ContractError):
        styles.fetch(tmp_path / "lemo", source="file:///nowhere", sha="0" * 40)


# ── the command: exit codes follow docs/CONTRACT.md ──────────────────────────────────────

@pytest.fixture
def cli_env(tmp_path, monkeypatch, fixture_lock):
    dest = tmp_path / "runtime" / "lemo"
    index = tmp_path / "style-index.json"
    index.write_text(json.dumps(styles.build_index(FIXTURE / "styles")), encoding="utf-8")
    monkeypatch.setattr(styles, "dest_dir", lambda: str(dest))
    monkeypatch.setattr(styles, "index_path", lambda: str(index))
    return dest


@pytest.mark.parametrize("slug", EXCLUDED)
def test_show_an_excluded_slug_is_exit_2(cli_env, slug):
    assert styles.main(["show", slug]) == 2
    assert styles.main(["show", slug, "--json"]) == 2


def test_show_an_unknown_slug_is_exit_2(cli_env):
    assert styles.main(["show", "no-such-style"]) == 2


@needs_git
def test_fetch_needs_confirmation(cli_env):
    assert styles.main(["fetch"]) == 2
    assert not cli_env.exists()


def test_show_before_fetch_is_exit_3(cli_env, capsys):
    assert styles.main(["show", "alpha-sketch"]) == 3
    assert "styles fetch --yes" in capsys.readouterr().err


@needs_git
def test_fetch_list_show_roundtrip(cli_env, capsys):
    assert styles.main(["fetch", "--yes", "--json"]) == 0
    assert _last_json(capsys)["sha"]
    assert styles.main(["list", "--json"]) == 0
    listed = {e["slug"]: e for e in _last_json(capsys)["items"]}
    assert listed["alpha-sketch"]["available"] is True
    assert listed["archive-lighttable"]["available"] is False
    assert styles.main(["show", "gamma-craft", "--json"]) == 0
    shown = _last_json(capsys)
    assert Path(shown["style_md_path"]).read_text(encoding="utf-8").startswith("# Gamma Craft")
    assert shown["style"]["by"]["name"] == "Fixture Author"


def test_list_filters_by_category_and_text(cli_env, capsys):
    assert styles.main(["list", "--category", "print", "--json"]) == 0
    assert [e["slug"] for e in _last_json(capsys)["items"]] == ["beta-print"]
    assert styles.main(["list", "--q", "lessons", "--json"]) == 0
    assert [e["slug"] for e in _last_json(capsys)["items"]] == ["alpha-sketch"]


# ── wiring: lock, command table, runtime need, private install branch ────────────────────

def test_lock_pins_a_full_sha_and_the_two_excluded_slugs():
    lock = styles.load_lock()
    assert lock["resource"] == "engines/lemo-opuscar"
    assert len(lock["upstream"]["sha"]) == 40 and set(lock["upstream"]["sha"]) <= set("0123456789abcdef")
    assert lock["upstream"]["url"].startswith("https://github.com/")
    assert tuple(lock["upstream"]["exclude_slugs"]) == EXCLUDED
    assert lock["upstream"]["license_index"] == "MIT"


def test_styles_command_is_registered():
    assert cli.COMMANDS["styles"][0] == "video_studio.styles"


def test_runtime_need_is_declared():
    needs = json.loads((ROOT / "opcos-runtime.json").read_text(encoding="utf-8"))["needs"]
    assert {"scope": "own", "category": "engines", "key": "lemo-opuscar", "install": {"kind": "files"}} in needs


def test_private_runtime_branch_is_opt_in(tmp_path):
    repo = tmp_path / "repo"
    (repo / "video_studio").mkdir(parents=True)
    (repo / "pyproject.toml").write_text("", encoding="utf-8")
    env = {"VIDEO_STUDIO_REPO": str(repo)}
    home = str(tmp_path / "h")
    assert _env.runtime_root(environ=env, home=home, isfile=lambda p: False) is None
    root = _env.runtime_root(environ=env, home=home, isfile=lambda p: False, repo_fallback=True)
    assert Path(root) == repo / "runtime"
    assert _env.runtime_resource("engines", "lemo-opuscar", environ=env, home=home, isfile=lambda p: False,
                                 repo_fallback=True) == os.path.join(root, "engines", "agent-video-studio", "lemo-opuscar")
    # an OpcOS root still wins over the private branch
    assert _env.runtime_root(environ={**env, "OPCOS_RUNTIME": "/r"}, home=home, isfile=lambda p: False,
                             repo_fallback=True) == "/r"


# ── the committed index and the reference (SC7) ──────────────────────────────────────────

INDEX = ROOT / "skills" / "video-library" / "assets" / "film-styles" / "style-index.json"
REFERENCE = ROOT / "skills" / "video-library" / "references" / "film-styles.md"


def _committed():
    return json.loads(INDEX.read_text(encoding="utf-8"))


def test_committed_index_has_99_styles_97_open():
    index = _committed()
    assert len(index) == 99 and len({e["slug"] for e in index}) == 99
    assert all(set(e) == INDEX_KEYS for e in index)
    assert sum(1 for e in index if e["style_md"]) == 97
    assert {e["slug"] for e in index if e["style_md"] is None} == set(EXCLUDED)
    assert len({e["category_en"] for e in index}) == 15
    assert sorted(e["by"]["name"] for e in index if e["by"]) == ["2nd1st", "EianLu"]
    assert sorted(e["slug"] for e in index if e["needs_image"]) == ["comic-history", "manga-panels", "text-flash-cuts"]
    assert "_template" not in {e["slug"] for e in index} and "my-style" not in {e["slug"] for e in index}


def test_committed_index_holds_no_non_mit_field():
    raw = INDEX.read_text(encoding="utf-8")
    for key in ('"line"', '"line_cn"', '"film"', '"film_cn"', '"cn"', '"category_cn"', '"num"'):
        assert key not in raw
    for e in _committed():
        assert e["style_md"] in (None, f"styles/{e['slug']}/STYLE.md")


def test_index_matches_the_lock_exclusions():
    excluded = set(styles.load_lock()["upstream"]["exclude_slugs"])
    assert excluded == {e["slug"] for e in _committed() if e["style_md"] is None}


def test_the_real_index_loads_through_the_command():
    assert styles.index_path() == str(INDEX)
    assert len(styles.load_index()) == 99


def test_no_style_document_text_is_committed():
    found = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.md")
             if p.name == "STYLE.md" and "fixtures" not in p.relative_to(ROOT).parts and ".git" not in p.relative_to(ROOT).parts
             and ".tmp" not in p.relative_to(ROOT).parts]
    assert not found, f"CC-BY-NC text must stay in the runtime: {found}"


def test_reference_counts_every_category_like_the_index():
    import collections
    counts = collections.Counter(e["category_en"] for e in _committed())
    text = REFERENCE.read_text(encoding="utf-8")
    for category, n in counts.items():
        assert f"| {category} | {n} |" in text, f"{category}: expected {n}"
    assert "**Khi nào đọc:**" in text


def test_skill_links_the_reference_with_a_when_to_read_row():
    skill = (ROOT / "skills" / "video-library" / "SKILL.md").read_text(encoding="utf-8")
    assert "[film-styles.md](references/film-styles.md) | chọn phong cách phim" in skill


# ── after review (SPR-27 RF): exclusions rechecked, strict index loading, cleanup, list without runtime ──

CJK = styles._CJK


def test_index_drops_non_latin_aliases():
    built = {e["slug"]: e for e in styles.build_index(FIXTURE / "styles")}
    assert built["alpha-sketch"]["aka"] == ["Alpha"]            # the Chinese alias in the fixture is dropped
    assert not CJK.search(INDEX.read_text(encoding="utf-8"))


@needs_git
def test_fetch_rechecks_the_excluded_slugs_after_checkout(tmp_path, source_repo, monkeypatch):
    """If a git build ignored the sparse negations, the post-checkout check must still refuse and clean up."""
    url, sha = source_repo
    monkeypatch.setattr(styles, "_patterns", lambda up: list(up["sparse"]))     # no negations: everything matches
    dest = tmp_path / "rt" / "lemo"
    with pytest.raises(ContractError):
        styles.fetch(dest, source=url, sha=sha)
    assert not dest.exists()
    assert [p.name for p in dest.parent.iterdir()] == [], "the staging directory was left behind"


@needs_git
def test_fetch_refuses_a_destination_that_holds_other_files(tmp_path, source_repo):
    url, sha = source_repo
    dest = tmp_path / "lemo"
    dest.mkdir()
    (dest / "notes.txt").write_text("mine", encoding="utf-8")
    with pytest.raises(ContractError):
        styles.fetch(dest, source=url, sha=sha)
    assert [p.name for p in dest.iterdir()] == ["notes.txt"]            # untouched, no .git inserted


def test_fetch_allows_the_file_protocol_only_for_a_local_source():
    assert styles._git_env("x")["GIT_ALLOW_PROTOCOL"] == "https"
    assert styles._git_env("x", allow_file=True)["GIT_ALLOW_PROTOCOL"] == "https:file"


@pytest.mark.parametrize("patch", [{"style_md": "../../x"}, {"style_md": "styles/other/STYLE.md"},
                                   {"slug": 5}, {"dur": "long"}, {"needs_image": "yes"}, {"by": {"url": 3}}])
def test_load_index_rejects_a_malformed_entry(tmp_path, monkeypatch, patch):
    entry = dict(styles.build_index(FIXTURE / "styles")[0], **patch)
    bad = tmp_path / "index.json"
    bad.write_text(json.dumps([entry]), encoding="utf-8")
    monkeypatch.setattr(styles, "index_path", lambda: str(bad))
    with pytest.raises(ContractError):
        styles.load_index()


def test_list_works_without_any_runtime_root(tmp_path, monkeypatch, capsys):
    index = tmp_path / "index.json"
    index.write_text(json.dumps(styles.build_index(FIXTURE / "styles")), encoding="utf-8")
    monkeypatch.setattr(styles, "index_path", lambda: str(index))

    def no_root():
        raise StationMissing("no runtime root")
    monkeypatch.setattr(styles, "dest_dir", no_root)
    assert styles.main(["list", "--json"]) == 0
    items = _last_json(capsys)["items"]
    assert len(items) == 5 and not any(e["available"] for e in items)
