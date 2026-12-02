# agent-video-studio documentation

*[Tiếng Việt](index.vi.md)*

Start with the [guide](../GUIDE.md): installing, reading `doctor`, the first sample, the three
jobs, and how to use each AI app. An agent installing for a user follows [INSTALL.md](../INSTALL.md).
This page lists the deeper documents in the `docs/` folder; they are written in Vietnamese.

## Installation and the station

- [Install by hand](../GUIDE.md#3-install-by-hand) — the guide's section 3: Node, ffmpeg, fonts, **which venv to install into**, the extras, macOS notes, uninstalling.
- [WORKSPACE.md](WORKSPACE.md) — what the station holds, the two install modes (embedded, separate), which folders are safe to delete, what a backup contains.
- [Install page for users](install/index.html) — the web version of the AI install prompt and the `doctor` reading table.

## Use and integration

- [cli-guide.md](../skills/video-routing/references/cli-guide.md) — part of the `video-routing` skill: how an agent drives the whole flow: check the machine, set up a station, render from a spec, narrate, preview, edit footage.
- [CONTRACT.md](CONTRACT.md) — the spec schema, the calling contract and exit codes for pipelines and other agents.
- [reference-to-remix.md](reference-to-remix.md) — from a reference video to a new one built from your own material.
- [Storytelling roadmap](storytelling-roadmap.md) — the routing, kit, style, sound design, and verification plan for narrated stories.

## Design and layout

- [THEME-LIBRARY.md](THEME-LIBRARY.md) — layout patterns for news, deep dives, shorts and lessons, with the hard rendering rules.
- [NEWS_V2_DESIGN.md](NEWS_V2_DESIGN.md) — the infographic design direction of news v2.
- [SHORT_LAYOUT.md](SHORT_LAYOUT.md) — layouts and standard assets for 9:16 vertical shorts.
- [TOPSTORY_IMAGE_RIGHT.md](TOPSTORY_IMAGE_RIGHT.md) — two-column Top Story with the image on the right.

## Local engines (experimental, Windows)

- [LATENTSYNC.md](LATENTSYNC.md) — LatentSync 1.5 + mouth-only GFPGAN for talking avatars.
- [MUSETALK.md](MUSETALK.md) — MuseTalk 1.5, the fast lip-sync route for drafts.
- [MINIMAX-H3.md](MINIMAX-H3.md) — MiniMax-H3 generating illustrative clips from text or key frames.

## Distilled sources

- [UPSTREAM-UPDATES.md](UPSTREAM-UPDATES.md) — tracking and updating the distill sources recorded in `upstream.json`.
