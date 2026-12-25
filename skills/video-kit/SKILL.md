---
name: video-kit
description: "Make the next video of a series: pick a kit (vlog, real-estate, lyric, news, animated-film, tech-3d, zoom-presentation, doodle), reuse the shared assets and look of earlier episodes kept in the station, storyboard by the kit's template, build with the kit's engine skill, then log the new episode. Also retrieves an old episode's intro, logo or music for a new one, holds the real-estate map videos (project location, land plot, moving map), and provides the animated-film kit (20-60 s stylized films: paper-cut, chalkboard, low-poly, dataviz) and the tech-3d kit (20-360 s narrated 3D explainers), once routed via video-routing (or as a series). Not for learning from someone else's video (video-mimic), finding one standalone effect (video-library), cutting footage (video-edit), or starting a one-off video without a brief/storyboard yet (video-routing)."
metadata:
  version: "0.15.2"
  author: agent-video-studio
---

# Làm tập mới của một chuỗi theo bộ mẫu (kit)

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

Dùng kit theo hai cách. **Chuỗi (Theo khuôn):** giữ khung, nhịp, tài sản dùng chung, đổi nội dung theo tập. **Video làm một lần (Dựa khuôn):** mượn đồ nghề của kit, tự nghĩ ẩn dụ, bối cảnh, nhân vật và nhịp mới; xem [creative-modes.md](../video-routing/references/creative-modes.md). Video mới bắt đầu ở `video-routing`.

## Chọn kit

| Kit | Chuỗi nào | Engine dựng | Đọc |
|---|---|---|---|
| `vlog` | giảng dạy, vlog kiến thức, kể chuyện: người hoặc avatar + màn hình + hoạt hoạ | `hyperframes`, `video-edit` | [vlog.md](references/vlog.md) |
| `real-estate` | bất động sản 9:16 trên bản đồ thật | `hyperframes` + script bản đồ của kit | [real-estate.md](references/real-estate.md) |
| `lyric` | lyric video từ một bản nhạc | `music-to-video` | [lyric.md](references/lyric.md) |
| `news` | bản tin dữ liệu 16:9 và short 9:16 từ một spec | `video-studio render` | [news.md](references/news.md) |
| `doodle` | chuyện kể bằng tay đi viền, tô ảnh, hình chuyển động trong khung tĩnh | `video-doodle` + `hyperframes` | [doodle.md](references/doodle.md) |
| `zoom-presentation` | bài giảng bằng canvas 2D lớn, camera zoom và pan giữa các vùng | `hyperframes` + GSAP | [zoom-presentation.md](references/zoom-presentation.md) |
| `video-story-telling` | phim có lời kể, nhân vật, diễn xuất và đồ họa minh chứng; tập đầu hoặc cả chuỗi | `hyperframes` + GSAP + Three.js | [video-story-telling.md](references/video-story-telling.md) |
| `tech-3d` | phim 3D 20–360 s giải thích khái niệm, có lời kể; cảnh viết mới cho từng phim | `hyperframes` + Three.js | [tech-3d.md](references/tech-3d.md) |
| `animated-film` | phim hoạt hình ngắn 20–60 s theo một phong cách phim (giấy cắt, đồ thị, low-poly…; `style: <slug>`) | `hyperframes` (cảnh 3D thêm `three`) | [animated-film.md](references/animated-film.md) |

Không kit nào hợp, hoặc video làm một lần chưa có ý và storyboard: quay về `video-routing`. Kit `animated-film` chưa chọn phong cách: tra `film-styles.md` của `video-library`. Muốn biến một video mẫu của người khác thành kit: học bằng `video-mimic` trước, rồi viết kit theo [kit-template.md](assets/kit-template.md).

## Làm tập mới

1. **Đọc kit** ở bảng trên: bảy mục (nguồn gốc và quyền, bất biến sáng tạo, hợp đồng câu chuyện, thời gian và khung hình, vật liệu, kiểm duyệt, tập cũ). Đọc `assets/<kit>/kit.json` để lấy tỷ lệ, thời lượng, engine, khuôn.
2. **Đọc sổ tập** `<ô library>/kits/<kit>/episodes.jsonl`. Chưa có thì đây là tập 1: tạo thư mục kit ở trạm (mục «Thư mục trạm») và chép khuôn [episodes-template.jsonl](assets/episodes-template.jsonl).
3. **Lấy tài sản dùng chung** ở `<ô library>/kits/<kit>/shared/` (intro, logo, nhạc, ảnh) và tham số riêng `kit.local.json`; ghi nguồn và quyền từng file vào manifest tập này.
4. **Storyboard theo khuôn của kit** (trường `storyboard`, `brief` trong `kit.json`); với chuỗi, giữ phần bất biến và chỉ đổi chỗ kit cho thay. Qua cổng duyệt của kit trước khi dựng.
5. **Dựng bằng engine kit chỉ định** (trường `engine_skill`); hiệu ứng: chọn ý trước, `video-library` có sẵn thì dùng, không thì tự viết. Render qua `video-studio render` hay script của kit; đọc mã thoát, không đọc chữ.
6. **Ghi một dòng vào `episodes.jsonl`** (số tập, ngày, project, phong cách, file dùng chung, quyền, ghi chú cho tập sau). Không ghi dòng khi tập chưa qua kiểm duyệt.

## Lấy lại tài sản tập cũ

Cần intro, logo động, nhạc, bố cục của tập trước: đọc `episodes.jsonl` tìm tập, mở `shared/` hoặc `projects/<tên>/` của tập đó, chép file sang project mới và ghi vào manifest. Không có sổ thì **hỏi người dùng** tập nào, không đoán từ tên file. Tài sản không có trong sổ và không có trong trạm thì không bịa: báo thiếu và đề nghị làm mới theo khuôn kit.

## Luật quyền và khử danh tính

- **Tái tạo y hệt chỉ áp cho chuỗi của chính người dùng** (tư liệu của họ, hoặc có văn bản cho phép).
- Kit dựng từ video của người khác chỉ giữ cấu trúc, nhịp, hiệu ứng, và phải qua khử danh tính của `video-mimic` (`video_studio/reference/gate.py`) trước khi thành khuôn. Không dùng lại hình, người, giọng, nhạc, logo của video mẫu.
- Người thật, giọng thật, khuôn mặt: chỉ khi có lời đồng ý ghi trong hồ sơ (`avatar-create`, `voice-routing`). Ảnh bản đồ, nhạc, ảnh: ghi giấy phép từng file.
- Số liệu có nguồn, không hứa giá, người dùng chốt dữ kiện. Tải tài nguyên hay gọi dịch vụ ngoài chỉ khi người dùng cho phép trong phiên.
- Dữ liệu tập (sổ, tham số riêng, tài sản dùng chung) nằm ở trạm, **không vào Git**; `tests/test_video_kit.py` chặn `episodes.jsonl` và `kit.local.json` trong `skills/`.

## Thư mục trạm

`<ô library>/kits/<kit>/` gồm `kit.local.json` (tên chuỗi, thương hiệu, giọng; không có mặc định trong repo), `episodes.jsonl` (mỗi tập một dòng), `shared/` (tài sản dùng chung giữa các tập). Lệnh `python "<gốc plugin>/scripts/station_resolve.py" root` in đường trạm đang dùng.

**Sao lưu và chuyển máy:** `video-studio backup` gom cả trạm trừ nháp và cache, nên đã có `library/`. `video-studio export --personal` chỉ mang tài sản project: chuyển máy bằng gói cá nhân phải thêm `--include library` mới đem theo sổ tập và tài sản dùng chung.

## Script

- `scripts/pace_check.py <pacing.md> [--profile presenter|animation]`: kiểm nhịp cảnh của kit `vlog` (chạy, không cần đọc). Thoát 0 đạt, 1 lỗi nhịp, 2 không đọc được bảng.
- `scripts/tech-3d/`: `timeline.py` (kịch bản → mốc từng từ), `stills.py` (bảng ảnh tĩnh), `mix.py` (lời, nhạc, tiếng động) của kit `tech-3d`.
- `scripts/real-estate/short-map/`: `capture-map.mjs` (quay bản đồ từng khung bằng Chrome headless), `build.py` (dựng project HyperFrames từ job + ảnh quay), `mix.py` (trộn lời và hiệu ứng âm thanh) của cách dựng `short-map`; chạy theo [short-map.md](references/real-estate/short-map.md). Hai cách dựng còn lại: `assets/real-estate/location/`, `assets/real-estate/land-plot/`.

## Reference

| Reference | Khi nào đọc |
|---|---|
| [kit-template.md](assets/kit-template.md) | khi viết hoặc sửa kit: bảy mục bắt buộc |
| [kit.schema.json](assets/kit.schema.json) | thêm hay sửa `kit.json` của kit |
| [vlog.md](references/vlog.md) | khi làm chuỗi giảng dạy, vlog |
| [real-estate.md](references/real-estate.md) | video bất động sản 9:16: chọn cách dựng `location`, `land-plot`, `short-map` |
| [lyric.md](references/lyric.md) | khi làm lyric video |
| [news.md](references/news.md) | bản tin dữ liệu 16:9 + short 9:16 từ spec; deep-dive một tin hoặc kho mã |
| [doodle.md](references/doodle.md) | khi tay đi viền, tô ảnh tại chỗ |
| [animated-film.md](references/animated-film.md) | phim hoạt hình theo một phong cách phim; ba phim mẫu |
| [tech-3d.md](references/tech-3d.md) | khi làm phim 3D giải thích: đồ nghề, bẫy, thời gian máy |
| [zoom-presentation.md](references/zoom-presentation.md) | khi thiết kế canvas 2D và hành trình camera |
| [video-story-telling.md](references/video-story-telling.md) | khi kể chuyện có cast, camera, 2D/3D và âm theo hành động |
