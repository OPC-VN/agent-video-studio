# Agent Video Studio

[**English**](README.md) · [Tiếng Việt](README.vi.md)

Give your AI agent a video brief, some footage, or a reference you like. Agent Video Studio
helps you turn it into a storyboard, choose a visual style, and produce an MP4 you can review
before sharing. Use it to make a news recap, edit an interview, or produce the next episode
of a series from a reusable kit.

It runs on Windows and macOS through the `video-studio` command.
[HyperFrames](https://github.com/heygen-com/hyperframes) renders motion graphics, and FFmpeg handles
footage editing. You can use the studio on its own or bring it into an OpcOS workflow. Add Agent
Voice Studio when you need narration.

[Website](https://ducnguyen.vn/agent-video-studio/) · [User guide](GUIDE.md) · [v0.14.0](https://github.com/OPC-VN/agent-video-studio/releases/tag/v0.14.0)

## Quick start

1. [Ask an AI agent to install](GUIDE.md#1-let-an-ai-install-it), or [install by hand](GUIDE.md#3-install-by-hand) on Windows or macOS.
2. Choose an [embedded or separate station](GUIDE.md#6-choose-where-the-station-lives), then run `video-studio doctor`.
3. Follow the [first news sample](GUIDE.md#5-the-first-sample), then open the exported MP4.

## Workflow

Start with `video-routing` to turn the brief into a storyboard. Once the scenes are clear, choose
the visuals and motion, build the video, then watch the export before handing it over.

- Have a reference video? Use `video-mimic` to study its pacing and structure.
- Need a look or an effect? Browse `video-library`. Making another episode? Start with `video-kit`.
- Need vertical clips from a finished video? Use `video-long-to-shorts`.

![Six-step video workflow from brief to delivery, with mimic, library and kit supporting the process and an optional long-to-shorts branch](https://github.com/OPC-VN/agent-video-studio/releases/download/v0.14.0/infographic-en-16x9.png)

## Get started in the OpcOS ecosystem

- **Integrated in OpcOS:** Follow OpcOS workspace rules; the working station resolves automatically via `OPCOS_WORKSPACES` and `workspace.station.json` (`ws-resolve`), keeping all working data outside the repository.
- **Standalone (without OpcOS):** Ignore OpcOS integration and follow [GUIDE.md](GUIDE.md); runtime dependencies and station outputs stay self-contained under your own local station folder.

[User guide](GUIDE.md) · [Ecosystem role](ECOSYSTEM.md) · [Explore OpcOS](https://opc-os.one/)

[Watch the sample videos](https://opc-vn.github.io/agent-video-studio/#video-mau) · [Browse the sample projects](samples/README.md)


## What is in this build

- **Plan and render a video** with a storyboard, reusable layouts, and the pinned HyperFrames engine.
- **Edit footage you already have** into a shorter cut, add subtitles, or clean up part of a frame.
- **Run a series** with a kit for news, vlogs, real estate, lyrics, or animated films.

<details>
<summary>Command reference and effect library</summary>

Reusable references: [lyric typography A/B/C, script ink safety and line icons](skills/video-library/references/lyric-video-effects.md),
and [still-photo ambient overlays with corner sun rays](skills/video-library/references/photo-ambient-effects.md).
These support the music workflow; font files and private media are not bundled. Coverage and limitations
are documented inside each skill. Local source additions do not imply an installed plugin release.

The local effect library can search references and, on Windows, capture or materialize a single
file from an explicitly selected station with `python -m video_studio.effect_library`. On Windows,
`materialize-repo --id <VE-id> --project <destination> --name <new-file>` also copies one
repository component or preset with declared `owned`/`licensed` rights after verifying its hash,
without replacing an existing file; it does not read or fall back to a station. Exit 3 means the
file may have been published but finalization/reporting failed: check the destination before retrying.
See the [effect source guide](skills/video-library/references/effect-sources.md) for the manifest,
permissions and action exit codes. Multi-file bundles can be captured and read but cannot yet be
materialized as a project directory.

The search CLI returns a JSON list of envelopes. Read each result from `row["entry"]`
(for example, `row["entry"]["id"]`); `truncated_fields` and `omitted_fields` disclose
the summary limits, and `retrieve` explains how to request the full content. This is a
change from earlier CLI output where the entry was the row itself. `--full-prompt`
restores the complete `prompt_text` only; `--full-record` returns all fields. To retrieve
a particular item, search its ID with `--limit 1` and verify the returned ID: search is
token-based. Compact output is limited to 8,192 bytes per envelope using a conservative
JSON-escape estimate. An ID over 240 characters causes exit 2 in compact mode; use
`--full-record`. Both full flags can produce large output. The Python `search()` API still
returns original records.
On Windows, the search CLI also indexes individual FFmpeg reference names and Hypit-inspired
techniques from their canonical documents; those names do not imply installed tools. Other platforms
warn that these two sources are omitted until a safe reader is verified.

The theme library also ships a **Prompt Motion** reference library: 240 motion references with scene
role, aspect-ratio fit and original HyperFrames adaptation briefs. Start from the compact
[index](skills/video-library/assets/prompt-motion/INDEX.md) (visual-metaphor axes) or filter by
scene role and ratio with `python scripts/motion_find.py --role explain --ratio 16:9`.
Entries are references to adapt, not templates that were render-tested.

| Command | Does |
|---|---|
| `video-studio libs` | Inspect and provision pinned runtime libraries: `status`, `plan`, `fetch` and `path`. Downloads require `--yes`; verified existing files are kept. |
| `video-studio styles` | Film styles of the lemo-opuscar library: `fetch` (needs `--yes`; pinned commit, content goes to your runtime, never into this repo), `list`, `show`. |
| `video-studio doctor` | Checks Node ≥ 22, npx, the pinned HyperFrames build, its headless Chromium, ffmpeg/ffprobe, the Inter font, the station and `station.json`. `--check-updates` only *reports* a newer HyperFrames. |
| `video-studio init` | Lays out a station (`embedded` inside the repo, or `separate` outside it), writes `station.json`. `--migrate` adopts an older station layout (and removes skill copies an older version left there), `--dry-run` prints the plan without writing, `--undo` reverses the last run from its journal. |
| `video-studio render` | A JSON spec (`schema_version: 1`) → MP4s from a template: `news`, `news-weekly`, `topstory`, `repo-today`, or `effect-preview`. News templates need `[voice]` and pinned GSAP in the station (or a verified file override); missing GSAP exits 3. `effect-preview` also uses pinned GSAP and renders a silent 16:9 synthetic overlay. The limited HTML checks are not a network sandbox. |
| `video-studio probe` | Renders a tiny 320×180, 0.5 s page with no external assets (seconds on a healthy machine). Exits 1 with `RENDER_STUCK:` when the render environment is wedged (timeout or `Navigation timeout`) — restart the machine. `--heal` first snapshots a diagnostic bundle, kills orphaned Chrome/HyperFrames processes, clears stale temp profiles and retries (60 s, then 600 s) before giving up. Pipelines run it before their expensive steps. |
| `video-studio avatar` | Talking-head avatar from your own footage + a WAV, locally on Windows: `doctor`, `render --engine latentsync\|musetalk`, `optimize --task normalize\|mouth`, `qa` (SyncNet), `profile` (reusable profiles with a consent record, kept in the station). [LatentSync + GFPGAN](docs/LATENTSYNC.md) · [MuseTalk drafts](docs/MUSETALK.md) · skill `avatar-create`. |
| `video-studio genvideo` | Text/image-to-video with MiniMax-H3 (FreeVideo) on your own NVIDIA GPU, Windows only: `doctor`, `plan`, `generate --preset draft\|final\|quality`. Needs the engine installed in the OpcOS runtime. Generated clips may be used and posted publicly under the MiniMax H3 Community License (owner decision, 2026-11-29), global platforms included without geo-blocking — the owner accepts the risk of section V.4, which excludes the EU, UK, South Korea and the US: label them clearly as AI-generated and never impersonate real people or brands; letting third parties use the generator (V.2/V.5) is not set up. [MiniMax-H3 guide](docs/MINIMAX-H3.md) |
| `video-studio narrate` | A silent MP4 (or a whole project, rendered first) + narration text → one finished MP4 with voice and optional background music, through the voice studio. |
| `video-studio preview` | Opens the HyperFrames preview studio for a project — with the *pinned* build, so what you inspect is what will render. |
| `video-studio edit` | Cuts real footage: transcribe locally, pack the transcript into phrase-level markdown, then render an EDL with grade, overlays, subtitles and loudness normalisation. Transcript reuse checks a temporary source snapshot and ASR settings; each invocation copies the source to temp storage, including cache hits, so reuse adds disk I/O. Snapshotting stops with a clear error if the source is larger than half the free temp-volume space. Custom model paths are treated as unknown and bypass cache; a batch with colliding transcript names is rejected before outputs change. Legacy transcripts without cache metadata are transcribed again. Helpers distilled from `video-use` (MIT); can also drive a vendored upstream copy. |
| `video-studio cleanup` | Inspects a local MP4, previews and applies a time-bounded ROI edit (`delogo`, blur, solid cover or full-frame crop), then verifies hashes, frame timing, audio payloads and geometry from a sidecar manifest. Runs on FFmpeg without HyperFrames or a station. |
| `video-studio reference` | A reference video → frames with true PTS, contact sheets, a transcript from the original subtitles or local speech recognition, a rights record (`provenance.json`) and an asset audit; downloading is gated (by default it only prints the plan). The gate is procedural as well as a flag: a download only proceeds when the exact URL is named, a valid provenance record exists with approved rights and a written basis, and the target file is not already there. |
| `video-studio export` / `import` | Zip a station and unpack it on another machine. `--personal` takes only project assets (`projects/*/assets`) plus the top-level folders you name with `--include`; scratch, cache, virtualenvs and git trees never enter the pack. `import` never overwrites unless you ask, and has `--dry-run`. |
| `video-studio backup` / `migrate` / `update` | Zip the station; move an `embedded` station out of the repo; fast-forward the clone (never cleans). |
| `video-studio uninstall` | Removes only what the installer put in place — the repo → station link, skills an older version copied (if unmodified), an unfilled `.env`, its own pre-commit hook — and moves them into the station journal instead of deleting. The station and every project stay. `--dry-run` shows the plan. |

For a custom project, `render --project-dir DIR --lib NAME --out OUT` declares a library when
it appears only in JavaScript imports; `--lib-file NAME=PATH` selects a verified source but does
not declare the need. Projects supplying all their own module files do not need a declaration.
HTML checks cover direct remote script URLs, non-neutral base URLs, a conservative SVG subset and
unsupported HTML structures. Literal `<!--` inside raw script, including a JavaScript string, and
noncanonical HTML comments or marked sections outside raw/RCDATA are unsupported. Repository
templates fail; custom projects warn and disable autodetection, but explicit `--lib` still works.
This is not a full HTML5 parser, sanitizer, JavaScript scan or network sandbox; fonts, images and
other resources can still use the network. See the [runtime contract](docs/CONTRACT.md#thư-viện-runtime-libs)
for the SVG subset, supported comments and full rules.

Every command follows one contract: exit `0` ok · `1` render/engine error (retryable) ·
`2` bad call or config · `3` station or tool missing; with `--json` the last stdout line is a
single JSON object and human logs go to stderr. Full calling contract:
[docs/CONTRACT.md](docs/CONTRACT.md).

**The engine ships no default brand.** A spec must declare `brand.a`, `brand.b` and
`brand.site`; leaving them out is exit code 2, never a silent fallback — a silent fallback here
means your video carries somebody else's name.

</details>

## Install

**Let an agent install it.** Paste this into Claude Code, Codex or Antigravity on Windows or macOS; the agent follows [INSTALL.md](INSTALL.md) (the agent-facing runbook), asks before installing anything, and reports every `doctor` line back:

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

**Or by hand:** [GUIDE.md section 3](GUIDE.md#3-install-by-hand) has the exact Windows and macOS
commands, which venv to install into, the extras and how to uninstall. `video-studio init` puts
the station inside the repo (`embedded`, the recommendation) unless the machine sets
`OPCOS_WORKSPACES`, `WS_AGENT_VIDEO_STUDIO` or an earlier choice, or you pass `--station`; the rules are in [docs/WORKSPACE.md](docs/WORKSPACE.md)
(Vietnamese).

## Documentation

- [Website](https://ducnguyen.vn/agent-video-studio/) — what it does, how to install, the rules.
- [GUIDE.md](GUIDE.md) — installing by hand on Windows or macOS (Node, ffmpeg, fonts, *which venv to install into*), the sample to render first, and day-to-day use.
- [docs/WORKSPACE.md](docs/WORKSPACE.md) — the station, the two install modes, what is safe to delete.
- [skills/video-routing/references/cli-guide.md](skills/video-routing/references/cli-guide.md) — how an agent drives the whole thing (part of the `video-routing` skill).
- [docs/CONTRACT.md](docs/CONTRACT.md) — the spec schema and the calling contract.
- [docs/THEME-LIBRARY.md](docs/THEME-LIBRARY.md) — layout patterns and the hard rendering rules.
- [CHANGELOG.md](CHANGELOG.md) — what changed in each release (Vietnamese).

## Agent skills

[`video-routing`](skills/video-routing/SKILL.md) is the entry point: one routing table sends each request to
the right skill, and its reference [`storyboard-general.md`](skills/video-routing/references/storyboard-general.md) turns a brief into a scene-by-scene
storyboard with visual choices, motion cues, sources and handoff instructions. It consults
`video-library`; a storyboard is a design, not proof of a rendered video.

[`video-kit`](skills/video-kit/SKILL.md) makes the next video of a series from a kit (`vlog`, `real-estate`, `lyric`, `news`, `animated-film`, `tech-3d`, `doodle`), or lends its tools to a one-off video. Its `vlog` kit takes a script, raw clips and an idea
for a teaching or storytelling explainer (presenter or avatar + screen recordings + animation) to a
coded storyboard, an asset manifest and approved keyframes, using a pattern library of layouts,
visuals, text motion and mode-switch transitions learned from reference videos. Its
[`animated-film`](skills/video-kit/references/animated-film.md) kit builds 20–60 s 16:9 animated
shorts in HyperFrames around one film style (`style: <slug>` from `video-studio styles`), and ships
three ready-to-render examples from `samples/news-mini` at `skills/video-kit/assets/animated-film/examples/`:
`papercut-red` (Traditional Crafts, 2D layered paper-cut SVG with masks and `gsap`), `dataviz` (Data
& Maps, data-driven SVG and HTML typography with `gsap`), and `lowpoly-island` (3D & Miniature,
orthographic isometric `three` + `gsap`). Its [`tech-3d`](skills/video-kit/references/tech-3d.md) kit is a
three.js toolbox for narrated 20–360 s 3D explainers: lighting, materials, camera, picture cues tied to spoken
words, subtitles and synthesized music. The story, setting and characters are written fresh for each film.

Every new video starts by picking one of three
[creative modes](skills/video-routing/references/creative-modes.md): follow the kit (series, branded channels),
borrow its tools but invent the story and imagery (the default for one-off videos), or work freely.

For new effect sources, the [effect source guide](skills/video-library/references/effect-sources.md#tiếp-nhận-nguồn-hiệu-ứng-mới)
maps references, reusable code and templates to their locations and records rights and verification.
The current [GSAP core draw recipe](skills/video-library/references/gsap-core-draw.md) is a
single candidate preset; it is not a complete GSAP template library.

`skills/` holds **32 skills**: eleven written for this repo (`video-routing`, `video-edit`, `avatar-create`,
`video-cleanup`, `video-library`,
`video-kit`, `video-mimic`, `video-long-to-shorts`, `video-scene-generation`, `video-doodle`, [`infographic-production`](skills/infographic-production/SKILL.md)) and **21 distilled from the current HyperFrames skill set**
(flat `skills/<name>/`, sources in `upstream.json`). Those 21 are translated into Vietnamese, condensed and edited from the
upstream `skills/<name>/SKILL.md` at one pinned tag; the frontmatter stays in English because
that is what a harness reads to route. No upstream binary (font, audio, image) and no upstream
`references/` tree was copied. The pinned source of each skill lives in
[`upstream.json`](upstream.json), and `video-studio doctor` checks that ledger against the tree.

Skills are **not** copied into the station. Each skill lives one level deep at
`skills/<name>/SKILL.md`, and hosts read them through the plugin manifest (`.claude-plugin/plugin.json`
and `.codex-plugin/plugin.json` declare `"skills": "./skills/"`). Install the plugin in Claude Code
and it sees all 32 as `agent-video-studio:<name>` (Codex and Antigravity: not checked yet); before
that, tell the agent to read
`skills/video-routing/SKILL.md`. The repo keeps no second copy of a skill — no `.claude/skills/`, no
`.agents/skills/`. A station set up by an older version still holds copies plus `skills-lock.json`:
`init --station DIR --migrate` removes them, keeping the old copies in the run journal so
`init --undo` puts them back.

## Rules

Not advice — these are why the repository is built the way it is, and the conditions for using
it without causing anybody trouble.

1. **Credit the right source under the right licence.** The distilled HyperFrames skills are
   **Apache-2.0** and carry the "state your changes" obligation (§4(b)); the `edit` helpers are
   distilled from `video-use` under **MIT**; one upstream skill drags in an **MIT** credit for
   `vtake-skills`. All three are spelled out in `NOTICE` with the pinned source tag. **Removing
   the attribution breaks the licence**, it is not an editorial choice.
2. **Never redistribute somebody else's assets.** No upstream font, audio, image or video is
   copied into this repository — the per-file licences have not been checked. Whatever is needed
   is **called at runtime** and installed by the user.
3. **The brand must be declared; there is no default.** A spec missing `brand.a` / `brand.b` /
   `brand.site` is **exit code 2**. A silent fallback here means your video carries somebody
   else's name, and you only find out after publishing.
4. **Pin the version; report, never auto-upgrade.** The engine always runs through
   `npx hyperframes@$HYPERFRAMES_VERSION`, never `latest`. `doctor --check-updates` only
   *reports* a newer build — upgrading is your call, because upgrading the engine changes what
   comes out of it.

A test gate blocks customer names, private brand names, voice profile names, machine paths and
home-directory environment variables — across the docs and the website page too, **allowed by
count** rather than by exempting whole files.

## Author

**Nguyễn Quang Đức** (Tobi) — founder and CEO of KPIM and co-founder of COMPA Class; Data/AI practitioner and instructor in Vietnam.

Website: https://ducnguyen.vn · GitHub: [@ducnguyen221](https://github.com/ducnguyen221) · Contact: ducnguyen.ams@gmail.com

## License

MIT for this repository's code (see `LICENSE`). Third-party components called at runtime keep
their own licenses — see `NOTICE`.

## Acknowledgments

Source snapshots and adoption status live in [`upstream.json`](upstream.json). For FlowKit and
Hypit idea references, see the [update procedure](docs/UPSTREAM-UPDATES.md): compare a pinned
baseline with a candidate, map changes to existing skills, review and verify before adopting.
This is a manual maintenance procedure; `doctor --check-updates` does not monitor these repos.

- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) — the render engine.
- [video-use](https://github.com/browser-use/video-use) (MIT) — the footage-editing method the
  `edit` helpers are distilled from.

## 🤝 ACD Ecosystem Integration

Khai báo vai của repo trong hệ thống nhiều repo ACD (Role, Upstream, Downstream, Bundles, Handoff) tại [ECOSYSTEM.md](ECOSYSTEM.md).
