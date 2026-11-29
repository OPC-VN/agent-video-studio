"""Dry run of the MiniMax-H3 install script exactly as docs/MINIMAX-H3.md writes it (SPR-18 FR4.2, FR4.3).

The real `env.ps1` and `install.ps1` here-strings are taken from the guide and run with Windows PowerShell 5.1
in a temporary folder whose path contains a space. FreeVideo is replaced by a fake `freevideo.cmd` that writes a
marker file and one stderr line; nothing is downloaded and the real engine folder is never touched.
"""
import re
import shutil
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

DOC = Path(__file__).resolve().parents[1] / "docs" / "MINIMAX-H3.md"
POWERSHELL = shutil.which("powershell.exe") if sys.platform == "win32" else None

pytestmark = pytest.mark.skipif(POWERSHELL is None, reason="needs Windows PowerShell 5.1")

FAKE_FREEVIDEO = "@echo off\r\necho progress on stderr 1>&2\r\necho ran> \"%~dp0..\\marker.txt\"\r\nexit /b 0\r\n"


def here_string(name: str) -> str:
    """Body of the `@' ... '@ | Set-Content (Join-Path $E '<name>')` block, dedented as a reader copies it."""
    text = DOC.read_text(encoding="utf-8")
    match = re.search(r"@'\n((?:(?!'@).)*?)\n[ \t]*'@ \| Set-Content \(Join-Path \$E '" + re.escape(name) + r"'\)",
                      text, re.S)
    assert match, f"{name} here-string not found in {DOC.name}"
    return textwrap.dedent(match.group(1)) + "\n"


def start_process_line() -> str:
    lines = [line.strip() for line in DOC.read_text(encoding="utf-8").splitlines()]
    found = [line for line in lines if line.startswith("Start-Process powershell.exe")]
    assert len(found) == 1, "expected one Start-Process line in the install guide"
    return found[0]


def make_engine(tmp_path: Path, env_body: str) -> Path:
    engine = tmp_path / "dir with space" / "E"
    (engine / "src").mkdir(parents=True)
    (engine / "src" / "freevideo.cmd").write_bytes(FAKE_FREEVIDEO.encode("ascii"))
    # PowerShell 5.1 reads a BOM-less script as the ANSI code page; the guide's scripts hold Vietnamese text.
    (engine / "env.ps1").write_text(env_body, encoding="utf-8-sig")
    (engine / "install.ps1").write_text(here_string("install.ps1"), encoding="utf-8-sig")
    return engine


def run_install(engine: Path) -> subprocess.CompletedProcess:
    return subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                           "-File", str(engine / "install.ps1")],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
                          stdin=subprocess.DEVNULL)


def status(engine: Path) -> str:
    return (engine / "install.status").read_text(encoding="utf-8-sig").strip()


def test_broken_env_stops_before_the_installer(tmp_path):
    engine = make_engine(tmp_path, "throw 'broken env'\n")
    run_install(engine)
    assert status(engine) == "exit: env"
    assert not (engine / "marker.txt").exists()


def test_env_that_sets_nothing_stops_before_the_installer(tmp_path):
    engine = make_engine(tmp_path, "$x = 1\n")
    run_install(engine)
    assert status(engine) == "exit: env"
    assert not (engine / "marker.txt").exists()


def test_real_env_runs_the_installer_despite_stderr(tmp_path):
    engine = make_engine(tmp_path, here_string("env.ps1"))
    done = run_install(engine)
    assert (engine / "marker.txt").exists(), done.stderr
    assert status(engine) == "exit: 0"
    assert "progress on stderr" in (engine / "install.log").read_text(encoding="utf-8", errors="replace") \
        or "progress on stderr" in (engine / "install.log").read_text(encoding="utf-16", errors="replace")


def test_start_process_line_survives_a_space_in_the_path(tmp_path):
    engine = make_engine(tmp_path, here_string("env.ps1"))
    command = f"$E = '{engine}'; {start_process_line()}"
    subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-Command", command],
                   capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline and not (engine / "install.status").exists():
        time.sleep(0.5)
    assert status(engine) == "exit: 0"
    assert (engine / "marker.txt").exists()


def test_guide_blocks_keep_the_installer_behind_a_check():
    text = DOC.read_text(encoding="utf-8")
    assert "$ErrorActionPreference = 'Continue'" in text
    assert "if ($RT)" in text and "OPCOS_RUNTIME" in text


def step3_block() -> str:
    """The console block of step 3 (plan before download), dedented as a reader copies it."""
    text = DOC.read_text(encoding="utf-8")
    blocks = re.findall(r"```powershell\n(.*?)\n[ \t]*```", text, re.S)
    found = [b for b in blocks if "env.ps1 chưa nạp đúng" in b and "--plan" in b]
    assert len(found) == 1, "expected one step-3 block in the install guide"
    return textwrap.dedent(found[0]) + "\n"


def run_step3(tmp_path: Path, env_body: str) -> Path:
    engine = make_engine(tmp_path, env_body)
    script = engine.parent / "step3.ps1"
    script.write_text(f"$E = '{engine}'\n$SRC = Join-Path $E 'src'\n" + step3_block(), encoding="utf-8-sig")
    subprocess.run([POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(script)],
                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
                   stdin=subprocess.DEVNULL)
    return engine


@pytest.mark.parametrize("env_body", ["throw 'broken env'\n", "$x = 1\n"])
def test_step3_block_does_not_run_the_installer_without_env(tmp_path, env_body):
    engine = run_step3(tmp_path, env_body)
    assert not (engine / "marker.txt").exists()


def test_step3_block_runs_the_installer_with_the_real_env(tmp_path):
    engine = run_step3(tmp_path, here_string("env.ps1"))
    assert (engine / "marker.txt").exists()
