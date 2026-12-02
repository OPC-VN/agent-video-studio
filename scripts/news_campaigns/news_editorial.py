"""Bind editorial and asset handoffs to the same edition without starting a provider."""
from __future__ import annotations

import copy
from datetime import date
from pathlib import Path

from news_campaign_config import validate_campaign_brief
from news_edition import (
    JOBS, Invalid, array, canonical, local_file, mapping, prepare, public_url, read_json,
    locked_inputs, scene_check, sha, text, validate_brief, write_bytes, write_json,
)

SELECTION = {
    "daily-ai-news": "Chọn một tin AI trong 36 giờ gần đây có thông tin mới và nguồn chính chủ.",
    "daily-data-news": "Chọn một tin dữ liệu, BI hoặc hạ tầng trong 36 giờ gần đây có nguồn chính chủ.",
    "weekly-ai-news": "Chọn các diễn biến AI đáng kể trong kỳ, ưu tiên 3–5 ý liên quan và tránh trùng số trước.",
    "weekly-data-news": "Chọn các diễn biến dữ liệu đáng kể trong kỳ, ưu tiên 3–5 ý liên quan và tránh trùng số trước.",
    "weekly-repo": "Chọn một repo có giá trị thực và dấu hiệu hoạt động gần đây. Ghi repo.full_name, "
                   "repo.language, repo.stars_label và repo.metrics_as_of nếu xác minh được. Chỉ thêm "
                   "repo.stars_delta_label và stars_delta_verified=true khi đã đối chiếu hai mốc có nguồn. "
                   "Intro yêu cầu đúng một ảnh repo hoặc ảnh đại diện owner chính chủ, đặt count=1 "
                   "và evidence_required=true.",
    "opc-news": "Chọn cập nhật có thể kiểm chứng của dự án thuộc hệ sinh thái OpcOS; phân biệt bản phát hành với thử nghiệm.",
}


def digest(value):
    return sha(canonical(value))


def cached(root, name):
    path = root / name
    if path.exists() or path.is_symlink():
        return read_json(local_file(root, name))
    return None


def freeze(root, name, value):
    existing = cached(root, name)
    if existing is not None and canonical(existing) != canonical(value):
        raise Invalid(f"{name} đã khóa với dữ liệu khác; dùng thư mục kỳ riêng")
    if existing is None:
        write_json(root / name, value)


def binding(document):
    raw = mapping(document)
    payload = mapping(raw.get("payload"))
    if raw.get("request_sha256") != digest(payload):
        raise Invalid("mã kiểm của yêu cầu agent không khớp")
    return raw["request_sha256"], payload


def wrapped(payload):
    return {"request_sha256": digest(payload), "payload": payload}


def print_request(root, filename, request, directions):
    base = Path(filename).stem
    content = f"{directions}\n\nĐầu vào có cấu trúc\n\n```json\n{canonical(request).decode()}\n```\n"
    write_bytes(root / f"{base}.md", content.encode())
    return {"state": "WAITING_EDITOR" if base == "research-request" else "WAITING_ASSETS",
            "request_sha256": request["request_sha256"], "request": str(root / filename),
            "prompt": str(root / f"{base}.md")}


RESEARCH_GUIDE = """# Agent biên tập bản tin

Đọc nguồn công khai đến mốc kỳ được giao. So lịch sử chủ đề và URL, ưu tiên thông báo gốc,
tài liệu hoặc repo chính chủ. Tách dữ kiện có thể kiểm khỏi nhận định. Viết lời đọc Full và
Short riêng, dựng storyboard bằng ID cảnh ổn định và khai điều hình ảnh cần chứng minh.
Mô tả phong cách infographic, kiểu frame, icon và nhịp xuất hiện theo ý đang nói.
Viết 7–10 cảnh nội dung, thêm role intro/outro với lời riêng. Mở và kết có count=0
trừ khi quy tắc cover của campaign yêu cầu hình ảnh.
Giữ ít nhất một cảnh 2D và một cảnh 3D phục vụ ý đang giải thích. Chọn ít nhất hai ảnh
khác vai trò, mục tiêu 3–5, có đồ họa dự phòng cho cảnh minh họa. Ghi motion_plan gồm
visual_mode (motion_2d/motion_3d), style_id, viewpoint, composition và signature_motion.
Không chèn nhãn ảnh dưới khung hình. Brief còn có publication_label ngắn (tên nguồn)
và publishing với facebook_post, facebook_reel, website_summary, primary_source.
Cung cấp một bài Facebook đầy đủ, một câu dẫn Reel riêng và nguồn chính chủ có URL.

Trả đúng một đối tượng JSON có request_sha256 và brief. Brief gồm schema_version=1,
job, edition, headline, brand từ yêu cầu, editorial với topic_key, sources gồm source_id,
original_page và fact, scripts với full và short, scenes. Mỗi cảnh có scene_id, story_point,
narration_full, narration_short, visual_need và infographic. visual_need có count (0–3),
evidence_required, required_visual và allow_internal_graphic nếu chỉ là minh họa. Chưa khai
candidates hay asset_slots ở bước này. infographic có pattern (flow/bars/stat/compare/demo),
source_ids, layout.full/layout.short (side-by-side/stacked), frame, motion
(reveal by step/fade/none), narration_cue và data có label, value, unit cho số, icon tùy ý
trong danh sách search/profile/chat/chart/edit/check/handoff/list/shield. Nếu chưa đủ nguồn
để viết brief, báo lỗi nghiên cứu cụ thể và giữ nguyên trạng thái chờ."""


ASSET_GUIDE = """# Agent tìm và kiểm ảnh theo storyboard

Chỉ xử lý các cảnh được liệt kê trong yêu cầu. Bắt đầu từ trang gốc, tài liệu hoặc demo
chính chủ. Đọc chú thích và nhìn thực tế từng ảnh. Ghi cách đối chiếu đúng chủ thể, phiên
bản và thao tác, căn cứ được phép dùng và ghi công. Ảnh bằng chứng phải có mã SHA-256 của
đúng bytes đã xem. File dùng trong edition phải có đường dẫn tương đối từ media-root.
Ưu tiên 1–2 ứng viên đã kiểm cho mỗi ô ảnh. Giữ phương án dự phòng rõ ràng.
Trong ca sửa, dùng lỗi trả về theo cảnh để thay ứng viên, giữ nguyên dữ kiện và lời đọc.

Trả JSON gồm request_sha256 và scene_assets. scene_assets là đối tượng dùng scene_id
làm khóa, giá trị là danh sách ô ảnh theo đúng count, mỗi ô là danh sách ứng viên theo
ưu tiên. Mỗi ứng viên có page, media_url, credit, rights_basis, kind (evidence/illustration),
reviewed_for, visual_subject, reviewed_sha256 và local_file nếu đã tải. Có thể để một ô
rỗng khi không có ảnh hợp lệ để script ghi đúng lý do giữ. Chỉ trả ứng viên cho các
cảnh trong yêu cầu. Giữ nguyên các trường biên tập thuộc bước trước."""


STORY_GUIDE = """

Khung hình và nội dung hai cột

Với mọi cảnh nội dung, khung bên phải cố định theo mẫu Daily AI. Cột trái có ý chính
và chi tiết người xem cần đọc. Bên phải cho thấy quy trình, cấu trúc, thao tác hoặc
bằng chứng thị giác. Chỉ giữ vài nhãn cần để nhận ra đối tượng, không chép lại bullet.
"""


DIAGRAM_GUIDE = """

Với 2D thêm motion_plan.diagram gồm kind, labels (mỗi nhãn tối đa 23 ký tự) và
note (chú thích tối đa 70 ký tự, tùy chọn). Dùng flow, decision, editor hoặc
test-bench với ba nhãn. Dùng table hoặc tree với bốn nhãn.
Với 3D chọn geometry snapshot-files, commit-catalog hoặc editor-surfaces khi
chuyển động biểu diễn đúng cơ chế. Khai objects là hai hoặc ba nhãn, mỗi nhãn tối đa
24 ký tự. Vật thể, đường đi và nhịp sáng phải khớp lời. Tránh dùng khối 3D trang trí.
"""


ORIGINAL_MOTION_GUIDE = """

Đạo diễn từng infographic

Mỗi cảnh trả lời một câu hỏi. Chọn SmartArt 2D theo quan hệ: tiến trình có thứ tự,
so sánh có cùng mẫu số, cây có phân cấp, dòng thời gian có mốc, mạng có hướng nối.
Chọn 3D khi vị trí, độ sâu hoặc tiếp xúc giải thích được câu hỏi. Ghi trạng thái
trước, hành động bám lời và kết quả thấy được. So bố cục và động tác với các cảnh
trong tập và hai tập gần nhất. Màu và icon trang trí không thay thế phép so này.

Khai visual_purpose, composition và signature_motion trong motion_plan.
Ở 2D, visual_mode=motion_2d, dùng choreography với 3–10 lớp. Mỗi lớp gồm effect,
timing=[mốc bắt đầu, độ dài] theo tỷ lệ thời lượng, shapes và offset=[x,y] (khi cần).
Khung vẽ tọa độ 800×520. Chọn từ hold, lift, slide, pop, wipe, tilt, pulse, travel.
Dùng ít nhất hai hiệu ứng có vai trò khác nhau và hai icon gắn trực tiếp với nội dung.
Lớp có thể kết hợp rect, circle, path, text, icon theo hợp đồng hướng dẫn engine.
Đặt thứ tự trước → hành động → kết quả theo cue lời. Hình phải có chuyển động ở giữa
cảnh như vệt nối đi tới đích, con trỏ thao tác, dữ liệu đi qua bộ lọc. Giữ nhãn để đọc.

Ở 3D, visual_mode=motion_3d, dùng geometry=authored-layout cho cơ chế mới.
Ghi objects là 2–3 nhãn ngắn và spatial_layout gồm models, camera, look_at.
Mốc camera và từng vật dùng [t,x,y,z] từ 0 đến 1. Chỉ nhận box, cylinder, ring.
Ví dụ hai vật: {"models":[{"kind":"box","color":"blue","size":[2,0.2,1],
"poses":[[0,0,0,0],[1,0,0,0]]},{"kind":"ring","color":"gold","size":[0.5,0.05],
"poses":[[0,-1,0.5,0],[0.5,0,0.7,0],[1,1,0.5,0]]}],
"camera":[[0,3,4,8],[1,1,4,8]],"look_at":[0,0.5,0]}.
Tả cú máy và vật chuyển động để phân biệt minh họa với tư liệu. Duyệt video
đã encode ở cả hai tỷ lệ, xem cue thực tế giữa lời và hình.
"""


def request_research(root, job, edition, brand, seen, *, campaign_guidance=None, story_visuals=False,
                     original_motion=False):
    try:
        if job not in JOBS or date.fromisoformat(edition).isoformat() != edition:
            raise ValueError
    except (TypeError, ValueError) as exc:
        raise Invalid("job hoặc ngày kỳ không hợp lệ") from exc
    brand = mapping(brand)
    brand = {key: text(brand.get(key), 150) for key in ("a", "b", "accent", "site")}
    public_url(brand["site"])
    seen = [
        {"topic_key": text(item.get("topic_key"), 64), "url": public_url(item.get("url")).split("?", 1)[0]}
        for item in (mapping(item) for item in array(seen, 0, 200))
    ]
    payload = {"schema_version": 1, "phase": "research", "job": job, "edition": edition,
               "brand": brand, "seen": seen, "selection": SELECTION[job]}
    if campaign_guidance is not None:
        payload["campaign_guidance"] = campaign_guidance
    if story_visuals:
        payload["story_visuals"] = True
    if original_motion:
        payload["original_motion"] = True
    request = wrapped(payload)
    freeze(root, "research-request.json", request)
    directions = RESEARCH_GUIDE + (STORY_GUIDE if story_visuals else "")
    if original_motion:
        directions += ORIGINAL_MOTION_GUIDE
    elif story_visuals:
        directions += DIAGRAM_GUIDE
    else:
        directions += "\n\nVới 3D dùng geometry spatial-flow, hardware-cutaway hoặc layer-stack."
    return current_assets(root) or print_request(root, "research-request.json", request, directions)


def audit_draft(brief, request):
    draft = copy.deepcopy(mapping(brief))
    if draft.get("edition") != request["edition"] or draft.get("brand") != request["brand"]:
        raise Invalid("brief đổi ngày hoặc nhận diện của yêu cầu")
    mapping(draft.get("editorial"))["seen"] = request["seen"]
    sources = validate_brief(draft, request["job"])
    scene_ids = set()
    for scene in array(draft.get("scenes"), 2, 20):
        scene = mapping(scene)
        need = mapping(scene.get("visual_need"))
        if {"candidates", "asset_slots"} & need.keys():
            raise Invalid("brief biên tập phải để phần ứng viên cho bước tìm ảnh")
        count = need.get("count")
        if type(count) is not int or not 0 <= count <= 3:
            raise Invalid("số ảnh mỗi cảnh không hợp lệ")
        scene_info = {**scene, "visual_need": {**need, "asset_slots": [[] for _ in range(count)]}}
        sid = scene_check(scene_info, sources)[0]
        if sid.casefold() in scene_ids:
            raise Invalid("ID cảnh trùng")
        scene_ids.add(sid.casefold())
    return draft


def accept_editor(root, response):
    request_key, request = binding(cached(root, "research-request.json"))
    response = mapping(response)
    if set(response) != {"request_sha256", "brief"} or response["request_sha256"] != request_key:
        raise Invalid("brief không thuộc yêu cầu nghiên cứu này")
    draft = audit_draft(response["brief"], request)
    if "campaign_guidance" in request:
        validate_campaign_brief(draft, request)
    freeze(root, "editorial-draft.json", draft)
    return current_assets(root) or build_asset_request(root, draft, 1, {})


def build_asset_request(root, draft, attempt, issues, previous_response=None):
    wanted = []
    for scene in draft["scenes"]:
        sid = scene["scene_id"]
        if issues and sid not in issues:
            continue
        need = scene["visual_need"]
        if need["count"]:
            wanted.append({"scene_id": sid, "story_point": scene["story_point"],
                           "narration_full": scene["narration_full"], "narration_short": scene["narration_short"],
                           "visual_need": need, "infographic": scene["infographic"], "issues": issues.get(sid, [])})
    request = wrapped({"schema_version": 1, "phase": "assets", "job": draft["job"], "edition": draft["edition"],
                       "draft_sha256": digest(draft), "attempt": attempt, "scenes": wanted,
                       "sources": draft["sources"], "previous_response_sha256": previous_response})
    name = f"assets-request-{attempt}.json"
    freeze(root, name, request)
    return print_request(root, name, request, ASSET_GUIDE)


def current_assets(root, show_request=True):
    status = cached(root, "asset-report.json") or {}
    if status.get("status") == "ASSETS_READY":
        locked_inputs(root)
        final_attempt = 2 if cached(root, "assets-response-2.json") else 1
        return {"state": "ASSETS_READY", "attempt": final_attempt, "asset_report": str(root / "asset-report.json")}
    if status.get("status") == "HOLD" and status.get("editorial_attempt") == 2:
        return {"state": "HOLD", "stage": "assets", "attempt": 2, "asset_report": str(root / "asset-report.json")}
    if show_request:
        for attempt in (2, 1):
            name = f"assets-request-{attempt}.json"
            request = cached(root, name)
            if request is not None:
                binding(request)
                return print_request(root, name, request, ASSET_GUIDE)
    return None


def merge_assets(draft, response, request):
    slots_by_scene = mapping(response)
    targets = {scene["scene_id"]: scene["visual_need"]["count"] for scene in request["scenes"]}
    if slots_by_scene.keys() != targets.keys():
        raise Invalid("phản hồi ảnh phải đúng tập ID cảnh được giao")
    by_scene = {scene["scene_id"]: scene for scene in draft["scenes"]}
    for sid, slots in slots_by_scene.items():
        accepted = []
        for candidates in array(slots, targets[sid], targets[sid]):
            accepted.append([mapping(item) for item in array(candidates, 0, 6)])
        by_scene[sid]["visual_need"]["asset_slots"] = accepted


def accept_assets(root, response, media_root, downloader=None):
    response = mapping(response)
    if set(response) != {"request_sha256", "scene_assets"}:
        raise Invalid("phản hồi ảnh chỉ gồm request_sha256 và scene_assets")
    key = response["request_sha256"]
    draft = mapping(cached(root, "editorial-draft.json"))
    first = cached(root, "assets-request-1.json")
    second = cached(root, "assets-request-2.json")
    candidates = [item for item in (first, second) if item is not None]
    selected = next((item for item in candidates if item.get("request_sha256") == key), None)
    if selected is None:
        raise Invalid("phản hồi không thuộc yêu cầu ảnh của kỳ này")
    _, request = binding(selected)
    attempt = request["attempt"]
    if request["draft_sha256"] != digest(draft):
        raise Invalid("storyboard đã đổi giữa hai bước")
    saved = cached(root, f"assets-response-{attempt}.json")
    if saved is not None and canonical(saved) != canonical(response):
        raise Invalid("phản hồi ảnh lần này đã lưu với dữ liệu khác")
    outcome = current_assets(root, show_request=False)
    if outcome is not None:
        if saved is None:
            raise Invalid("luồng ảnh của kỳ đã kết thúc")
        return outcome
    if attempt == 1 and second is not None:
        return print_request(root, "assets-request-2.json", second, ASSET_GUIDE)
    combined = copy.deepcopy(draft)
    for scene in combined["scenes"]:
        need = scene["visual_need"]
        need["asset_slots"] = [[] for _ in range(need["count"])]
    if attempt == 2:
        first_response = mapping(cached(root, "assets-response-1.json"))
        first_key, first_request = binding(first)
        if (first_response["request_sha256"] != first_key
            or request["previous_response_sha256"] != digest(first_response)):
            raise Invalid("phản hồi ảnh trước không còn khớp")
        merge_assets(combined, first_response["scene_assets"], first_request)
    merge_assets(combined, response["scene_assets"], request)
    freeze(root, f"assets-response-{attempt}.json", response)
    if (root / "package.json").exists():
        raise Invalid("gói đã dựng phải được giữ nguyên")
    if prepare(combined, media_root, root, draft["job"], downloader):
        locked_inputs(root)
        return {"state": "ASSETS_READY", "attempt": 2 if cached(root, "assets-response-2.json") else attempt,
                "asset_report": str(root / "asset-report.json")}
    report = mapping(cached(root, "asset-report.json"))
    write_json(root / "asset-report.json", {**report, "editorial_attempt": attempt})
    failed = {line["scene"]: {"errors": line["errors"], "assets": line["assets"]}
              for line in report["scenes"] if line["errors"]}
    if attempt == 1 and failed and failed.keys() <= {scene["scene_id"] for scene in request["scenes"]}:
        return build_asset_request(root, draft, 2, failed, digest(response))
    return {"state": "HOLD", "stage": "assets", "attempt": attempt, "asset_report": str(root / "asset-report.json")}
