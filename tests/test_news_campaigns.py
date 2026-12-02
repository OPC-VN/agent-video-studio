import json
import os
import subprocess
from copy import deepcopy
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "news_campaigns"))
from news_edition import Invalid, storyboard
from news_campaign_config import campaign_config, campaign_digest, publication_policy, validate_campaign_brief
from news_edition_render import diagram
from news_visuals import repo_cover, story_diagram
from news_choreography import art_direction, render_layers, spatial_layout
from news_pipeline import main as pipeline


def sample(job):
    brand = {"a":"Example", "b":"News", "site":"https://example.invalid/", "accent":"#03A1CC"}
    shots = []
    for index in range(9):
        shots.append({"scene_id":f"s{index}", "motion_plan":{
            "style_id":f"style-{index}", "visual_mode":"motion_3d" if index == 4 else "motion_2d"}})
    shots[0].update(role="intro", visual_need={"count":1, "evidence_required":True})
    shots[-1]["role"] = "outro"
    return {
        "schema_version":1, "job":job, "edition":"2026-12-03", "headline":"Sample news",
        "brand":brand, "editorial":{"topic_key":"sample", "seen":[]},
        "sources":[{"source_id":"primary","original_page":"https://example.invalid/source","fact":"Sample fact"}],
        "scripts":{"full":"Full narration", "short":"Short narration"}, "scenes":shots,
    }


@pytest.mark.parametrize("job,cover", [
    ("science-bulletin", "daily-topstory"), ("city-digest", "weekly-digest"),
    ("library-roundup", "repo-hero"), ("previously-unknown-campaign", "weekly-digest"),
])
def test_campaign_identity_and_logo_stay_local(tmp_path, job, cover):
    brief = sample(job)
    (tmp_path/"logo.png").write_bytes(b"brand proof")
    config = {"schema_version":1, "job":job, "cover":cover, "brand":brief["brand"], "logo":"logo.png"}
    path = tmp_path/"campaign.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    parsed = campaign_config(path)
    validate_campaign_brief(brief, parsed)
    brief["brand"] = dict(brief["brand"], a="Other")
    with pytest.raises(Invalid, match="branding"):
        validate_campaign_brief(brief, parsed)


def test_repo_cover_rejects_missing_evidence():
    brief = sample("example-library")
    brief["scenes"][0]["visual_need"]["evidence_required"] = False
    with pytest.raises(Invalid, match="cover"):
        validate_campaign_brief(brief, {"brand":brief["brand"], "job":brief["job"], "cover":"repo-hero"})


def test_research_request_locks_campaign_editorial_guidance(tmp_path, capsys):
    (tmp_path / "logo.png").write_bytes(b"brand fixture")
    note = tmp_path / "EDITORIAL.md"
    note.write_text("Check the GitHub release date.", encoding="utf-8")
    seen = tmp_path / "seen.json"
    seen.write_text("[]", encoding="utf-8")
    config = tmp_path / "campaign.json"
    config.write_text(json.dumps({
        "schema_version": 1, "job": "example-library", "cover": "repo-hero",
        "brand": sample("example-library")["brand"], "logo": "logo.png",
        "editorial_guidance": note.name,
    }), encoding="utf-8")
    edition = tmp_path / "edition"
    args = ["request-research", "--campaign", str(config), "--edition", "2026-12-03",
            "--seen", str(seen), "--edition-dir", str(edition)]
    assert pipeline(args) == 0
    document = json.loads((edition / "research-request.json").read_text(encoding="utf-8"))
    assert document["payload"]["campaign_guidance"] == "Check the GitHub release date."
    assert "repo.full_name" in document["payload"]["cover_requirements"]
    note.write_text("Changed after handoff.", encoding="utf-8")
    assert pipeline(args) == 2
    result = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert "đã khóa" in result["error"]


def test_pipe_on_legacy_encoding_can_still_return_vietnamese_json(tmp_path):
    brand = tmp_path / "brand.json"
    brand.write_text(json.dumps(sample("generic")["brand"]), encoding="utf-8")
    seen = tmp_path / "seen.json"
    seen.write_text("[]", encoding="utf-8")
    script = Path(__file__).resolve().parents[1] / "scripts" / "news_campaigns" / "news_pipeline.py"
    result = subprocess.run(
        [sys.executable, str(script), "request-research", "--job", "generic", "--edition", "invalid",
         "--brand", str(brand), "--seen", str(seen), "--edition-dir", str(tmp_path / "edition")],
        env={**os.environ, "PYTHONIOENCODING": "cp1252"}, capture_output=True,
    )
    assert result.returncode == 2
    assert "ngày" in json.loads(result.stdout)["error"]


def test_flow_diagram_highlight_runs_only_between_nodes():
    data = [{"label": "Catalog <A>", "value": "Snapshot"}, {"label": "Store B", "value": "Parquet"}]
    markup, timeline = diagram("shot", "flow", data, 0, 3.0)
    assert markup.count('class="diagram-ray"') == 1
    assert "Catalog &lt;A&gt;" in markup
    assert any("repeat:1" in step and "diagram-ray b" in step for step in timeline)


def test_diagram_bars_require_comparable_units():
    data = [{"label": "A", "value": 1, "unit": "s"}, {"label": "B", "value": 2, "unit": "s"}]
    markup, _ = diagram("shot", "bars", data, 0, 3.0)
    assert "--amount:50.00%" in markup
    data[-1]["unit"] = "GB"
    markup, _ = diagram("shot", "bars", data, 0, 3.0)
    assert 'class="diagram-bar"' not in markup


def test_story_diagram_is_a_standalone_image_and_escapes_brief_text():
    spec = {"kind": "table", "labels": ["A < B", "Catalog", "Parquet", "Schema"]}
    markup, effect = story_diagram(spec, "s03", 1, 3, "#34d399")
    assert markup.startswith('<svg xmlns="http://www.w3.org/2000/svg"')
    assert "A &lt; B" in markup and "viz-active" in markup
    assert "#s03-graphic" in effect
    with pytest.raises(Invalid):
        story_diagram({**spec, "labels": []}, "s03", 1, 3, "#34d399")


def test_repo_orb_distinguishes_total_stars_from_a_verified_increase():
    brief = {"headline": "A useful repository", "edition": "2026-12-03"}
    repo = {"full_name": "sample/tool", "language": "Rust", "stars_label": "95,8k sao",
            "stars_delta_label": "+300"}
    pictures = ['<img src="avatar.png" alt="">']
    cover, motion = repo_cover(brief, repo, pictures, "intro", 0)
    assert 'class="repo-orb"' in cover and 'class="repo-stars"' in cover
    assert "95,8k" in cover and "TỔNG SAO" in cover and "+300" not in cover
    assert "03/12/2026 · GitHub · sample/tool · Rust" in cover and "repo-orb" in motion
    cover, _ = repo_cover(brief, {**repo, "stars_delta_verified": True}, pictures, "intro", 0)
    assert "+300" in cover and "SAO TĂNG" in cover


def directed_example():
    return {
        "visual_mode": "motion_2d", "visual_purpose": "Trace one query",
        "composition": "Catalog above a file row", "signature_motion": "Files light up after the cue",
        "choreography": [
            {"effect": "hold", "timing": [0, 1], "shapes": [
                {"kind": "text", "at": [300, 320, 22], "value": "Example & notes"},
            ]},
            {"effect": "slide", "timing": [.05, .3], "shapes": [
                {"kind": "icon", "at": [200, 190, 45], "symbol": "database", "stroke": "teal"},
            ]},
            {"effect": "wipe", "timing": [.35, .4], "shapes": [
                {"kind": "icon", "at": [400, 190, 45], "symbol": "file", "stroke": "blue"},
            ]},
        ],
    }


def test_choreography_detects_style_clones_with_new_copy_and_color():
    plan = directed_example()
    candidate = deepcopy(plan)
    candidate["choreography"][0]["shapes"][0]["value"] = "Different copy"
    candidate["choreography"][1]["shapes"][0]["stroke"] = "gold"
    assert art_direction(plan) == art_direction(candidate)
    candidate["choreography"][1]["shapes"][0]["at"] = [341, 254, 48]
    assert art_direction(plan) != art_direction(candidate)


def test_choreography_uses_individual_local_assets_and_a_mid_scene_cue(tmp_path):
    html, motion = render_layers(directed_example(), "shot", 2, 4, tmp_path)
    assert html.count('class="choreography-layer"') == 3
    assert "clipPath" in motion and "3.4000" in motion
    assert "Example &amp; notes" in (tmp_path / "shot-layer-0.svg").read_text(encoding="utf-8")
    assert "<script" not in html


def test_choreography_rejects_intro_only_motion():
    plan = directed_example()
    plan["choreography"][-1]["timing"] = [.10, .16]
    with pytest.raises(Invalid, match="sau khi"):
        art_direction(plan)


def test_authored_spatial_layout_is_numeric_seeks_and_changes_geometry():
    plan = {
        "visual_mode": "motion_3d", "geometry": "authored-layout",
        "visual_purpose": "Show object handoff", "composition": "Two support objects",
        "signature_motion": "One object crosses the space",
        "spatial_layout": {
            "models": [
                {"kind": "box", "color": "blue", "size": [2, .2, 1],
                 "poses": [[0, 0, 0, 0], [1, 0, 0, 0]]},
                {"kind": "ring", "color": "gold", "size": [.5, .05],
                 "poses": [[0, -1, .5, 0], [.5, 0, .7, 0], [1, 1, .5, 0]]},
            ],
            "camera": [[0, 3, 4, 8], [1, 1, 4, 8]],
            "look_at": [0, .5, 0],
        },
    }
    clone = deepcopy(plan)
    clone["spatial_layout"]["models"][-1]["color"] = "teal"
    assert art_direction(plan) == art_direction(clone)
    clone["spatial_layout"]["models"][-1]["poses"][1][2] = 1
    assert art_direction(plan) != art_direction(clone)
    clone["spatial_layout"]["models"][-1]["poses"][1][0] = 0
    with pytest.raises(Invalid, match="tăng dần"):
        spatial_layout(clone["spatial_layout"])


def test_storyboard_exposes_visual_direction_and_escapes_it():
    brief = {"headline": "Example", "scenes": [{
        "scene_id": "s01", "story_point": "Title", "narration_full": "Long", "narration_short": "Short",
        "infographic": {"frame": "Frame", "narration_cue": "Cue", "data": []},
        "motion_plan": {"visual_mode": "motion_3d", "visual_purpose": "Where does A < B?",
                        "composition": "Two regions", "signature_motion": "A moves to B"},
    }]}
    page = storyboard(brief, [])
    assert "Where does A &lt; B?" in page
    assert "Two regions" in page and "A moves to B" in page


def test_targets_follow_local_configuration_and_reject_invalid_order():
    policy = publication_policy({"targets": ["website", "newsletter"], "require_plan": True, "utc_offset": "-05:00"})
    assert policy == {"targets": ["website", "newsletter"], "require_plan": True, "utc_offset": "-05:00"}
    assert publication_policy({})["targets"] == []
    with pytest.raises(Invalid, match="dependency order"):
        publication_policy({"targets": ["website", "youtube.full"]})
    with pytest.raises(Invalid, match="requires a page reel"):
        publication_policy({"targets": ["facebook.page.comment"]})
    with pytest.raises(Invalid, match="UTC offset"):
        publication_policy({"utc_offset": "+25:00"})


def test_campaign_digest_binds_local_logo(tmp_path):
    brief = sample("another-campaign")
    logo = tmp_path / "logo.png"
    logo.write_bytes(b"first fixture")
    path = tmp_path / "campaign.json"
    config = {"schema_version": 1, "job": brief["job"], "cover": "weekly-digest",
              "brand": brief["brand"], "logo": logo.name}
    path.write_text(json.dumps(config), encoding="utf-8")
    first = campaign_digest(path, campaign_config(path))
    logo.write_bytes(b"another fixture")
    assert campaign_digest(path, campaign_config(path)) != first
