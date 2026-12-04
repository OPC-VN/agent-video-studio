---
name: video-routing
description: "Make any video - start here: the entry point and routing table for any new video or short animated film before writing code or HyperFrames HTML (animated story, paper-cut, chalkboard, low-poly, explainer, lesson, data news, zoom presentation, lyric, vlog, real-estate, remake). For a one-off animated film in a film style, start here to route brief/storyboard → video-library (film-styles) → video-kit (animated-film). Runs brief → storyboard → style → build → check → handoff, and owns storyboards, style choice, and the video-studio station and CLI (doctor, init, render, narrate). Not for the next episode of an existing series or real-estate maps (video-kit), writing a HyperFrames composition once the storyboard is set (hyperframes), or cutting footage (video-edit)."
metadata:
  version: "0.14.0"
  author: agent-video-studio
---

# Làm video: bắt đầu ở đây

Dùng skill này để chọn quy trình và bộ dựng. `video-studio` trả mã thoát `0` ok · `1` lỗi render (chạy lại được) · `2` gọi hay cấu hình sai (sửa rồi mới chạy) · `3` thiếu trạm hay công cụ (cài tiếp); có `--json` thì dòng cuối stdout là một object JSON.

## Quy trình 6 bước

Chi tiết từng bước, đầu ra và các nhánh rút gọn: [`video-workflow.md`](references/video-workflow.md). Chỉ giao phân tích hay thiết kế thì dừng đúng ở đầu ra được giao.

1. **Brief:** mục tiêu người xem, nhóm sản phẩm ([`product-profiles.md`](references/product-profiles.md)), thương hiệu, thời lượng, khung hình, video mẫu nếu có. Thiếu thương hiệu thì hỏi, không bịa.
2. **Storyboard:** lời, nguồn hình, 2D/3D và motion — [`storyboard-general.md`](references/storyboard-general.md); chuyển thể video mẫu — [`storyboard-remix.md`](references/storyboard-remix.md).
3. **Phong cách:** theme thương hiệu hay phong cách phim — [`style-choosing.md`](references/style-choosing.md); tra thư viện trước khi sáng tác.
4. **Dựng:** skill của dòng tương ứng trong bảng dưới; composition HyperFrames thì sang `hyperframes` và render qua `video-studio render`.
5. **Kiểm:** xem và nghe bản encode thật, đối chiếu storyboard; lỗi chất lượng tra [`production-techniques.md`](references/production-techniques.md). `NOT_CHECKED` không phải PASS.
6. **Bàn giao:** file trong `--out`, ghi phần chưa kiểm và quyền tài sản; vừa giao video dài thì hỏi có muốn làm short không.

## Bảng tình huống

| Người dùng muốn | Skill vào | Đọc tiếp |
|---|---|---|
| làm video, chưa rõ loại | `video-routing` | `video-workflow.md`, `product-profiles.md` |
| kể chuyện qua nhân vật và minh chứng 2D/3D | `video-routing`, `video-kit` | `storytelling.md`, `video-story-telling.md` |
| zoom trên canvas 2D | `video-kit` | `zoom-presentation.md` |
| doodle tay đi viền, tô ảnh ImageGen và làm từng vật chuyển động trong khung tĩnh | `video-doodle`, `video-kit` | `doodle.md` |
| storyboard một video mới | `video-routing` | `storyboard-general.md` |
| chọn phong cách, theme | `video-routing` | `style-choosing.md` |
| phim hoạt hình ngắn theo một phong cách phim (giấy cắt, đồ thị kể chuyện, đảo low-poly, bảng phấn…; làm một lần hoặc chuỗi) | `video-kit`, `video-library` | `animated-film.md`, `film-styles.md` |
| video dạy học trộn người hay avatar + màn hình + hoạt hoạ; tập mới của chuỗi vlog | `video-kit` | `vlog.md` |
| làm giống video mẫu, cần nhanh (transcript + lưới khung) | `video-mimic` | `video-reference-analysis.md` |
| làm video của mình theo video mẫu đã phân tích | `video-routing` | `storyboard-remix.md` |
| bóc từng shot, đo nhịp video mẫu bằng máy; học cả bộ video | `video-mimic` | `video-reverse-engineer.md` |
| tìm hiệu ứng, chuyển cảnh, layout, phong cách, tư liệu | `video-library` | `library-map.md`, `effect-sources.md` |
| chữ chạy theo nhạc; ảnh tĩnh có sao, đom đóm, tia nắng; nét mực chuyển động | `video-library` | `lyric-video-effects.md`, `photo-ambient-effects.md`, `line-art-motion.md` |
| lyric video từ một bản nhạc | `music-to-video` | — |
| đổi video dài thành loạt short dọc | `video-long-to-shorts` | — |
| cắt footage quay thật; xoá vùng hay logo trong video | `video-edit`, `video-cleanup` | — |
| avatar nói; cảnh sinh bằng AI; infographic | `avatar-create`, `video-scene-generation`, `infographic-production` | — |
| video bất động sản: dự án, lô đất, bản đồ chuyển động | `video-kit` | `real-estate.md` |
| làm tập mới của một chuỗi (vlog, bất động sản, lyric, bản tin) giữ phong cách các tập trước | `video-kit` | `vlog.md`, `real-estate.md`, `lyric.md`, `news.md` |
| lấy lại intro, logo, nhạc, bố cục của tập trước | `video-kit` | `vlog.md` |
| video từ dữ liệu (bản tin, deep-dive); lồng tiếng video câm | `video-routing` | `cli-guide.md`, `news-image-search.md` |
| trạm, cài đặt, lệnh `video-studio` | `video-routing` | `station-and-commands.md`, `cli-guide.md` |
| viết composition HyperFrames (gồm 20 skill HyperFrames chủ đề) | `hyperframes` | — |

Luật riêng từng việc (genvideo, avatar, cleanup, FFmpeg, bất động sản, thư viện): [`routing-details.md`](references/routing-details.md). Ý tưởng, hook, lịch đăng thuộc `agent-marketing-team`; deck HTML thuộc `agent-design-studio`.

## Phân vai với `hyperframes`

`video-routing` lo từ brief tới storyboard và phong cách; khi storyboard đã chốt và việc là viết HTML, CSS, chuyển động của composition, `hyperframes` nhận việc. Với phim hoạt hình ngắn theo phong cách phim hoặc video mới chưa chốt storyboard, đi qua `video-routing` / `video-kit` (`animated-film`) và `video-library` (`film-styles.md`) trước — không vào thẳng `hyperframes` hay `general-video`. Composition HyperFrames render qua `video-studio render` (ghim bản HyperFrames cụ thể, không bao giờ `latest`).

## Reference

| Reference | Khi nào đọc |
|---|---|
| [`video-workflow.md`](references/video-workflow.md) | mọi yêu cầu làm video: đầu ra từng bước, ba draft, các nhánh rút gọn, URL mẫu → template |
| [`product-profiles.md`](references/product-profiles.md) | yêu cầu bắt đầu từ mục tiêu người xem; chọn một nhóm sản phẩm chính |
| [`storytelling.md`](references/storytelling.md) | khi kể chuyện bằng cast, 2D/3D và âm theo cảnh |
| [`storyboard-general.md`](references/storyboard-general.md) | lập hay sửa storyboard một video mới |
| [`storyboard-remix.md`](references/storyboard-remix.md) | đã có bản đồ video mẫu, cần brief, treatment, storyboard từ nội dung của người dùng |
| [`style-choosing.md`](references/style-choosing.md) | brief chưa chốt video trông thế nào |
| [`production-techniques.md`](references/production-techniques.md) | brief có lỗi chất lượng cụ thể hoặc cần bàn giao output |
| [`station-and-commands.md`](references/station-and-commands.md) | chọn, cài, di trú trạm; tiền kiểm; lời đọc bằng giọng clone; biến môi trường |
| [`cli-guide.md`](references/cli-guide.md) | chi tiết từng lệnh `video-studio`, chỗ hay hỏng |
| [`news-image-search.md`](references/news-image-search.md) | video tin cần ảnh thật của chủ thể |
| [`lyric-reference-integration.md`](references/lyric-reference-integration.md) | lyric video có video mẫu |
| [`routing-details.md`](references/routing-details.md) | bảng tình huống đã chỉ skill nhưng cần luật riêng của việc đó |
| [`skill-map.md`](references/skill-map.md) | cần biết một skill mở gì hoặc trỏ tới đâu (bản đồ kích hoạt, bảng kit) |

Khuôn dùng chung ở `assets/`: `brief.md`, `treatment.md`, `storyboard.md`, `storyboard-academic.md`, `storyboard-template.md`, `process-template.md`.

## Luật cứng

- Lệnh cần HyperFrames hay trạm: chạy `video-studio doctor --json` trước; mã `3` thì hướng dẫn người dùng cài, không tự cài khi chưa được giao. Trạm chọn tường minh, không đoán; máy có `OPCOS_WORKSPACES` mà muốn trạm trong repo thì `video-studio init --mode embedded --yes`.
- Dừng đúng ở đầu ra được giao và ở các điểm duyệt đã định trong `video-workflow.md`; chỉ được giao thiết kế thì không tự dựng hết video.
- Chỉ tải video mẫu khi người dùng nói đúng URL; không nhân bản người, giọng, khuôn mặt trong mẫu.
- Lời đọc viết cho tai: trước khi soạn lời, đọc skill `voice-routing` của `agent-voice-studio`.
