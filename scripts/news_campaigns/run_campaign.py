"""Prepare and render a News Studio campaign from a source-checked brief."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from news_campaign_config import campaign_config, campaign_digest, validate_campaign_brief
from news_edition import Invalid, read_json
from news_pipeline import main as pipeline


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--campaign", type=Path, required=True)
    p.add_argument("--brief", type=Path, required=True)
    p.add_argument("--media-root", type=Path, required=True)
    p.add_argument("--edition-dir", type=Path, required=True)
    p.add_argument("--kit", type=Path, required=True)
    p.add_argument("--station", type=Path, required=True)
    p.add_argument("--video-source", type=Path)
    p.add_argument("--narration", type=Path)
    p.add_argument("--voice-python", type=Path)
    p.add_argument("--voice-profile")
    p.add_argument("--allow-public-media", action="store_true")
    args = p.parse_args(argv)
    try:
        config = campaign_config(args.campaign)
        brief = read_json(args.brief)
        validate_campaign_brief(brief, config)
        basic = ["--edition-dir", str(args.edition_dir)]
        source = ["--video-source", str(args.video_source)] if args.video_source else []
        if not (args.edition_dir / "input-lock.json").is_file():
            scan = ["--allow-public-media"] if args.allow_public_media else []
            result = pipeline(["prepare", *basic, *source, *scan, "--job", config["job"],
                               "--brief", str(args.brief), "--media-root", str(args.media_root)])
            if result:
                return result
        elif read_json(args.edition_dir / "brief.json") != brief:
            raise Invalid("brief differs from the frozen edition")
        if (args.edition_dir / "package.json").is_file():
            from news_edition_render import checked_package
            package, digest = checked_package(args.edition_dir)
            if package.get("campaign_sha256") != campaign_digest(args.campaign, config):
                raise Invalid("campaign profile or logo changed; render into a fresh edition directory")
            print(json.dumps({"state":"READY", "digest":digest, "reused":True}))
            return 0
        sound = ["--narration", str(args.narration)] if args.narration else [
            "--voice-python",str(args.voice_python), "--voice-profile", args.voice_profile or config.get("voice_profile_hint") or ""]
        if not args.narration and (not args.voice_python or not sound[-1]):
            raise Invalid("provide a local voice runtime and profile or narration")
        return pipeline(["render", *basic, *source, *sound, "--kit", str(args.kit),
                         "--campaign",str(args.campaign), "--station",str(args.station)])
    except (Invalid, OSError, TypeError, KeyError, ValueError) as exc:
        print(json.dumps({"state":"HOLD", "error":str(exc)},ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
