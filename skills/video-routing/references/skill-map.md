# Bản đồ kích hoạt của 31 skill

**Khi nào đọc:** cần biết một skill kích hoạt khi nào, mở reference nào, trỏ tới khuôn, thư viện, kit, engine nào; hoặc vừa thêm, gộp, đổi tên một skill. `video-routing/SKILL.md` giữ bảng tình huống (việc → skill); bản đồ này giữ chiều ngược lại (skill → mở gì).

`tests/test_skill_map.py` giữ bản đồ khớp cây thật: đủ một dòng cho mỗi skill, cột «Kích hoạt khi» bằng 32 ký tự đầu của `description`, mọi đường ghi ở đây tồn tại. Thêm skill mà quên dòng ở đây thì test đỏ.

## Quy ước

- **Tầng:** `chính` (bốn skill chính), `hành động` (sáu skill tự viết làm một việc cụ thể), `engine` (21 skill HyperFrames distill từ upstream, giữ nguyên nội dung, DN1).
- **Kích hoạt khi:** 32 ký tự đầu của `description`, phần agent thấy đầu tiên trong danh mục skill của host. Muốn đổi tín hiệu kích hoạt thì sửa `description` rồi sửa ô này cho khớp.
- **Mở reference:** đường tính từ thư mục của skill ở dòng đó, kèm chữ «khi nào». Skill HyperFrames ghi «theo upstream»: reference của chúng do upstream giữ.
- **Khuôn / asset, Thư viện / kit, Engine:** đường tính từ `skills/`; tên skill để trần trong dấu code; `video-studio <lệnh>` là lệnh CLI, không phải skill.

## Skill

| Skill | Tầng | Kích hoạt khi (32 ký tự đầu mô tả) | Mở reference (khi nào) | Khuôn / asset | Thư viện / kit trỏ tới | Engine |
|---|---|---|---|---|---|---|
| `video-routing` | chính | Make any video - start here: the | `references/video-workflow.md` mọi yêu cầu làm video; `references/storyboard-general.md` lập storyboard; `references/storyboard-remix.md` storyboard theo video mẫu đã phân tích; `references/style-choosing.md` brief chưa chốt phong cách; `references/skill-map.md` cần biết một skill mở gì, trỏ tới đâu | `video-routing/assets/brief.md`, `video-routing/assets/storyboard.md`, `video-routing/assets/treatment.md` | `video-library`, `video-kit`, `video-mimic` | `hyperframes`, `video-studio render` |
| `video-mimic` | chính | Mimic a sample video, not copy: | `references/video-reference-analysis.md` phương pháp nhanh; `references/video-reverse-engineer.md` bóc từng shot bằng rea-video; `references/copy-pipeline.md` đi trọn video mẫu → video mới; `references/corpus-study.md` học cả bộ video cùng thể loại | `video-mimic/references/video-reference-analysis/beat-map.md` | `video-library`, `video-kit`, `video-routing` | `video-studio reference` |
| `video-library` | chính | Find a video style, effect or as | `references/library-map.md` tìm một thành phần; `references/film-styles.md` chọn phong cách phim; `references/effect-sources.md` tra nguồn hiệu ứng; `references/search-cli.md` tìm bằng lệnh; `references/hyperframes-port.md` chuyển code demo sang HyperFrames | `video-library/assets/film-styles/style-index.json`, `video-library/assets/vlog-catalog/pattern-index.md` | `video-kit`, `video-routing` | `hyperframes`, `video-studio effect` |
| `video-kit` | chính | Make the next video of a series: | `references/vlog.md`, `references/real-estate.md`, `references/lyric.md`, `references/news.md` mỗi file một kit, mở khi làm tập mới của chuỗi đó; `references/animated-film.md` phim hoạt hình theo một phong cách phim | `video-kit/assets/kit-template.md`, `video-kit/assets/kit.schema.json`, `video-kit/assets/episodes-template.jsonl` | `video-library`, `video-routing` | `hyperframes`, `music-to-video`, `video-edit`, `video-studio render` |
| `avatar-create` | hành động | Use when someone wants a talking | `references/avatar-profile.md` lần đầu dựng avatar; `references/avatar-quality.md` chấm một bản dựng; `references/avatar-voice.md` cần WAV bằng giọng clone | — | — | `video-studio avatar` |
| `infographic-production` | hành động | Use when creating a reusable sta | `references/asset-and-compositing.md` trước bước 1 và khi ghép lớp | — | `video-routing` | — |
| `video-cleanup` | hành động | Use when an agent must inspect, | — (không có reference; luật nằm ở `SKILL.md`) | — | `video-routing` | `video-studio cleanup` |
| `video-doodle` | hành động | Build colored doodle stories fro | `references/production-runbook.md` làm trọn tập và kiểm; `references/drawing-and-motion.md` dựng tay, nét và hình động; `references/materials.md` chọn nguồn hình, tay, bút và âm | — | `video-kit` | `hyperframes` |
| `video-edit` | hành động | Use when cutting real recorded f | `references/ffmpeg-tool-index.md` chọn công cụ FFmpeg | — | `video-library`, `video-routing` | `video-studio edit` |
| `video-long-to-shorts` | hành động | Turn a finished long video into | `references/workflow.md` trước bước 0; `references/selection-rubric.md` chọn ý cho short; `references/vertical-layout.md` bố cục dọc; `references/qa-checklist.md` kiểm trước giao | `video-long-to-shorts/assets/templates` | `video-library` | `hyperframes` |
| `video-scene-generation` | hành động | Use when a video needs a generat | `references/prompting.md` viết prompt cảnh; `references/example-storyboard.md` lập storyboard cảnh sinh | — | — | `video-studio genvideo` |
| `embedded-captions` | engine | Add captions or subtitles to an | theo upstream | — | — | — |
| `faceless-explainer` | engine | Turn arbitrary text - an article | theo upstream | — | `video-routing` | — |
| `figma` | engine | Import Figma content into a Hype | theo upstream | — | — | — |
| `general-video` | engine | Author or edit a custom HyperFra | theo upstream | — | `video-library` | — |
| `hyperframes` | engine | Mandatory entry point for any re | theo upstream | — | `video-library`, `video-routing` | — |
| `hyperframes-animation` | engine | All animation knowledge for Hype | theo upstream | — | `video-library` | — |
| `hyperframes-audio` | engine | Mix audio that is already placed | theo upstream | — | — | — |
| `hyperframes-cli` | engine | The HyperFrames CLI development | theo upstream | — | — | `video-studio render` |
| `hyperframes-core` | engine | The HyperFrames composition cont | theo upstream | — | — | — |
| `hyperframes-creative` | engine | Non-animation creative direction | theo upstream | — | `video-library`, `video-routing` | — |
| `hyperframes-keyframes` | engine | Seek-safe 2D and 3D keyframes in | theo upstream | — | — | — |
| `hyperframes-registry` | engine | Search, install and wire registr | theo upstream | — | `video-library` | — |
| `hyperframes-studio` | engine | Timeline conventions for a Hyper | theo upstream | — | — | — |
| `media-use` | engine | The single skill for every media | theo upstream | — | `video-library` | — |
| `motion-graphics` | engine | A short design-led motion graphi | theo upstream | — | `video-library` | — |
| `music-to-video` | engine | Use when turning a music track, | theo upstream | — | `video-library`, `video-kit` | — |
| `pr-to-video` | engine | Turn a GitHub pull request - a P | theo upstream | — | — | — |
| `product-launch-video` | engine | Turn a product or marketing URL, | theo upstream | — | — | — |
| `remotion-to-hyperframes` | engine | Port an existing Remotion (React | theo upstream | — | — | — |
| `slideshow` | engine | Author a HyperFrames slideshow - | theo upstream | — | — | — |
| `talking-head-recut` | engine | Package an existing talking-head | theo upstream | — | — | — |

## Kit của `video-kit`

Mỗi kit là một reference cấp một của `video-kit`; chi tiết, quy tắc quyền và tài sản máy đọc (`video-kit/assets/<kit>/kit.json`) nằm ở file kit. Bảng này chỉ ghi kit mở khuôn, thư viện, engine nào.

| Kit | Mở khuôn | Thư viện mở | Engine |
|---|---|---|---|
| `video-story-telling` | `video-kit/assets/video-story-telling/brief.md`, `video-kit/assets/video-story-telling/storyboard.md`, `video-kit/assets/video-story-telling/audio.md` | `video-library/references/cinematic-storytelling.md` | `hyperframes` |
| `animated-film` | `video-routing/assets/storyboard.md`, `video-routing/assets/brief.md` | `video-library/references/film-styles.md`, `video-library/assets/film-styles/style-index.json`, `video-library/references/hyperframes-port.md` | `hyperframes` |
| `tech-3d` | `video-kit/assets/tech-3d/storyboard.md`, `video-routing/assets/brief.md` | `video-routing/references/creative-modes.md`, `video-library/references/hyperframes-port.md` | `hyperframes` |
| `doodle` | `video-kit/assets/doodle/brief.md`, `video-kit/assets/doodle/storyboard.md` | `video-kit/assets/doodle/imagegen/README.md` | `hyperframes` |
| `lyric` | `music-to-video/assets/storyboard-still.md`, `music-to-video/references/lyric-workflow.md` | `video-library/references/lyric-video-effects.md`, `video-library/references/photo-ambient-effects.md` | `music-to-video` |
| `news` | `video-routing/assets/storyboard.md`, `video-routing/assets/brief.md` | `video-routing/references/news-image-search.md`, `video-library/references/topstory-image-right.md` | `video-studio render` |
| `real-estate` | `video-kit/references/real-estate/location/storyboard-template.md`, `video-kit/references/real-estate/location/research-brief.md` | `video-kit/references/real-estate/short-map/effect-library.md`, `video-library/references/library-map.md` | `hyperframes` |
| `vlog` | `video-kit/assets/vlog/storyboard.md`, `video-kit/assets/vlog/brief.md` | `video-library/assets/vlog-catalog/pattern-index.md`, `video-library/assets/vlog-catalog/library-contract.md` | `hyperframes`, `video-edit` |
| `zoom-presentation` | `video-kit/assets/zoom-presentation/brief.md`, `video-kit/assets/zoom-presentation/storyboard.md`, `video-kit/assets/zoom-presentation/codex-production-prompt.md` | `video-kit/assets/zoom-presentation/asset-and-motion.md` | `hyperframes` |
