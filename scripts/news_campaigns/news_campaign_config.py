"""Load campaign branding and check the storyboard contract."""
from news_edition import JOBS, Invalid, array, local_file, mapping, read_json, text, validate_brief
from news_visuals import STORY_GEOMETRIES, validate_diagram
from news_choreography import ART_GEOMETRIES, art_direction


def campaign_config(path):
    config = mapping(read_json(path))
    if config.get("schema_version") != 1 or config.get("job") not in JOBS:
        raise Invalid("campaign schema or job is invalid")
    cover = config.get("cover")
    if cover not in {"daily-topstory", "weekly-digest", "repo-hero"} or (
        (config["job"] == "weekly-repo") != (cover == "repo-hero")
    ):
        raise Invalid("campaign cover is incompatible with the job")
    brand = mapping(config.get("brand"))
    for key in ("a", "b", "site", "accent"):
        if not isinstance(brand.get(key), str):
            raise Invalid(f"missing brand.{key}")
    local_file(path.parent, config["logo"])
    return config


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
    if campaign["job"] == "weekly-repo":
        intro = scenes[0]["visual_need"]
        if intro["count"] != 1 or not intro["evidence_required"]:
            raise Invalid("repo cover needs a single verified repository image")
