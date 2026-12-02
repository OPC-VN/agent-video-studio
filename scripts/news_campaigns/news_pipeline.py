"""Isolated entry points for structured news editions. Publishing is simulation-only."""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

from news_campaign_config import campaign_config, editorial_guidance
from news_edition import Invalid, ordinary_directory, prepare, public_download, read_json, write_json
from news_edition_release import LocalProvider, edition_lock, release
from news_editorial import accept_assets, accept_editor, request_research
from news_edition_render import render


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    stage = cli.add_subparsers(dest="stage", required=True)
    research = stage.add_parser("request-research", help="freeze inputs and create the research prompt")
    research.add_argument("--job")
    research.add_argument("--edition", required=True)
    research.add_argument("--brand", type=Path)
    research.add_argument("--campaign", type=Path)
    research.add_argument("--seen", type=Path, required=True)
    editor = stage.add_parser("accept-editor", help="validate a research response and create the asset prompt")
    editor.add_argument("--response", type=Path, required=True)
    assets = stage.add_parser("accept-assets", help="prepare from a bound asset response or request one focused repair")
    assets.add_argument("--response", type=Path, required=True)
    assets.add_argument("--media-root", type=Path, required=True)
    assets.add_argument("--video-source", type=Path, help="local Video Studio source for HTTPS media adapter")
    assets.add_argument("--allow-public-media", action="store_true")
    prep = stage.add_parser("prepare", help="check and lock an edition, without PowerShell or a publisher")
    prep.add_argument("--job", required=True)
    prep.add_argument("--video-source", type=Path, help="local Video Studio source for HTTPS media adapter")
    prep.add_argument("--brief", type=Path, required=True)
    prep.add_argument("--media-root", type=Path, required=True)
    prep.add_argument("--allow-public-media", action="store_true", help="opt in to bounded HTTPS image downloads")
    build = stage.add_parser("render", help="render a previously prepared edition")
    build.add_argument("--video-python", type=Path, default=Path(sys.executable))
    build.add_argument("--video-source", type=Path, help="local Video Studio source checkout")
    build.add_argument("--station", type=Path, required=True)
    build.add_argument("--narration", type=Path, help="directory with Full and Short WAV fixtures")
    build.add_argument("--voice-python", type=Path)
    build.add_argument("--voice-profile")
    build.add_argument("--kit", type=Path, help="local News kit asset folder")
    build.add_argument("--campaign", type=Path, help="campaign.json and its local branding assets")
    build.add_argument("--bed-approval", type=Path, help="licensed bed SHA-256 record")
    publish = stage.add_parser("release", help="simulate destinations, reconcile and resume")
    publish.add_argument("--simulate", required=True, action="store_true")
    publish.add_argument("--approval", required=True, type=Path)
    publish.add_argument("--group")
    publish.add_argument("--group-approval", type=Path)
    publish.add_argument("--publish-plan", type=Path, help="hash-locked channel copy")
    publish.add_argument("--fail-target")
    publish.add_argument("--failure-mode", choices=("accepted", "not-accepted"), default="accepted")
    for sub in (research, editor, assets, prep, build, publish):
        sub.add_argument("--edition-dir", type=Path, required=True)
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    edition = args.edition_dir.absolute()
    try:
        provided = getattr(args, "video_source", None)
        if provided is not None:
            provided = ordinary_directory(provided)
            sys.path.insert(0, str(provided))
        if args.stage in {"prepare", "request-research"} and not os.path.lexists(edition):
            ordinary_directory(edition.parent)
            edition.mkdir()
        ordinary_directory(edition)
        with edition_lock(edition):
            if args.stage == "request-research":
                if (edition / "input-lock.json").exists() and not (edition / "research-request.json").exists():
                    raise Invalid("lượt này đã dùng đầu vào trực tiếp")
                if args.campaign:
                    if args.job or args.brand:
                        raise Invalid("use --campaign or --job with --brand")
                    campaign = campaign_config(args.campaign)
                    result = request_research(
                        edition, campaign["job"], args.edition, campaign["brand"], read_json(args.seen),
                        campaign_guidance=editorial_guidance(args.campaign, campaign) or "",
                        cover=campaign["cover"],
                        story_visuals=campaign.get("story_visuals") is True,
                        original_motion=campaign.get("original_motion") is True,
                    )
                else:
                    if not args.job or not args.brand:
                        raise Invalid("provide --campaign or both --job and --brand")
                    result = request_research(edition, args.job, args.edition, read_json(args.brand), read_json(args.seen))
            elif args.stage == "accept-editor":
                result = accept_editor(edition, read_json(args.response))
            elif args.stage == "accept-assets":
                result = accept_assets(edition, read_json(args.response), args.media_root,
                                       public_download if args.allow_public_media else None)
            elif args.stage == "prepare":
                if (edition / "research-request.json").exists():
                    raise Invalid("lượt biên tập này phải đi qua accept-assets")
                if (edition / "package.json").exists():
                    raise Invalid("gói đã dựng phải được giữ nguyên")
                try:
                    write_json(edition / "asset-report.json", {"status": "CHECKING"})
                    manifest = prepare(read_json(args.brief), args.media_root, edition, args.job,
                                       public_download if args.allow_public_media else None)
                except Invalid as exc:
                    write_json(edition / "asset-report.json", {"status": "HOLD", "reason": str(exc)})
                    raise
                result = {"state": "ASSETS_READY" if manifest else "HOLD", "asset_report": str(edition / "asset-report.json")}
            elif args.stage == "render":
                result = render(edition, args.video_python, args.station, args.narration, args.voice_python,
                                args.voice_profile, video_source=provided, kit=args.kit,
                                bed_approval=args.bed_approval, campaign=args.campaign)
            else:
                result = release(edition, args.approval,
                                 lambda: LocalProvider(edition, args.fail_target, args.failure_mode),
                                 args.group_approval, args.group, publish_plan=args.publish_plan)
    except (Invalid, OSError, KeyError, TypeError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
        result = {"state": "HOLD", "error": str(exc)}
    print(json.dumps(result, ensure_ascii=False))
    return 2 if result["state"] == "HOLD" else 0


if __name__ == "__main__":
    raise SystemExit(main())
