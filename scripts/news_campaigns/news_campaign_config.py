"""Load campaign branding and check the storyboard contract."""
import re

from news_edition import Invalid, array, canonical, file_hash, ident, local_file, mapping, read_json, sha, text, validate_brief
from news_visuals import STORY_GEOMETRIES, validate_diagram
from news_choreography import ART_GEOMETRIES, art_direction


COVERS = {"daily-topstory", "weekly-digest", "repo-hero"}
TARGET_ORDER = ("youtube.full", "youtube.short", "website", "newsletter",
                "facebook.page.reel", "facebook.page.comment", "notification")


def publication_policy(value):
    value = mapping(value)
    targets = array(value.get("targets", []), 0, len(TARGET_ORDER))
    if any(not isinstance(target, str) or target not in TARGET_ORDER for target in targets):
        raise Invalid("unknown publication target")
    if targets != [target for target in TARGET_ORDER if target in targets]:
        raise Invalid("publication targets must be unique and in dependency order")
    if "facebook.page.comment" in targets and "facebook.page.reel" not in targets:
        raise Invalid("a page comment requires a page reel")
    require_plan = value.get("require_plan", False)
    if type(require_plan) is not bool or (require_plan and not targets):
        raise Invalid("require_plan must be boolean and needs at least one destination")
    utc_offset = value.get("utc_offset", "+00:00")
    if not isinstance(utc_offset, str) or not re.fullmatch(r"[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00)", utc_offset):
        raise Invalid("utc_offset must be a valid numeric UTC offset")
    return {"targets": targets, "require_plan": require_plan, "utc_offset": utc_offset}


def campaign_config(path):
    config = mapping(read_json(path))
    if config.get("schema_version") != 1:
        raise Invalid("campaign schema or job is invalid")
    ident(config.get("job"))
    if config.get("cover") not in COVERS:
        raise Invalid("unknown campaign cover")
    if "intro_label" in config:
        text(config["intro_label"], 60)
    publication_policy(config.get("publish", {}))
    brand = mapping(config.get("brand"))
    for key in ("a", "b", "site", "accent"):
        if not isinstance(brand.get(key), str):
            raise Invalid(f"missing brand.{key}")
    local_file(path.parent, config["logo"])
    return config


def campaign_digest(path, config):
    return sha(canonical({"profile": config, "logo_sha256": file_hash(local_file(path.parent, config["logo"]))}))


def editorial_guidance(path, config):
    entry = config.get("editorial_guidance")
    if entry is None:
        return None
    source = local_file(path.parent, entry)
    if source.stat().st_size > 12_000:
        raise Invalid("campaign editorial guidance is too long")
    return source.read_text(encoding="utf-8").strip()


def validate_campaign_brief(brief, campaign):
    validate_brief(brief, campaign["job"])
    if brief["brand"] != campaign["brand"]:
        raise Invalid("brief does not match campaign branding")
    scenes = brief["scenes"]
    if scenes[0].get("role") != "intro" or scenes[-1].get("role") != "outro":
        raise Invalid("expected standalone intro and outro scenes")
    body = scenes[1:-1]
    if not 7 <= len(body) <= 10:
        raise Invalid("expected 7–10 body scenes")
    modes = {scene.get("motion_plan", {}).get("visual_mode") for scene in body}
    if modes != {"motion_2d", "motion_3d"}:
        raise Invalid("body needs 2D and 3D motion")
    styles = [scene["motion_plan"].get("style_id") for scene in body]
    if any(not isinstance(style, str) or not style for style in styles) or len(set(styles)) != len(styles):
        raise Invalid("each body scene needs a distinct style_id")
    if campaign.get("story_visuals") is True:
        designs = set()
        for scene in body:
            plan = scene["motion_plan"]
            directed = campaign.get("original_motion") is True or "choreography" in plan or plan.get("geometry") in ART_GEOMETRIES
            if directed:
                fingerprint = art_direction(plan)
                if fingerprint in designs:
                    raise Invalid("hai cảnh dùng lại cùng bố cục và hành động infographic")
                designs.add(fingerprint)
            if plan["visual_mode"] == "motion_2d":
                if not directed:
                    validate_diagram(plan.get("diagram"))
            else:
                if not directed and plan.get("geometry") not in STORY_GEOMETRIES:
                    raise Invalid("3D phải mô tả cơ chế hoặc quan hệ không gian có ý nghĩa")
                for label in array(plan.get("objects"), 2, 3):
                    text(label, 24)
    if campaign.get("cover") == "repo-hero":
        intro = scenes[0]["visual_need"]
        if intro["count"] != 1 or not intro["evidence_required"]:
            raise Invalid("repo cover needs a single verified repository image")
