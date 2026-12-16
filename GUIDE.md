# agent-video-studio guide

*[Tiếng Việt](GUIDE.vi.md)*

This repo builds videos for agents: from one JSON spec file to a 16:9 news video and a 9:16 short
with HyperFrames, narrated through the voice repo `agent-voice-studio`. It runs on Windows and
macOS; the framework (commands, station, tests) is checked on both; real renders have sample
measurements on Windows and on the Mac, both made before the local-GSAP change — the current build
is not confirmed ([section 3](#platforms-what-has-really-run)).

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

| Needed | Why | Windows | macOS |
|---|---|---|---|
| Git | to clone the repo | `winget install Git.Git` | `brew install git` |
| Python ≥ 3.10 | this package itself | python.org or `winget install Python.Python.3.12` | `brew install python@3.12` — then call `python3.12` by name |
| Node ≥ 22 | HyperFrames runs on Node; every release in use declares `engines.node >= 22` | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| ffmpeg + ffprobe (built with libfreetype + libass) | muxing audio, loudness, cutting, burning subtitles (`subtitles`), text (`drawtext`) — a missing `ffprobe` fails halfway through, not at the start | `winget install Gyan.FFmpeg` | `brew install ffmpeg-full` — keg-only, `video-studio` finds `/opt/homebrew/opt/ffmpeg-full/bin` itself; `brew install ffmpeg` (core) **lacks** `drawtext`/`subtitles`, and `doctor` reports `[WARN] ffmpeg-filters` |
| Inter font | the templates' default font stack | download from rsms.me/inter and install | `brew install --cask font-inter` |

`doctor` accepts the Inter font from **the system fonts or the HyperFrames font store**
(`~/.cache/hyperframes/fonts/`) — a machine that has rendered with HyperFrames once usually has
it already.

If a tool is not on PATH, set `NODE_DIR` / `FFMPEG_DIR` (and `YTDLP_DIR` for yt-dlp, needed only
by `reference fetch`) to the folder that holds it; for another font set `VIDEO_FONT`.

HyperFrames' headless Chromium **downloads itself into the user cache** on the first run
(`~/.cache/hyperframes`); for a machine without network at render time see section 4.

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
OpcOS (`OPCOS_WORKSPACES` set) the station is the destination returned by the OpcOS resolver; to keep the station inside the
repo there, run `video-studio init --mode embedded --yes`. To put the station somewhere else (shared
between machines, or the repo is your own public one): set `WS_AGENT_VIDEO_STUDIO` to that folder, or run
`video-studio init --station <folder>`. The two modes and how to choose: section 6; the station's
folder tree: [docs/WORKSPACE.md](docs/WORKSPACE.md).

### Which venv to install into

This is the most important question of the whole install:

| What you plan to do | Install into |
|---|---|
| Render **with narration** (every news template reads a voice-over) | **this repo's `.venv`** — clone `agent-voice-studio` next to this repo, then `pip install -e "../agent-voice-studio[engine]"` into that same `.venv` |
| Render **silent** only, or just use `init`/`doctor`/`edit` | this repo's `.venv`, no voice repo needed |

Narration goes through `import voice_studio` **inside the same process**: the voice model weighs
gigabytes and loads once per video. With two different venvs there is no way to import it, and the
error shows up halfway through a render, not at install time. The full commands for each operating
system — torch for the right hardware, `voice-studio init --yes`, creating a default voice — are in
[INSTALL.md section 5b](INSTALL.md#5b-lồng-tiếng-tuỳ-chọn-nặng--hỏi-trước). The **`-e`** is
needed: the voice repo finds its station (`<voice-station>`) through the clone.

> **A deliberate exception:** this ecosystem's repo rules say "do not use `pip install -e`". Here
> it is used, because the voice station and the video station are **two live clones** that must
> share a venv and are still edited back and forth; a wheel install would mean repackaging after
> every edit. In exchange, `video-studio update` is just `git pull --ff-only`, never `clean`.

### Extras

```
pip install -e ".[voice]"   # narration + template renders (needs agent-voice-studio in the same venv)
pip install -e ".[edit]"    # footage editing: faster-whisper, pillow, numpy… (heavy)
pip install -e ".[test]"    # run the tests
```

`[voice]` declares a dependency on `agent-voice-studio`, which is **not on PyPI**: install the
voice repo's clone first (`pip install -e "../agent-voice-studio[engine]"`, as in the table
above); the extra then only checks it for you.

### Setting up the station: every `init` flag

```
video-studio init                            # shows the two-option table and waits for your choice
video-studio init --yes                      # never asks: the destination returned by OpcOS when OPCOS_WORKSPACES is set, else the in-repo station
video-studio init --mode separate            # pick the mode directly; asks for the station path if missing
video-studio init --mode embedded --yes      # in-repo station, even on a machine that sets OPCOS_WORKSPACES
video-studio init --station <station folder> # name a station directly (= separate, no question)
video-studio init --non-interactive --yes    # CI / schedules: no questions and no guessing
video-studio init --dry-run                  # print the plan, write nothing
video-studio init --station <station> --migrate # adopt an old-layout station (section 7); --undo reverses it from the journal
```

How the mode is chosen without a flag, the `.env` of `embedded` mode, the station lookup order and
when `init` exits with code 2: [docs/WORKSPACE.md](docs/WORKSPACE.md#hai-chế-độ-đặt-trạm)
(Vietnamese).

### Optional: the original `video-use` for footage editing

`video-studio edit` already ships distilled helpers in the repo — this step is **not needed**.
Install it only to track upstream, or when you need the speaker-aware ASR path:

```
pwsh -File scripts/install-video-use.ps1        # Windows
sh scripts/install-video-use.sh                 # macOS / Linux
video-studio init --station <station>           # records it in station.json
video-studio edit --footage <dir> --out <dir> --backend vendored
```

On a machine with OpcOS the video-use venv lives at
`$OPCOS_RUNTIME/venvs/agent-video-studio/video-use`, created by `install-video-use.ps1 -VenvOnly`
(`install-video-use.sh --venv-only`; it calls `opcos-runtime ensure --repo-dir <repo>` per
`opcos-runtime.json` when the tool exists). The package is installed **as a copy**, not `-e`.
Without OpcOS the venv lives inside the station as before (`<station>/video-use/.venv`). The
`video-use` source is still cloned inside the station until it moves to `plugins/vendor-video-use`.
Only with OpcOS is the venv installed from the copy, so nothing is written into the clone; without
OpcOS it is installed `-e` as before and does write into the clone. This need's package
(`package: "@source"` in `opcos-runtime.json`) always comes from the `--source-dir
venvs/video-use=<copy>` that `install-video-use` passes; calling `ensure` bare, without
`--source-dir`, is wrong (it reports `RT_BAD_NEEDS`). `ensure` hashes the copy's folder tree
(skipping `.git`, `__pycache__`, `*.egg-info`) and does not check git, so the copy carries no
`.git`; new code in the clone ⇒ a new hash ⇒ reinstall (`--upgrade`). The `opcos-runtime` tool is
looked up in `$OPCOS_ROOT/system/operations/runtime/` first, then
`<parent of $OPCOS_RUNTIME>/system/operations/runtime/`. `-VenvOnly` neither clones nor calls git
(it needs an existing `<station>/video-use` clone); `-PrintPlan` only prints the plan (`station=`,
`venv=`, `clone=`, `installer=`) and exits without installing. The Windows venv also holds
`nvidia-cublas-cu12`, `nvidia-cuda-nvrtc-cu12`, `nvidia-cudnn-cu12` (pinned in
`locks/video-use-windows.txt`); without them GPU transcription silently falls back to CPU. Venv
location order: `OPCOS_RUNTIME` → `OPCOS_ROOT/runtime` → `~/OpcOS/runtime` (when
`~/OpcOS/paths.json` exists) → no OpcOS.

### macOS: where it differs from Windows

1. **`python3` is 3.9** on a new Mac (it comes with the Command Line Tools) — create the venv with
   `python3.12`, not `python3`. Homebrew on Apple Silicon lives in `/opt/homebrew/bin`, which must
   be on `PATH`; the user installs Homebrew from brew.sh — an agent does not run that installer for
   them.
2. **The agent's shell does not load `~/.zshrc`/`~/.zprofile`.** Variables or a `PATH` the user
   set there may be invisible to the agent; check with `zsh -lic 'echo $VAR_NAME'` (or `$PATH`)
   rather than `echo` in the agent's shell. Embedded users need no variable — `workspaces/`
   resolves on its own.
3. **No PowerShell by default** — the three `scripts/*.ps1` files are Windows conveniences; on
   macOS call `video-studio …` directly (the video-use installer is `scripts/install-video-use.sh`).
4. **The Chromium pinned to the engine version** is not in the cache yet ⇒ run
   `npx --yes hyperframes@<pinned version> browser ensure` once (needs network). The repo has no
   `browser` subcommand; `doctor` prints the exact `npx` command for the pinned version.
5. **Transcribing on a CPU-only machine** (no CUDA) is much slower. Use a smaller model with
   `VIDEO_WHISPER_MODEL=medium` if you only need timestamps to cut on.

### Platforms: what has really run

| Platform | Framework (CLI, station, tests) | Real renders |
|---|---|---|
| Windows | really run | really run (`news-mini` sample numbers from 29/09/2026, before the local-GSAP change); the current build is not confirmed |
| macOS (Apple Silicon) | CI on every push: package install + full test suite | **the `news-mini` sample really ran before the local-GSAP change** (Mac mini M1, 30/09/2026, numbers in `samples/news-mini/EXPECTED.md`); the current build is not confirmed. CI **deliberately** installs no Node, HyperFrames, ffmpeg or models. The pinned HyperFrames (0.8.54) has not built a real `topstory` video yet |
| Linux | CI runs the skill-versus-`upstream.json` gate | **not checked** |

What is proven on every platform is the **framework**: commands run, the station is built
correctly, the calling contract and exit codes hold. On a Mac the points above are where people
trip most — run `browser ensure` (the `npx` form above) once, then `doctor --json`, before
trusting any schedule.

### Uninstalling

```
video-studio uninstall --dry-run     # preview what would be removed
video-studio uninstall               # remove what the installer placed
pip uninstall agent-video-studio     # then remove the package
```

`uninstall` removes only what `init` placed: `studio.local.json`, skills that a release before
0.2.0 copied into the station (copies you edited are kept), `.env` if it still equals
`.env.example`, and the `pre-commit` hook it installed itself. Removed items are **moved** into
`<station>/.video-studio/runs/<id>/prev/`, never deleted outright; reinstalling just takes
`video-studio init`.

The station is **never touched**: it is your data. To delete it, delete the station folder —
after `video-studio backup --out <file>.zip`.

## 4. Reading `doctor`

Each line is one thing it checked. The exit code tells you what to do next:

| Code | Meaning | What to do |
|---|---|---|
| `0` | Usable (possibly with warnings) | Go on to the sample |
| `2` | Configuration is wrong | Read the error line and fix the configuration — installing more will not help |
| `3` | A tool or the station is missing | Follow the `→` line under each error |

Each line carries one of four labels: `PASS` (checked, fine) · `WARN` (an optional part is
missing, not blocking) · `FAIL` (broken, non-zero exit) · `NOT_CHECKED` (**could not be checked** —
no network, a prerequisite missing, or something doctor never does by itself). `NOT_CHECKED` is not
an install error, but it is not a confirmation either: the `render` line always sits there, because
only building the sample (section 5) proves the whole chain. In `doctor --json` those lines are in
the `not_checked` list; use `--offline` when network calls are not allowed.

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
its own. Without GSAP, doctor reports WARN and a news render stops with code 3; a file that cannot be
read safely or whose hash does not match is reported FAIL by doctor and refused. GSAP is no longer
fetched from a CDN at render time; HyperFrames, Chromium or media may still need the network.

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

Run `python "<plugin root>/scripts/station_resolve.py" root` to print the current station, or use `slot projects` with that script to print the project folder.

`video-studio init` asks you to pick one:

- **embedded** (recommended for new users) — the station is `workspaces/` inside the repo, ignored
  by git. One folder holds everything. Do not delete the repo folder to reinstall: your projects
  live there.
- **separate** — the station has its own folder, which you choose (for example `<station-dir>`). Suits several machines or a
  repo that is your own public one. Set `WS_AGENT_VIDEO_STUDIO` so every other tool finds it.

A station that was already chosen — the `WS_AGENT_VIDEO_STUDIO` variable, or an earlier `separate` choice
saved in `studio.local.json` — is used as before, without asking; `--yes` never asks. The full
rules for every other case (a machine that sets `OPCOS_WORKSPACES`, unattended runs, an embedded
station that already holds data, an older singular `workspace` station) and the station's folder
tree: [docs/WORKSPACE.md](docs/WORKSPACE.md#hai-chế-độ-đặt-trạm) (Vietnamese).

To select a location explicitly on a new setup, run one of these from the repo after installing the package. Replace the separate path with a local folder you choose; quote paths containing spaces. Existing station selections can cause a conflict, as explained in [the station rules](docs/WORKSPACE.md#hai-chế-độ-đặt-trạm).

| System | Embedded in the repo | Separate folder |
|---|---|---|
| Windows PowerShell | `.\.venv\Scripts\video-studio init --mode embedded --yes` → `<repo>/workspaces/` | `.\.venv\Scripts\video-studio init --station "<station-dir>"` → `<station-dir>` |
| macOS Terminal | `.venv/bin/video-studio init --mode embedded --yes` → `<repo>/workspaces/` | `.venv/bin/video-studio init --station "$HOME/Video Station"` → `$HOME/Video Station` |

The clone's `templates/workspaces/` supplies the station folders; `templates/_seed/` supplies the demo project. These are source templates, while the chosen station holds your private work. The standard wheel does not include these root initialization templates: use the clone/editable setup above to initialize a new station.

## 7. Adopt an existing station

An older layout (`news/`, `topstory/` directly at the station root) moves to the new layout with:

1. `video-studio init --station <station> --migrate --dry-run` — read the plan: what moves, what
   gets pinned, what stays untouched.
2. If it looks right, run it again without `--dry-run`, outside scheduled render hours. Close any
   browser/preview holding files in the station first (Windows will not move a folder in use).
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
section 5b and [section 3 "Which venv to install into"](#which-venv-to-install-into). That is the
single most common mistake.

## 10. Updating, backing up, keeping your work safe

```
video-studio backup --out backup.zip      # zips the station, minus scratch and cache
video-studio migrate --to separate        # moves an embedded station out of the repo; asks where (needs --station without a terminal)
video-studio update                       # git pull --ff-only, never cleans
```

Run `backup` before anything big; `update` never deletes your changes.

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

The single source of the 32 skills is [`skills/`](skills/) in the repo; there is **no** copy in the
station. Each skill sits one level deep at `skills/<name>/SKILL.md`. There are two routes, each
checked to a different degree — stated plainly so you do not assume a route nobody has tried
already works:

| Route | How | Status |
|---|---|---|
| **Install the plugin** (main route) | The manifests `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` declare `"skills": "./skills/"`. Claude Code: `claude plugin marketplace add <repo folder>`, then `claude plugin install agent-video-studio@agent-video-studio`. Skills show up as `agent-video-studio:<name>` | Claude Code: loading the plugin from the repo folder shows every skill as `agent-video-studio:<name>`. Codex and Antigravity (through the OpcOS installer): **not checked** on a real install |
| Read straight from the repo (fallback) | Tell the agent: "read `skills/video-routing/SKILL.md` and follow it" | Works in any host that can read files — use it before the plugin is installed |

The repo has no `.claude/skills/` or `.agents/skills/`: opening the repo folder **without the
plugin installed** does not make the host see the skills — install the plugin or use the fallback.
After `git pull`, reinstall or update the plugin and reopen the host so it reads the new skill text.
A station built by a release before 0.2.0 still holds old copies: `video-studio init --station
<station> --migrate` removes them (with a log; `--undo` restores them).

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
the routing skill points to the others. With the plugin installed, Claude Code sees every skill
as `agent-video-studio:<name>` ([how it works](#how-a-host-finds-the-skills)).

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
The `.codex-plugin/` manifest is in the repo but not checked on a real Codex
([how it works](#how-a-host-finds-the-skills)).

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
The OpcOS installer carries the plugin's skills over to Antigravity; this route is not checked on a
real Antigravity ([how it works](#how-a-host-finds-the-skills)).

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
