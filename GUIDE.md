# agent-video-studio guide

*[Tiếng Việt](GUIDE.vi.md)*

This repo builds videos for agents: from one JSON spec file to a 16:9 news video and a 9:16 short
with HyperFrames, narrated through the voice repo `agent-voice-studio`. It runs on Windows and
macOS; the framework (commands, station, tests) is checked on both, while real renders have
measurements on Windows only.

## 1. Let an AI install it

Open the AI app you use (Claude Code, Codex or Antigravity) and paste the request below exactly as written. The agent reads the [install guide written for agents](INSTALL.md), checks the machine, **asks you first** before installing any extra software, then installs, checks and reports back step by step.

```text
Install Agent Video Studio on this machine (Windows or macOS) for the AI app you are running in.
Single source: https://github.com/OPC-VN/agent-video-studio
First read the agent guide at
https://raw.githubusercontent.com/OPC-VN/agent-video-studio/main/INSTALL.md
(if the link cannot be opened, clone the repo and read its INSTALL.md), then follow every step:
check the machine, ask me before installing software or anything needing admin rights, clone to a
safe folder (not OneDrive/iCloud/Desktop), install into the repo's .venv, set up the station, run
doctor, try the sample.
Rules: only run commands from that repo or INSTALL.md; do not change system policy; never read or
write passwords/keys; on any error stop and explain in plain words.
Finish with a summary: repo path, station, every doctor line, software added, and what I need to
do next.
```

The Claude Desktop chat tab cannot run commands — use the app's Code tab, or install by hand as in section 3 ([why](#claude-desktop-chat-tab)).

## 2. Prepare the machine

| Needed | Windows | macOS |
|---|---|---|
| Git | `winget install Git.Git` | `brew install git` |
| Python ≥ 3.10 | python.org or `winget install Python.Python.3.12` | `brew install python@3.12` |
| Node ≥ 22 | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| ffmpeg + ffprobe (built with libfreetype + libass) | `winget install Gyan.FFmpeg` | `brew install ffmpeg-full` (keg-only, found automatically — the core `ffmpeg` formula lacks `drawtext`/`subtitles`) |
| Inter font | download from rsms.me/inter and install | `brew install --cask font-inter` |

If a tool is not on PATH, set `NODE_DIR` / `FFMPEG_DIR` to the folder that holds it. Detailed
install commands for each tool on each operating system:
[docs/INSTALL.md](docs/INSTALL.md#1-thứ-phải-có-trước) (Vietnamese).

## 3. Install by hand

Windows (PowerShell):

```powershell
$Parent = $HOME          # parent folder you choose for the studio repos (any name works)
git clone https://github.com/OPC-VN/agent-video-studio (Join-Path $Parent 'agent-video-studio')
cd (Join-Path $Parent 'agent-video-studio')
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install -e .
.\.venv\Scripts\video-studio init --yes
# Told "this machine already has a video station at …" (code 2) and you want to use that one? Run instead:
#   .\.venv\Scripts\video-studio init --mode separate
.\.venv\Scripts\video-studio doctor
```

macOS (Terminal) — first install Xcode Command Line Tools (`xcode-select --install`) and Homebrew
(install it yourself from brew.sh), then `brew install python@3.12 node ffmpeg-full git`
(`ffmpeg-full`, not `ffmpeg`: the core formula lacks `drawtext`/`subtitles`). Call `python3.12`
by name: the Mac's own `python3` is only 3.9, below the minimum.

```sh
PARENT="$HOME"           # parent folder you choose for the studio repos (any name works)
git clone https://github.com/OPC-VN/agent-video-studio "$PARENT/agent-video-studio"
cd "$PARENT/agent-video-studio"
python3.12 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/video-studio init --yes
# Told "this machine already has a video station at …" (code 2) and you want to use that one? Run instead:
#   .venv/bin/video-studio init --mode separate
.venv/bin/video-studio doctor
```

`video-studio doctor` installs nothing: it names what is missing and how to install it. To run
the repo's test suite, also install the test extra: `pip install -e ".[test]"`.

Keep the repo in a local folder, **not** inside OneDrive, iCloud Drive, Google Drive or Dropbox:
cloud sync breaks `.venv` and uploads your render scratch too.

`init --yes` creates the **station** — where in-progress projects, scratch and cache live. On an
ordinary machine (no `OPCOS_WORKSPACES` variable) the station is `workspaces/` inside the repo; Git
ignores that whole folder, so your data never enters the source code. On a machine installed with
OpcOS (`OPCOS_WORKSPACES` set) the station is `<variable>/video`; to keep the station inside the
repo there, run `video-studio init --mode embedded --yes`. To put the station somewhere else (shared
between machines, or the repo is your own public one): set `VIDEO_STATION` to that folder, or run
`video-studio init --station <folder>`. The two modes and how to choose: section 6; the station's
folder tree: [docs/WORKSPACE.md](docs/WORKSPACE.md).

## 4. Reading `doctor`

Each line is one thing it checked. The exit code tells you what to do next:

| Code | Meaning | What to do |
|---|---|---|
| `0` | Usable (possibly with warnings) | Go on to the sample |
| `2` | Configuration is wrong | Read the error line and fix the configuration — installing more will not help |
| `3` | A tool or the station is missing | Follow the `→` line under each error |

HyperFrames downloads its Chromium on the first render; if the machine has no network at render
time, run `npx --yes hyperframes@<pinned version> browser ensure` beforehand — the exact command
`doctor` prints. To turn off HyperFrames telemetry (on by default): `npx --yes hyperframes@<pinned
version> telemetry disable`, once per machine, best before the first `doctor` (INSTALL.md section 7).

## 5. The first sample

The news video needs a local GSAP whose SHA-256 has been checked. First look at the library plan:

```text
video-studio libs plan gsap
```

Once you agree to the download (address, licence and size cap are in the plan), run:

```text
video-studio libs fetch gsap --yes
video-studio libs status
```

Without `--yes`, `fetch` only prints the plan and exits with code 2; it never asks or downloads on
its own. Without GSAP, doctor reports WARN and a news render stops with code 3; a file whose hash
does not match is refused.

Narration needs the voice repo `agent-voice-studio` cloned **next to** this one, with its
`[engine]` extra installed into **this repo's own `.venv`**, plus a default voice — commands for
each operating system are in [INSTALL.md section 5b](INSTALL.md#5b-lồng-tiếng-tuỳ-chọn-nặng--hỏi-trước).
Once that is in place, build the two-scene sample news video:

```text
video-studio render --project news --input samples/news-mini/spec.json --brand samples/news-mini/brand.json --out out/news-mini --json
```

The expected result and how to compare two machines: [samples/news-mini/EXPECTED.md](samples/news-mini/EXPECTED.md).
Without the voice repo the command stops with code 3 and prints the install command — that is the
correct result.

## 6. Choose where the station lives

`video-studio init` asks you to pick one:

- **embedded** (recommended for new users) — the station is `workspaces/` inside the repo, ignored
  by git. One folder holds everything. Do not delete the repo folder to reinstall: your projects
  live there.
- **separate** — the station has its own folder, which you choose (for example `<OPCOS_WORKSPACES>/video`). Suits several machines or a
  repo that is your own public one. Set `VIDEO_STATION` so every other tool finds it.

A station that was already chosen — the `VIDEO_STATION` variable, or an earlier `separate` choice
saved in `studio.local.json` — is used as before, without asking. `--yes` never asks. When
`OPCOS_WORKSPACES` is set, `--yes` (and any unattended run: a pipe, or `--non-interactive`) goes to
`<variable>/video`; interactively you get one question (Enter accepts `<variable>/video`, or type
another path). When it is not set, `--yes` uses `<repo>/workspaces`, and `--non-interactive` without
`--yes` or `--mode` exits with code 2. To keep the station inside the repo on a machine that has
`OPCOS_WORKSPACES`, run `init --mode embedded --yes`. An embedded station that already holds data
and has no recorded choice wins over the variable: it is kept (you are asked "keep or move" once; type
`chuyen` to move it into `<variable>/video`). An older `<repo>/workspace` (singular) station is
still recognised, with a one-line reminder to rename it to `workspaces`. To point at any other
station use `init --station DIR` (or `--migrate` for an old layout).

## 7. Adopt an existing station

An older layout (`news/`, `topstory/` directly at the station root) moves to the new layout with:

1. `video-studio init --station <station> --migrate --dry-run` — read the plan: what moves, what
   gets pinned, what stays untouched.
2. If it looks right, run it again without `--dry-run`. Close any browser/preview holding files
   in the station first.
3. To reverse it: `video-studio init --station <station> --undo`.

## 8. HyperFrames version

Renders always use one exact version (`HYPERFRAMES_VERSION`, or `hyperframes_version` in
`station.json`). `video-studio doctor --check-updates` reports newer releases; upgrading is a
deliberate step — render a test, compare, then switch.

## 9. The three jobs

| What you have | Command |
|---|---|
| Data (a news recap, a deep dive) and you want a video | `video-studio render --project topstory --input spec.json --out <dir>` |
| A silent video and a narration script | `video-studio narrate --video in.mp4 --file script.txt --out final.mp4 --profile <name>` |
| Real recorded footage | `video-studio edit --footage <dir> --out <dir>` |

To inspect before rendering: `video-studio preview --project <name>` (Ctrl+C to stop).

Narration needs the **voice repo (`agent-voice-studio`, cloned next to this one) installed with
its `[engine]` extra into this repo's own `.venv`**, plus a default voice — see `INSTALL.md`
section 5b and the "which venv" section of `docs/INSTALL.md`. That is the single most common
mistake.

## 10. Updating, backing up, keeping your work safe

```
video-studio backup --out backup.zip      # zips the station, minus scratch and cache
video-studio migrate --to separate        # moves an embedded station out of the repo; asks where (needs --station without a terminal)
video-studio update                       # git pull --ff-only, never cleans
```

- `video-studio update` — `git pull --ff-only`; it never deletes your changes.
- `video-studio backup --out <file>.zip` — packs the whole station (minus scratch and cache) before
  anything big.

Which folders are safe to delete: `docs/WORKSPACE.md`.

## 11. Moving to another machine

```
video-studio export --out pack.zip --personal --include music   # only your own material
video-studio import --in pack.zip --dry-run                     # see what it would write
video-studio import --in pack.zip                               # unpack into the station
```

`--personal` takes `projects/*/assets` plus exactly the folders you name with `--include`;
scratch, cache, virtualenvs and a vendored `.git` tree never enter the pack. Drop `--personal`
to pack the whole station.

`import` never overwrites: it skips existing files and prints their names so you decide. Pass
`--overwrite` when you really mean it. On a new machine run `video-studio init --station <dir>`
first, then `import`.

## 12. AI apps (hosts)

A "host" is the app that runs an AI agent. This repo has **no MCP server**: everything goes through
the `video-studio` command in a terminal, so installing works the same in every host that has a
command tool. The easiest route: paste the prompt from section 1 (the original lives in
[INSTALL.md](INSTALL.md#prompt-copy-dán)) into the app you use.

| You use | Can run `video-studio` | Reads its instructions from | Guide |
|---|---|---|---|
| Claude Code (terminal, IDE, the Claude app's Code tab) | Yes | `.claude/CLAUDE.md` → `AGENTS.md` | [Claude Code](#claude-code) |
| Codex (CLI and desktop) | Yes | `AGENTS.md` | [Codex](#codex) |
| Google Antigravity | Yes | `GEMINI.md` → `AGENTS.md` | [Antigravity](#google-antigravity) |
| Claude Desktop, chat tab | **No** | — | [Claude Desktop](#claude-desktop-chat-tab) |

### How a host finds the skills

The single source of the 40 skills is [`skills/`](skills/) in the repo; there is **no** copy in the
station. There are three routes, each checked to a different degree — stated plainly so you do not
assume a route nobody has tried already works:

| Route | How | Status |
|---|---|---|
| Adapters at the repo root | Open the **repo folder** in the host. `.claude/skills/<name>/SKILL.md` (Claude Code) and `.agents/skills/<name>/SKILL.md` (Codex, Antigravity) carry only `name` + `description` and point the agent back to the real skill in `skills/` | Same pattern as the sibling data repo; a load on each real host has not been recorded for this repo yet |
| Read straight from the repo | Tell the agent: "read `skills/video-routing/SKILL.md` and follow it" | Works in any host that can read files — the fallback when a host does not pick up the adapters |
| Plugin manifest | `.claude-plugin/` and `.codex-plugin/` at the repo root | **Not checked** on a real host |

`python scripts/build_host_adapters.py` generates the adapters from `skills/`; `--check` reports
drift and `tests/test_host_adapters.py` goes red if you forget to regenerate. After `git pull`,
reopen the host so it reads the new skill text. A station built by a release before 0.2.0 still
holds old copies: `video-studio init --station <station> --migrate` removes them (with a log;
`--undo` restores them).

### No host configuration is changed

The installer never writes to a host's configuration files (`~/.claude.json`,
`~/.codex/config.toml`, `~/.gemini/…`). So `video-studio uninstall` has nothing to remove on the
host side either; it removes only what the installer put into the station and the repo, and keeps
the station.

### Claude Code

To let the agent install it: paste the section 1 prompt into Claude Code (terminal, IDE, or the
Claude app's Code tab). To install yourself: [section 3](#3-install-by-hand). Installing is the
same on Windows and macOS — only the `.venv` path differs (`.\.venv\Scripts\video-studio` or
`.venv/bin/video-studio`).

Claude Code reads [`.claude/CLAUDE.md`](.claude/CLAUDE.md), which loads [`AGENTS.md`](AGENTS.md)
through the line `@../AGENTS.md` (the path is relative to the file holding the `@` line) — the
code/data boundary and the video rules live there. Open the **repo folder** as the working folder.

**Skills:** the sure way is to tell Claude "read `skills/video-routing/SKILL.md` and follow it" —
the routing skill points to the others. With the repo folder open, Claude Code also sees the
`.claude/skills/` adapters at the repo root, each pointing to its real skill
([how it works](#how-a-host-finds-the-skills)). The `.claude-plugin/` manifest is in the repo but
not checked on a real Claude Code.

**Check after installing:** have Claude run `video-studio doctor` and copy every line. `render`
stays `NOT_CHECKED` until you build the [`samples/news-mini`](samples/news-mini/EXPECTED.md) sample.

The installer does not change Claude Code's configuration. To remove: `video-studio uninstall`
(keeps the station).

### Codex

To let the agent install it: paste the section 1 prompt into Codex (CLI or the desktop app — both
share one configuration). To install yourself: [section 3](#3-install-by-hand).

Codex reads [`AGENTS.md`](AGENTS.md) at the repo root directly. Open the **repo folder** as the
project; Codex desktop asks whether to trust the folder — accept so the agent can run commands in it.

**Sandbox:** the Codex sandbox may block `winget`/`brew`, block the network (during `pip install`,
or when HyperFrames downloads Chromium) or block writes outside the project folder (a station
outside the repo). When it blocks, do **not** change the sandbox settings to get around it: hand
the exact command to the user to run in an ordinary terminal and paste the result back. The
default station `workspaces/` is inside the repo, so no outside writes are needed.

**Skills:** the sure way is to tell Codex "read `skills/video-routing/SKILL.md` and follow it".
With the repo folder open, Codex also sees the `.agents/skills/` adapters at the repo root, each
pointing to its real skill ([how it works](#how-a-host-finds-the-skills)). The `.codex-plugin/`
manifest is in the repo but not checked on a real Codex.

**Check after installing:** `video-studio doctor`, copy every line; the
[`samples/news-mini`](samples/news-mini/EXPECTED.md) sample if the machine has the render tools.

The installer does not change `~/.codex/config.toml`. To remove: `video-studio uninstall` (keeps
the station).

### Google Antigravity

To let the agent install it: paste the section 1 prompt into Antigravity. To install yourself:
[section 3](#3-install-by-hand).

Antigravity reads [`GEMINI.md`](GEMINI.md), which points to [`AGENTS.md`](AGENTS.md). Open the
**repo folder** as the workspace.

**Skills:** the sure way is to tell the agent "read `skills/video-routing/SKILL.md` and follow it".
With the repo folder open, the `.agents/skills/` adapters at the repo root point to each real skill
([how it works](#how-a-host-finds-the-skills)).

**Check after installing:** `video-studio doctor`, copy every line; the
[`samples/news-mini`](samples/news-mini/EXPECTED.md) sample if the machine has the render tools.

No install on Antigravity has been recorded yet — if you are the first, report the `doctor` lines
so the repo can update this section. The installer does not change Antigravity's configuration.
To remove: `video-studio uninstall` (keeps the station).

### Claude Desktop (chat tab)

The Claude Desktop chat tab **cannot run commands**, and this repo has no MCP server to attach
there — so the chat tab can neither install nor use Agent Video Studio.

Two alternatives:

- Use the Claude app's own **Code tab** (that is Claude Code): follow [Claude Code](#claude-code).
- Use [Codex](#codex) or [Antigravity](#google-antigravity).

For questions only in the chat tab: install by hand as in [section 3](#3-install-by-hand) in a
terminal, then paste the `video-studio doctor` output into the chat for an explanation.

## Further reading

[README.md](README.md) · [documents in `docs/`](docs/index.md) · [command contract and exit
codes](docs/CONTRACT.md) · [changelog](CHANGELOG.md) (Vietnamese)
