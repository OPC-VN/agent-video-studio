---
name: video-routing
description: "Make any video - start here: the entry point and routing table for any new video or short animated film before writing code or HyperFrames HTML (animated story, paper-cut, chalkboard, low-poly, explainer, lesson, data news, zoom presentation, lyric, vlog, real-estate, remake). For a one-off animated film in a film style, start here to route brief/storyboard → video-library (film-styles) → video-kit (animated-film). Runs brief → storyboard → style → build → check → handoff, and owns storyboards, style choice, and the video-studio station and CLI (doctor, init, render, narrate). Not for the next episode of an existing series or real-estate maps (video-kit), writing a HyperFrames composition once the storyboard is set (hyperframes), or cutting footage (video-edit)."
metadata:
  version: "0.15.2"
  author: agent-video-studio
---

# Làm video: bắt đầu ở đây

Dùng skill này để chọn quy trình và bộ dựng. `video-studio` trả mã thoát `0` ok · `1` lỗi render (chạy lại được) · `2` gọi hay cấu hình sai (sửa rồi mới chạy) · `3` thiếu trạm hay công cụ (cài tiếp); có `--json` thì dòng cuối stdout là một object JSON.

## Quy trình 6 bước

Chi tiết và nhánh rút gọn: [`video-workflow.md`](references/video-workflow.md). Chỉ giao phân tích hay thiết kế thì dừng ở đó.

**Trước hết chọn mức tự do** ([`creative-modes.md`](references/creative-modes.md)) và báo một câu: **Theo khuôn** (chuỗi, bản tin, thương hiệu có theme) · **Dựa khuôn** (làm một lần, mặc định: mượn đồ nghề, tự nghĩ chuyện và hình) · **Tự do** (không kit nào hợp, hoặc người dùng muốn khác). Hai mức sau: nghĩ ẩn dụ trước, tra thư viện sau.

1. **Brief:** mục tiêu người xem, nhóm sản phẩm ([`product-profiles.md`](references/product-profiles.md)), thương hiệu, thời lượng, khung hình, video mẫu nếu có. Thiếu thương hiệu thì hỏi, không bịa.
2. **Storyboard:** lời, nguồn hình, 2D/3D và motion — [`storyboard-general.md`](references/storyboard-general.md); chuyển thể video mẫu — [`storyboard-remix.md`](references/storyboard-remix.md).
3. **Phong cách:** theme thương hiệu hay phong cách phim — [`style-choosing.md`](references/style-choosing.md).
4. **Dựng:** skill của dòng tương ứng trong bảng dưới; composition HyperFrames thì sang `hyperframes` và render qua `video-studio render`.
5. **Kiểm:** xem và nghe bản encode thật, đối chiếu storyboard; lỗi chất lượng tra [`production-techniques.md`](references/production-techniques.md). `NOT_CHECKED` không phải PASS.
6. **Bàn giao:** file trong `--out`, ghi phần chưa kiểm và quyền tài sản; vừa giao video dài thì hỏi có muốn làm short không.

## Bảng tình huống

| Người dùng muốn | Skill vào | Đọc tiếp |
|---|---|---|
| làm video, chưa rõ loại | `video-routing` | `video-workflow.md`, `product-profiles.md` |
| kể chuyện qua nhân vật và minh chứng 2D/3D | `video-routing`, `video-kit` | `storytelling.md`, `video-story-telling.md` |
| phim 3D giải thích có lời kể (công nghệ, khoa học, khái niệm) | `video-kit` | `tech-3d.md` |
| zoom trên canvas 2D | `video-kit` | `zoom-presentation.md` |
| doodle: tay đi viền, tô ảnh, vật chuyển động trong khung tĩnh | `video-doodle`, `video-kit` | `doodle.md` |
| storyboard một video mới | `video-routing` | `storyboard-general.md` |
| chọn phong cách, theme | `video-routing` | `style-choosing.md` |
| phim hoạt hình ngắn theo một phong cách phim (giấy cắt, đồ thị, low-poly, bảng phấn…) | `video-kit`, `video-library` | `animated-film.md`, `film-styles.md` |
| video dạy học trộn người hay avatar + màn hình + hoạt hoạ | `video-kit` | `vlog.md` |
| làm giống video mẫu, cần nhanh (transcript + lưới khung) | `video-mimic` | `video-reference-analysis.md` |
| làm video của mình theo video mẫu đã phân tích | `video-routing` | `storyboard-remix.md` |
| bóc từng shot, đo nhịp video mẫu; học cả bộ video | `video-mimic` | `video-reverse-engineer.md` |
| tìm hiệu ứng, chuyển cảnh, layout, phong cách, tư liệu | `video-library` | `library-map.md`, `effect-sources.md` |
| chữ chạy theo nhạc; ảnh tĩnh có hiệu ứng; nét mực chuyển động | `video-library` | `lyric-video-effects.md`, `photo-ambient-effects.md`, `line-art-motion.md` |
| lyric video từ một bản nhạc | `music-to-video` | — |
| đổi video dài thành loạt short dọc | `video-long-to-shorts` | — |
| cắt footage quay thật; xoá vùng hay logo trong video | `video-edit`, `video-cleanup` | — |
| avatar nói; cảnh sinh bằng AI; infographic | `avatar-create`, `video-scene-generation`, `infographic-production` | — |
| video bất động sản: dự án, lô đất, bản đồ chuyển động | `video-kit` | `real-estate.md` |
| tập mới của một chuỗi, giữ phong cách các tập trước | `video-kit` | `vlog.md`, `real-estate.md`, `lyric.md`, `news.md` |
| lấy lại intro, logo, nhạc, bố cục của tập trước | `video-kit` | `vlog.md` |
| video từ dữ liệu (bản tin, deep-dive); lồng tiếng video câm | `video-routing` | `cli-guide.md`, `news-image-search.md` |
| trạm, cài đặt, lệnh | `video-routing` | `station-and-commands.md`, `cli-guide.md` |
| viết composition HyperFrames (gồm 20 skill HyperFrames chủ đề) | `hyperframes` | — |

Luật riêng từng việc (genvideo, avatar, cleanup, FFmpeg, bất động sản, thư viện): [`routing-details.md`](references/routing-details.md). Ý tưởng, hook, lịch đăng thuộc `agent-marketing-team`; deck HTML thuộc `agent-design-studio`.

## Phân vai với `hyperframes`

`video-routing` lo từ brief tới storyboard và phong cách; khi storyboard đã chốt và việc là viết HTML, CSS, chuyển động của composition, `hyperframes` nhận việc. Video mới chưa chốt storyboard thì đi qua `video-routing` trước, không vào thẳng `hyperframes` hay `general-video`; mức Tự do không có kit hợp thì dựng bằng `general-video`. Composition HyperFrames render qua `video-studio render` (ghim bản HyperFrames cụ thể, không bao giờ `latest`).

## Reference

| Reference | Khi nào đọc |
|---|---|
| [`creative-modes.md`](references/creative-modes.md) | mọi video mới: chọn mức tự do, cách nghĩ ẩn dụ |
| [`video-workflow.md`](references/video-workflow.md) | đầu ra từng bước, nhánh rút gọn, URL mẫu → template |
| [`product-profiles.md`](references/product-profiles.md) | chọn nhóm sản phẩm theo mục tiêu người xem |
| [`storytelling.md`](references/storytelling.md) | khi kể chuyện bằng cast, 2D/3D và âm theo cảnh |
| [`storyboard-general.md`](references/storyboard-general.md) | lập hay sửa storyboard một video mới |
| [`storyboard-remix.md`](references/storyboard-remix.md) | đã có bản đồ video mẫu, làm storyboard từ nội dung của người dùng |
| [`style-choosing.md`](references/style-choosing.md) | brief chưa chốt video trông thế nào |
| [`production-techniques.md`](references/production-techniques.md) | có lỗi chất lượng cụ thể hoặc cần bàn giao |
| [`station-and-commands.md`](references/station-and-commands.md) | chọn, cài, di trú trạm; tiền kiểm; giọng clone |
| [`cli-guide.md`](references/cli-guide.md) | chi tiết từng lệnh, chỗ hay hỏng |
| [`news-image-search.md`](references/news-image-search.md) | video tin cần ảnh thật của chủ thể |
| [`lyric-reference-integration.md`](references/lyric-reference-integration.md) | lyric có video mẫu |
| [`routing-details.md`](references/routing-details.md) | cần luật riêng của một việc |
| [`skill-map.md`](references/skill-map.md) | cần biết một skill mở gì, trỏ tới đâu |

Khuôn dùng chung ở `assets/`: `brief.md`, `treatment.md`, `storyboard.md`, `storyboard-academic.md`, `storyboard-template.md`, `process-template.md`.

## Luật cứng

- Lệnh cần HyperFrames hay trạm: chạy `video-studio doctor --json` trước; mã `3` thì hướng dẫn người dùng cài, không tự cài khi chưa được giao. Trạm chọn tường minh, không đoán; máy có `OPCOS_WORKSPACES` mà muốn trạm trong repo thì `video-studio init --mode embedded --yes`.
- Dừng đúng ở đầu ra được giao và ở các điểm duyệt đã định trong `video-workflow.md`; chỉ được giao thiết kế thì không tự dựng hết video.
- Chỉ tải video mẫu khi người dùng nói đúng URL; không nhân bản người, giọng, khuôn mặt trong mẫu.
- Lời đọc viết cho tai: trước khi soạn lời, đọc skill `voice-routing` của `agent-voice-studio`.
