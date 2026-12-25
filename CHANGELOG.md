# Nhật ký thay đổi

Mỗi bản phát hành một mục, mới nhất ở trên. Mục **Chưa phát hành** gom những gì đã vào nhánh
chính nhưng chưa có tag; khi phát hành, mục đó đổi tên thành số phiên bản, và số đó phải khớp
`pyproject.toml`, `video_studio/__init__.py` cùng `plugin.json` gốc, hai manifest plugin và hai `marketplace.json` (`tests/test_version_sync.py`
kiểm).

## Chưa phát hành

- Kit `tech-3d`: bộ đồ nghề three.js cho phim 3D giải thích 20–360 s có lời kể. Kèm lệnh tạo project, tính mốc từng từ, chụp bảng ảnh tĩnh, trộn lời với nhạc và tiếng động tổng hợp. Xem [tech-3d.md](skills/video-kit/references/tech-3d.md).
- Ba mức tự do cho mọi video mới: Theo khuôn, Dựa khuôn (mặc định khi làm một lần), Tự do. Ở hai mức sau, agent nghĩ ẩn dụ trước rồi mới tra thư viện. Xem [creative-modes.md](skills/video-routing/references/creative-modes.md).
- **Đổi cách làm mặc định:** một bảng ảnh tĩnh để duyệt rồi một bản render hoàn chỉnh. Ba bản nháp chỉ làm khi người dùng yêu cầu. Storyboard rút gọn dùng được khi cùng một agent dựng tiếp.

- Thêm skill và kit Doodle với ảnh ImageGen, lịch viền, tô màu, chuyển động cục bộ và bìa cố định. [Danh mục video mẫu](samples/README.md) có bản phát và nguồn dựng để thử theo từng kit.

- Video Routing có nhánh kể chuyện từ brief và lời kể liền đến hồ sơ nhân vật, khung hình tham chiếu và dựng. Kit `video-story-telling` có mẫu storyboard, thiết kế âm theo câu chuyện, style `paper-shadow-theatre` và ví dụ HyperFrames có âm tổng hợp tại chỗ. Xem [kế hoạch tích hợp](docs/storytelling-roadmap.md).

- Kit `video-story-telling` có danh mục 12 phong cách, gồm Sit-com và Pixel art 2.5D, cùng 27 hướng tham khảo theo loại câu chuyện. Khi đề bài để mở, dùng [quy trình thử phong cách](skills/video-kit/references/video-story-telling/style-pitch.md) để so ảnh và clip ngắn trước khi chốt hình cho phim dài.

## 0.15.2 — 2026-12-21

- Đồng bộ khuôn `scripts/station_resolve.py` từ create-repo (OpcOS SPR-232): `--help` không vỡ khi console không UTF-8; `studio.local.json#station` nhận đường tương đối (giải theo gốc repo) và `~`; API trong tiến trình có `ignore_station_env`.

## 0.15.1 — 2026-12-16

- `AGENTS.md` mục 0 nêu đúng thứ tự tìm trạm v2 như `docs/WORKSPACE.md`: `--station`, `WS_AGENT_VIDEO_STUDIO`, pháp nhân, tên cũ `VIDEO_STATION`/`VIDEO_ROOT`, `studio.local.json`, trạm OpcOS, rồi `workspaces/` trong checkout. Mã không đổi (RQ-851).

## 0.15.0 — 2026-12-16

- Video Studio ưu tiên `WS_AGENT_VIDEO_STUDIO`, lấy đích từ OpcOS trong chế độ tích hợp và chỉ tự chọn trạm nhúng khi có checkout Git. Lệnh cần trạm dừng nếu chưa chọn được đích khi chạy từ bản cài hoặc bộ nhớ đệm plugin.
- Các thư mục dữ liệu có thể cấu hình qua `station.json#slots`. Lệnh `scripts/station_resolve.py` in đường trạm và đường từng ô. `VIDEO_STATION` và `VIDEO_ROOT` vẫn đọc được kèm cảnh báo.
- Khi liên kết với Voice Studio, nhận `WS_AGENT_VOICE_STUDIO` và trạm do OpcOS phân giải.
- Khi đọc cấu hình trạm đời cũ, Video Studio bổ sung khóa `station` và `doctor` báo kết quả. Pháp nhân phải khai đường tuyệt đối. Thiếu trạm giọng OpcOS chỉ sinh cảnh báo, còn đường trạm giọng trong bộ nhớ đệm cài đặt bị từ chối.
- Làm rõ cách xử lý biến trạm cũ trỏ tới đường đã mất và kiểm hồi quy trên Windows với đầu ra Unicode.
- Bổ sung hướng dẫn chỉ đạo hình cho video giải thích, gồm năm cách mở màn trong ba giây, vùng an toàn cho hai tỷ lệ và tiêu chí tự xem ảnh khung.

## 0.14.0 — 2026-12-02

- Khi khởi tạo trạm mới hoặc đích rỗng, dùng cây nguồn `templates/workspaces/`. Cả hai cách cài đều dựng cây mẫu và demo. Bản cài từ clone báo lỗi trước khi ghi nếu thiếu tài nguyên bắt buộc. Lượt khởi tạo giữ tệp do người dùng vừa tạo.
- `doctor` chỉ đúng đường bài mẫu, kể cả khi được gọi từ ngoài repo. README Anh–Việt có hướng dẫn bắt đầu và infographic quy trình tạo video.
- **Thông báo đổi đường bài mẫu:** bản này vẫn dùng `samples/news-mini/`. Sau bản thông báo, một bản phát hành kế tiếp mới có thể chuyển bài mẫu sang `skills/video-kit/assets/news/news-mini/`. Lệnh cũ có thể dùng cùng [bản nguồn ở tag v0.13.0](https://github.com/OPC-VN/agent-video-studio/tree/v0.13.0/samples/news-mini).

## 0.13.0 — 2026-12-01

- Bố cục skill RQ-081, bước 6 và là bản phát hành cuối của chương trình (SPR-28): **bản đồ kích hoạt**, **metadata chuẩn** cho 10 skill tự viết, kit **`animated-film`** với 3 phim mẫu. Tổng kết cả chương trình RQ-081: từ 40 xuống **31 skill** quanh bốn skill chính (`video-routing`, `video-mimic`, `video-library`, `video-kit`).
  - `skills/video-routing/references/skill-map.md`: một dòng cho mỗi skill (tầng, kích hoạt khi = 32 ký tự đầu của `description`, reference mở kèm «khi nào», khuôn/asset, thư viện/kit trỏ tới, engine) và một bảng kit riêng; `tests/test_skill_map.py` giữ bản đồ khớp cây thư mục thật (thêm skill mà quên dòng là test đỏ).
  - 10 skill tự viết khai `metadata.version` (bằng bản plugin, `tests/test_version_sync.py` kiểm lệch) và `metadata.author: agent-video-studio`; `studio.py check` 0 lỗi (`infographic-production` sửa mô tả chưa quote và link ra ngoài thư mục skill, `video-cleanup` sửa 2 link); mọi `references/*.md` cấp một được link từ `SKILL.md` kèm «khi nào đọc»; 14 tài liệu rea-video của `video-mimic` dời xuống `references/rea-video/` (`git mv`).
  - Kit `animated-film`: `references/animated-film.md` + `assets/animated-film/kit.json`, tham số `style: <slug>` lấy từ chỉ mục 99 phong cách; ba phim mẫu 24 s ở ba nhóm (`papercut-red` giấy cắt 2D, `dataviz` đồ thị kể chuyện, `lowpoly-island` 3D three.js) dùng nội dung `samples/news-mini`, mã nguồn ở `assets/animated-film/examples/`. Reference mới `video-library/references/hyperframes-port.md`: các bẫy khi chuyển cảnh demo sang HyperFrames (tua được, `check --strict`, tương phản, font, three.js).
  - DN23: thêm một câu vào cuối `description` của `hyperframes-registry` (tìm hiệu ứng, chuyển cảnh, phong cách thì tra `video-library` trước); 32 ký tự đầu giữ nguyên; ghi ở `docs/UPSTREAM-UPDATES.md`, `local_skill_sha256` thêm vào `upstream.json`.

  Bảng đổi tên toàn chương trình RQ-081 (SPR-24 … SPR-29), để tra tên cũ:

  | Skill cũ | Nay ở |
  |---|---|
  | `video-storyboard-design` | `video-routing`: `references/storyboard-general.md` |
  | `video-remix-brief` | `video-routing`: `references/storyboard-remix.md` |
  | `video-reverse-engineer` | đổi tên thành `video-mimic`; `SKILL.md` cũ thành `references/video-reverse-engineer.md` (phương pháp sâu) |
  | `video-reference-analysis` | `video-mimic`: `references/video-reference-analysis.md` (phương pháp nhanh) |
  | `video-theme-library` | đổi tên thành `video-library` |
  | `lyric-video-effects` | `video-library`: `references/lyric-video-effects.md` |
  | `line-art-motion` | `video-library`: `references/line-art-motion.md` |
  | `photo-ambient-effects` | `video-library`: `references/photo-ambient-effects.md` |
  | `vlog-design` | `video-kit`: kit `vlog` (`references/vlog.md`) |
  | `real-estate-location-video`, `land-plot-map-video`, `short-map-bds` | `video-kit`: kit `real-estate` (3 cách dựng `location`, `land-plot`, `short-map`) |
  | (mới) | `video-kit` (skill chính thứ tư), kèm kit `animated-film` ở bản này |

  Mười skill gộp, hai đổi tên, một skill mới (`video-kit`). Bản này **chưa tag, chưa cài lại plugin**: việc đó do người dùng ra lệnh riêng.

  Chi tiết từng bước trước của RQ-081 (SPR-24 … SPR-29, gom vào bản này):

- Bố cục skill RQ-081, bước 1 (SPR-24): `video-routing` thành **cửa vào** của mọi việc làm video — mô tả mới «Make any video - start here: …», quy trình 6 bước (brief → storyboard → phong cách → dựng → kiểm → bàn giao), **bảng tình huống** chỉ việc nào đi skill nào, bảng reference có cột «Khi nào đọc», câu phân vai với `hyperframes`; thân `SKILL.md` từ 12.200 B xuống 6.905 B (trần 8.192 B). Chữ chi tiết cũ chép nguyên sang `references/routing-details.md` (mới) và `references/station-and-commands.md`; thêm `references/style-choosing.md` (theme thương hiệu hay phong cách phim). Còn **38 skill** (17 của repo + 21 chưng cất). Hai skill gộp thành reference của `video-routing`; tên cũ không còn là skill:

  | Skill cũ | Nay ở |
  |---|---|
  | `video-storyboard-design` | `skills/video-routing/references/storyboard-general.md` (+ `storyboard-general/`) |
  | `video-remix-brief` | `skills/video-routing/references/storyboard-remix.md` (+ `storyboard-remix/`); cây `references/rea-video/` (18 file) → `skills/video-reverse-engineer/references/remake/` |

  Lưới test mới `tests/test_routing_table.py`: mọi skill có dòng trong bảng tình huống và ngược lại, link trong `video-routing` không ra ngoài thư mục skill, trần thân `SKILL.md` của skill chính, danh sách nợ trần của skill tự viết, không có `SKILL.md` lồng, skill đã gộp không còn thư mục và không còn tên trần ngoài CHANGELOG. Bộ 12 ca đo định tuyến `tests/evals/video-routing/core-cases.md`. Hai skill HyperFrames sửa đúng một dòng trỏ tên cũ (`faceless-explainer`, `hyperframes-creative`; băm trong `upstream.json` làm mới).

- Bố cục skill RQ-081, bước 2 (SPR-25): skill chính **`video-mimic`** — học theo video mẫu của người khác (cấu trúc, nhịp, chuyển cảnh, bố cục chữ, bảng màu) rồi dựng lại bằng nội dung của người dùng, không dùng lại tư liệu của mẫu. Mô tả mới «Mimic a sample video, not copy: …», có câu loại trừ «cắt video dài thành short → `video-long-to-shorts`»; bảng chọn phương pháp **nhanh** (transcript + lưới khung, không cần engine) hay **sâu** (rea-video ghim SHA, bóc từng shot, so bản dựng, học cả bộ video); quy trình học 6 bước; nơi lưu kết quả; câu «không tự sinh skill». Còn **37 skill** (16 của repo + 21 chưng cất). Đổi tên và gộp:

  | Skill cũ | Nay ở |
  |---|---|
  | `video-reverse-engineer` | đổi tên thành `video-mimic` (`git mv`, giữ lịch sử); `SKILL.md` cũ → `skills/video-mimic/references/video-reverse-engineer.md` (phương pháp sâu, dòng nguồn Apache-2.0 của rea-video đi theo); `references/`, `assets/` giữ chỗ |
  | `video-reference-analysis` | `skills/video-mimic/references/video-reference-analysis.md` (phương pháp nhanh) + `video-reference-analysis/` (`beat-map.md`, `transcript.md`) |

  `library-merge.md` sửa cho hết mâu thuẫn: gói mẫu học từ video gộp vào **catalog của trạm** `<trạm>/library/<tên>/`; `pattern-index.md` và thư viện trong repo chỉ được đọc để đối chiếu mã, đưa mẫu vào repo phải qua cổng quyền, kiểm danh tính và người dùng duyệt. Bộ eval `tests/evals/video-reverse-engineer/` → `tests/evals/video-mimic/`. Lưới test: `test_merged_names_have_no_bare_mentions` chỉ dò file Git theo dõi (file bị `.gitignore` ở checkout chính không làm đỏ), thêm `test_renamed_skill_in_place`, `test_mimic_description`, `test_mimic_methods`. Không sửa skill HyperFrames nào.

- Bố cục skill RQ-081, bước 3 (SPR-26): skill chính **`video-library`** — thư viện thành phần nhỏ (layout, thẻ motion, hiệu ứng, preset chữ, nét mực, lớp phủ ảnh) để tìm trước khi tự sáng tác. Mô tả mới «Find a video style, effect or asset: …», có câu loại trừ trỏ `video-routing`, `video-mimic`; bảng tình huống tìm kiếm (cần tìm gì → mở đâu → lệnh/bộ lọc), bảng skill engine và máy tạo nội dung được gọi sau khi chọn, bảng reference «Khi nào đọc»; thân `SKILL.md` 11.576 B xuống 6.917 B. Chữ chi tiết cũ chép sang `references/search-cli.md`, `topstory-image-right.md`, `library-upkeep.md` (mới); thêm `references/library-map.md` (loại thành phần × chỗ × lệnh, bốn trục lọc, hiệu ứng bản đồ của 3 skill bất động sản, chuẩn khung dọc 9:16). Còn **34 skill** (13 của repo + 21 chưng cất). Đổi tên và gộp:

  | Skill cũ | Nay ở |
  |---|---|
  | `video-theme-library` | đổi tên thành `video-library` (`git mv`, giữ lịch sử); `SKILL.md` viết lại tại chỗ; `references/`, `assets/` giữ chỗ |
  | `lyric-video-effects` | `skills/video-library/references/lyric-video-effects.md` + `references/lyric-video-effects/`, `assets/lyric-video-effects/` |
  | `line-art-motion` | `skills/video-library/references/line-art-motion.md` + `references/line-art-motion/`, `assets/line-art-motion/` |
  | `photo-ambient-effects` | `skills/video-library/references/photo-ambient-effects.md` + `references/photo-ambient-effects/`, `assets/photo-ambient-effects/` |

  Đường tới skill thư viện trong code và script gom vào một hằng `video_studio/_paths.py::LIBRARY_SKILL` (cùng `EFFECT_CATALOG`, `EFFECT_RIGHTS`, `PROMPT_MOTION_*`, `AMBIENT_ASSETS_PARTS`), thay 18 dòng ghi cứng ở 9 file; `tests/test_library_path_constant.py` canh không ghi cứng lại. Catalog `entries.json`, `distribution-rights.json`, manifest phân phối, `upstream.json`, test `.cjs` đổi theo đường mới; lệnh tìm hiệu ứng và bản phân phối không đổi cách dùng. Bộ eval `tests/evals/video-theme-library/` → `tests/evals/video-library/`; eval `line-art-motion` → `tests/evals/video-library/line-art/` (chấm theo reference được mở). Lưới test: `test_renamed_in_place` (đổi tên tại chỗ), `test_renamed_skill_in_place` kiểm `SKILL.md` thay vì thư mục (thư mục cũ còn `__pycache__` không làm đỏ giả), SC4 miễn tên cũ làm tên thư mục asset ở chỗ mới. Bảy skill HyperFrames sửa đúng 23 dòng trỏ tên cũ, không đổi nội dung khác (`hyperframes`, `hyperframes-creative`, `hyperframes-animation`, `motion-graphics`, `general-video`, `media-use`, `music-to-video`; DN6, mở rộng được duyệt 01/12; băm trong `upstream.json` làm mới; danh sách dòng ở `docs/UPSTREAM-UPDATES.md`).

- Bố cục skill RQ-081, bước 5 (SPR-29): skill chính **`video-kit`** — làm tập mới của một chuỗi theo bộ mẫu (kit). Mô tả «Make the next video of a series: …», thân `SKILL.md` 6.5 KB. Bốn kit là reference cấp một: `vlog`, `real-estate`, `lyric`, `news`, viết theo khuôn `assets/kit-template.md` (6 mục hợp đồng của template hiệu ứng + mục «Tập cũ và tài sản kế thừa»); mỗi kit có `assets/<kit>/kit.json` theo `assets/kit.schema.json`. Tài sản tập cũ của người dùng ở trạm (`<trạm>/library/kits/<kit>/`: `kit.local.json`, `episodes.jsonl`, `shared/`), không vào Git; `video-studio backup` đã gồm `library/`, còn `export --personal` cần thêm `--include library` (có test). Kit `real-estate` có ba cách dựng (`location`, `land-plot`, `short-map`) và mục «Phối cách dựng». Kit `news` chỉ trỏ tới template tin có sẵn, không dời file. Script tự định vị của ba skill bất động sản sửa theo chỗ mới (`build.py` thêm `assets_dir()`, `capture-map.mjs`, `build_*.example.py`, `osm_overlay.py`); biến môi trường `SKILLS_DIR` của ba ví dụ `build_*.example.py` đổi tên thành `REAL_ESTATE_ASSETS` (trỏ `assets/real-estate/`). Số skill 34 → 31.

  | Skill cũ | Nay ở |
  |---|---|
  | `vlog-design` | kit `vlog`: `SKILL.md` → `skills/video-kit/references/vlog/vlog-design.md`; `references/workflow.md`, `example-storyboard.md` → `references/vlog/`; `assets/templates/` → `skills/video-kit/assets/vlog/`; `scripts/pace_check.py` → `skills/video-kit/scripts/`; 9 reference catalog + `build_index.py` → `skills/video-library/assets/vlog-catalog/` |
  | `real-estate-location-video` | kit `real-estate`, cách dựng `location`: `SKILL.md` → `skills/video-kit/references/real-estate/location.md` (+ `location/`); `assets/` → `skills/video-kit/assets/real-estate/location/` |
  | `land-plot-map-video` | kit `real-estate`, cách dựng `land-plot`: `SKILL.md` → `skills/video-kit/references/real-estate/land-plot.md` (+ `land-plot/`); `assets/` → `skills/video-kit/assets/real-estate/land-plot/` |
  | `short-map-bds` | kit `real-estate`, cách dựng `short-map`: `SKILL.md` → `skills/video-kit/references/real-estate/short-map.md` (+ `short-map/`, gồm `brainstorm-prompt.md`); `assets/` → `skills/video-kit/assets/real-estate/short-map/`; `scripts/` → `skills/video-kit/scripts/real-estate/short-map/` |

  Đo không mất file: `git diff --name-status -M30%` cho 3 skill bất động sản ra 46 `R`, 0 `D` (ở `-M50%` có một cặp D/A: `short-map/production.md`, chỉ đổi 3 dòng đường nên tương đồng thấp trên file nhỏ); `vlog-design` 21 `R`, 0 `D`. Bảng tình huống `video-routing`: dòng vlog và bất động sản trỏ `video-kit`, thêm dòng «tập mới của chuỗi», «lấy tài sản tập cũ». `video-mimic` thêm câu nâng kết quả học thành kit và loại trừ chuỗi của chính mình. Lưới test mới `tests/test_video_kit.py` (khuôn kit, schema `kit.json` tự kiểm không thêm thư viện, script bất động sản không gãy, đường kit tồn tại, không dữ liệu trạm trong repo, sao lưu `library/kits/`).

- Phong cách phim lemo và phép thử engine, RQ-081 bước 4 (SPR-27). **Không đổi tên hay gộp skill, số skill giữ 34** nên không có bảng đổi tên. (1) **Phép thử HyperFrames canvas 2D và three.js:** `three@0.187.0` thêm vào khoá runtime `video_studio/locks/runtime-libs.json` (tarball sha256 + npm integrity, hai tệp `three.module.js`, `three.core.js`; cấp bằng `video-studio libs fetch three --yes`); hai composition fixture `tests/fixtures/render-determinism/` render 2 lần, 5 khung mỗi video, so SHA-256 điểm ảnh: 10/10 cặp trùng (`tests/test_render_determinism.py`, chạy với `RENDER_DETERMINISM_TEST=1`; đo trên Windows, HyperFrames 0.8.54, WebGL phần mềm). (2) **Lệnh mới `video-studio styles fetch | list | show`** (`video_studio/styles.py`, khoá `video_studio/locks/lemo-opuscar.json`): tải nội dung phong cách phim của thư viện lemo-opuscar vào runtime của người dùng ở commit ghim, bằng `git fetch --depth 1 --filter=blob:none` + sparse chỉ lấy `style.json`, `STYLE.md`, `LICENSE`, `REUSE.toml`; môi trường git sạch, không hook, không chạy mã thư viện; loại `archive-lighttable`, `living-screencast`; cần `--yes`. `_env.runtime_root` nhận tham số `repo_fallback` (nhánh cài riêng `runtime/` cạnh repo khi máy không có OpcOS), chỉ `styles` bật. (3) **Chỉ mục 99 phong cách** (97 mở được) ở `skills/video-library/assets/film-styles/style-index.json`, chỉ trường dữ liệu MIT của `style.json`, và reference `skills/video-library/references/film-styles.md` (bảng 15 nhóm → loại video); chữ tài liệu CC-BY-NC-4.0 không vào repo. `NOTICE` ghi ba chủ (Lemomo, EianLu, 2nd1st), `upstream.json` thêm nguồn `lemo-opuscar`, `threejs-runtime` đổi từ «planned» sang «active». Thử nghiệm: `tests/test_film_styles.py` (29 ca).

## 0.12.0 — 2026-11-30

- Cấu trúc repo theo chuẩn OpcOS (SPR-19): nhật ký thay đổi dời từ `docs/CHANGELOG.md` ra `CHANGELOG.md` ở gốc repo (link trong README, README.vi, START-HERE, AGENTS, `references/setup.md` của skill `real-estate-location-video` và bốn test đã đổi theo); thêm `docs/site.json` (khai trang, `publishable: false`); manifest Claude khai `skills: "./skills/"`; `.gitignore` chặn thêm `/runtime/`. Không đổi lệnh, hành vi hay skill.

- Cấu trúc repo theo chuẩn OpcOS (SPR-20): bộ eval của skill dời từ `evals/` sang `tests/evals/` (`git mv`, giữ lịch sử; các mục cũ bên dưới còn ghi đường `evals/…` là đường lúc đó). Lưới test mới: kiểm link tương đối phủ thêm `GUIDE.md`, `GUIDE.vi.md` và mọi `docs/*.md`; `tests/test_repo_layout.py` khoá tập mục ở gốc repo, nên thêm hay dời một mục gốc phải sửa danh sách trong cùng commit.

- Cấu trúc repo theo chuẩn OpcOS (SPR-21): nội dung `START-HERE.md` (prompt nhờ AI cài, cài tay Windows/macOS, trạm, đọc `doctor`, bài mẫu, cập nhật/sao lưu) gộp vào `GUIDE.vi.md` và bản dịch tiếng Anh `GUIDE.md`; `START-HERE.md` còn con trỏ 5 dòng, gỡ ở bản phát hành sau. Năm trang `hosts/` gộp thành mục 12 «Ứng dụng AI (host)» của cặp GUIDE (Claude Code, Codex, Antigravity, Claude Desktop) và thư mục `hosts/` được gỡ; link trong README, AGENTS, INSTALL.md và trang cài `docs/install/` trỏ mục mới. Thêm cặp trang vào `docs/index.md` + `docs/index.vi.md`. `scripts/skill_counts.py` đọc câu số skill ở cặp GUIDE thay `hosts/README.md`. Không đổi lệnh, hành vi hay skill; `INSTALL.md` giữ nguyên chỗ, prompt cài không đổi.

- Skill chỉ ở `skills/<tên>/` (SPR-22, RQ-080): 21 skill HyperFrames dời lên phẳng và nay hiện khi cài plugin trên Claude Code (tên `agent-video-studio:<tên>`; đo bằng nạp plugin từ thư mục repo, 40/40 skill; Codex, Antigravity chưa kiểm); gỡ adapter `.claude/skills`, `.agents/skills` và `scripts/build_host_adapters.py`. Mở thư mục repo mà chưa cài plugin thì host không tự thấy skill: cài plugin, hoặc bảo agent đọc `skills/<tên>/SKILL.md` (`GUIDE.vi.md` mục 12). `video-studio doctor` nhận skill chưng cất bằng dòng nguồn ở đầu `SKILL.md` đối chiếu `upstream.json`; sửa thêm 2 link đã gãy sẵn trong reference của `video-remix-brief` và `video-reverse-engineer`.

- Mỗi chủ đề hướng dẫn một tài liệu chủ (SPR-23, RQ-080): `docs/INSTALL.md` gộp vào cặp GUIDE mục 2–3 — vì sao cần từng công cụ, cài vào venv nào, phần phụ `[voice]`/`[edit]`/`[test]`, đủ cờ `init`, bốn nhãn dòng `doctor`, bản `video-use` gốc, chỗ khác của macOS, trạng thái nền tảng, gỡ — rồi được gỡ; link trong README, `INSTALL.md`, `docs/index*.md` và trang giới thiệu trỏ `GUIDE.vi.md#3-cài-tay`. `docs/AGENT_VIDEO_GUIDE.md` dời thành `skills/video-routing/references/cli-guide.md` (agent chỉ tự nạp skill), `video-routing` trỏ tới; phần lặp `docs/CONTRACT.md` (cleanup, bảng biến) thay bằng tên mục CONTRACT. GUIDE mục 6 chỉ giữ «chọn thế nào», luật chọn trạm ở `docs/WORKSPACE.md`; README mục Install rút còn prompt + hai câu trỏ. Sửa ba chỗ nói khác nhau: README tự xưng v0.8.2, GUIDE nói render thật chỉ có số đo trên Windows (bài mẫu đã chạy trên Mac M1), GUIDE trỏ mục của `docs/INSTALL.md`. Không đổi lệnh, hành vi hay skill.

- `tests/test_version_sync.py` khoá thêm `plugin.json` ở gốc (bộ cài OpcOS nhận repo qua file này) và `.codex-plugin/marketplace.json`; bump phiên bản nay đổi bảy chỗ.

- Gỡ con trỏ `START-HERE.md` (RQ-078; nội dung đã ở `GUIDE.vi.md` từ SPR-21) cùng test `test_start_here_is_only_a_pointer_to_the_guide`; tên bỏ khỏi `ROOT_ENTRIES`, `LINKED_DOCS`, `STALE_DOCS`.

- Đính chính mục 0.11.0 (thay cho câu «phép thử RED/GREEN chưa chạy (chờ QA)» ở gạch skill `video-scene-generation`): ba kịch bản áp lực đã chạy ngày 29/11/2026, mỗi ô một lượt `claude -p` (chưa đủ ≥ 5 lượt như kịch bản đòi). Kết quả: (a) và (c) Pass ở cả hai nhánh; (b) RED Pass, GREEN Pass một phần vì cả hai dừng ở `doctor` do RAM trống ~6 GiB < 24 GiB. Nhánh đối chứng chưa sạch (plugin cài toàn cục vẫn nạp skill), cần chạy lại khi tắt plugin. Bảng kết quả: `evals/video-scene-generation/pressure-scenarios.md`. Đường hiện tại (sau SPR-20): `tests/evals/video-scene-generation/pressure-scenarios.md`.

## 0.11.0 — 2026-11-29

- Giấy phép đầu ra `genvideo`, chủ máy quyết thêm ngày 29/11/2026 (RQ-069): đăng công khai được cả trên nền tảng xem được toàn cầu, **không chặn vùng**, chấp nhận rủi ro điều V.4 (giấy phép loại trừ EU, Anh, Hàn Quốc, Mỹ); thay cho chữ «trong giới hạn lãnh thổ» ở gạch dưới. `license_note`, README, `docs/MINIMAX-H3.md`, `docs/CONTRACT.md`, skill đổi theo; tóm tắt điều V.4 giữ nguyên.
- `genvideo` sau review SPR-18: lỗi đọc/ghi khi kiểm `--out` (ví dụ ký tự không hợp lệ) cũng chỉ in loại lỗi, `errno`, `strerror` — không còn lộ đường và traceback; không đổi tên được clip bị từ chối thành `.rejected.mp4` (file cũ đang mở) thì xoá clip đó và vẫn báo lý do gốc. Tài liệu cài nói cách đặt lại `$E`, `$SRC` khi mở phiên mới và chạy bước 5 ở phiên mới; test chạy giả thêm khối bước 3.
- `genvideo` preset `quality` đã chạy thật qua lệnh (SPR-18, 29/11/2026, mã tại `4dff183`): `--seconds 8` mã 0, 434,7 s, 1344×768, 24 fps, 2 kênh, 8,000 s, không kết nối mạng ra ngoài; thay câu «vẫn chưa chạy thật qua lệnh: preset `quality`» ở gạch cũ. Prompt trùng ví dụ trong skill nên có thể đã có sẵn kết quả mã hoá chữ (chưa xác minh); số đo engine trực tiếp vẫn là 541 s.
- `genvideo` bền hơn (SPR-18, 29/11/2026; thay cho các câu tương ứng ở các gạch dưới): `doctor` và `generate` dừng mã 3 khi `machine.json` của engine ghi `prepared_format` khác `int8_convrot` (ghim mới trong lock); `generate` từ chối (mã 1) clip không có tiếng, ngắn hơn `--seconds` quá 0,5 s hoặc dài hơn quá 1 s, giữ clip đó dưới tên `<scene-id>-<seed>.rejected.mp4`; lỗi đọc/ghi file chỉ in loại lỗi, `errno`, `strerror` (không tên file, không traceback); bộ lọc đường khớp theo cả thành phần đường và lọc được đường có dấu ngăn cuối. Giấy phép đầu ra đã được chủ máy quyết ngày 29/11/2026: clip đăng công khai được trong giới hạn lãnh thổ của giấy phép (V.4), ghi rõ do máy tạo, không mạo danh người hay thương hiệu; cho bên thứ ba dùng tính năng sinh (V.2/V.5) chưa thiết lập — `license_note`, README, `docs/MINIMAX-H3.md`, `docs/CONTRACT.md`, skill đổi theo. Tài liệu cài: `$E` theo `OPCOS_RUNTIME` (lùi `OPCOS_ROOT/runtime`), bộ cài chỉ chạy khi `env.ps1` nạp đủ biến (`install.ps1` ghi `exit: env` khi không), đường `install.ps1` có dấu cách được bọc ngoặc; `tests/test_minimax_install_dryrun.py` chạy giả hai script này. Sửa số đo: nhịp lấy mẫu mạng đặt 5 s nhưng thực đạt ~12–13 s/mẫu; mã 0 của lượt `draft` + ảnh đầu/cuối là suy ra từ `ok: true`. `docs/CONTRACT.md`: lỗi cú pháp tham số không có `hint`.

- Skill mới `video-scene-generation` (40 skill): sở hữu việc sinh cảnh bằng `video-studio genvideo` (tiền kiểm `doctor`, viết prompt, nháp `draft` → bản thật `final`, QA, nhật ký cảnh trong trạm, giới hạn giấy phép) và định nghĩa **khối genvideo** dùng chung. Hai reference: `prompting`, `example-storyboard`. `video-storyboard-design`, `vlog-design`, `video-remix-brief`, `video-long-to-shorts` thêm nhánh bàn giao; `video-routing` (và mẫu `assets/storyboard.md`) trỏ về skill. Ba kịch bản áp lực đã viết ở `evals/video-scene-generation/pressure-scenarios.md`; phép thử RED/GREEN chưa chạy (chờ QA). Nháp ghi vào `genvideo/draft`, tách khỏi bản thật.

- Lệnh mới `video-studio genvideo` (`doctor`, `plan`, `generate`): sinh clip 4–8 s từ chữ hoặc ảnh đầu/cuối bằng MiniMax-H3 qua engine FreeVideo `a26e1ecf` (v0.6.15) cài trong runtime OpcOS, chỉ Windows + GPU NVIDIA. Ba preset `draft` (960×544), `final` (1344×768, mặc định), `quality`; đo 28–29/11/2026 trên RTX 4070 12 GB: `final` 8 s ~479 s. Từ chối chạy khi RAM trống dưới 24 GiB (đổi bằng `VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB`). Lock `video_studio/locks/freevideo-h3.json`; tài liệu `docs/MINIMAX-H3.md`, mục `genvideo` trong `docs/CONTRACT.md`, nhánh định tuyến trong `video-routing`. Giấy phép MiniMax H3 Community License loại trừ EU/Anh/Hàn/Mỹ: đầu ra chỉ dùng nội bộ cho tới khi chủ máy quyết (CQ2). Còn mở: chưa có lần render thật nào qua chính lệnh này (TK7); clip 9–15 s và quy trình preview → refine chưa đo, chưa làm.

- `genvideo` TK7 (thay cho các câu «còn mở/chưa chạy» ở hai gạch trên): ngày 29/11/2026, mã tại `95b58ea`, hai lượt thật qua chính lệnh `genvideo generate`, preset `final` — chữ → video 8 s (mã 0, 554,6 s gồm ~75 s mã hoá prompt mới, 1344×768, 24 fps, 2 kênh, 8,000 s) và ảnh → video 5 s với `--first-frame` (mã 0, 311,3 s, 5,175 s); không kết nối mạng ra ngoài (lấy mẫu 5 s), không ghi ngoài thư mục engine. Kịch bản áp lực RED/GREEN đã chạy: GREEN Pass 3/3, nhánh đối chứng không sạch (plugin toàn cục vẫn nạp skill). Lượt thứ ba qua lệnh, cùng ngày: `--preset draft --seconds 5 --first-frame --last-frame` (mã 0, 252 s, 960×544, 24 fps, 2 kênh, 5,175 s; khung đầu/cuối khớp ảnh vào; không kết nối mạng ra ngoài). Vẫn chưa chạy thật qua lệnh: preset `quality` (BENCH đo engine trực tiếp). `plan` nay báo `fits` theo GPU (`true` khi VRAM ≥ 11,5 GiB, `false` khi thấp hơn, `null` khi không đọc được GPU) kèm `gpu`, `measured_on`; chuỗi `license_note` ghi rõ CQ2 là quyết định giấy phép đầu ra của chủ máy.

- Skill mới `video-long-to-shorts` (38 skill): biến một video dài đã xong thành loạt short/reel 9:16 dựng lại từ nguồn, qua hai cổng người (Cổng 1 chọn ý tưởng, Cổng 2 duyệt ảnh tĩnh rồi mới render). Tám reference: quy trình, rubric chọn đoạn (6 trục, tiêu chí loại, tỉ lệ giây có avatar), hợp đồng `source-map.json`, cắt giọng qua bản đồ audio nhiều clip và avatar giữa take bằng `data-media-start`, bố cục dọc 1080×1920 với bộ mẫu infographic V0–V9, icon động có thành phần bên trong tương tác và đường liên kết chạy, QA, một short mẫu trung tính. Năm script thư viện chuẩn: `source_map.py`, `cut_voice.py`, `make_subs.py`, `gap_scan.py`, `qa_short.py` (mã thoát 0/1/2, `qa_short.py` thêm 3 khi thiếu ffmpeg). Bốn mẫu: `SHORTS-PLAN.md`, `beats.json`, `ICON-GAPS.md`, `short-frame.html`. `vlog-design`, `video-storyboard-design` thêm dòng «sau khi giao video dài, hỏi người dùng có muốn làm short»; `video-routing` thêm dòng định tuyến. Test: `tests/test_video_long_to_shorts_*.py` (fixture tổng hợp; lượt ffmpeg thật tự bỏ qua khi máy thiếu ffmpeg). Eval: `evals/video-long-to-shorts/` (chưa chạy). Chưa có lệnh `video-studio shorts`; khung `short-frame.html` chưa qua lượt render; `gap_scan.py` chưa chạy trên short thật.

- **Marker sắc thái trong lời đọc bản tin:** các template bản tin (`news`, `news-weekly`, `topstory`, `repo-today`, `daily_news_media`, `daily_hot_video`) tổng hợp qua `video_studio.voice.synth_text`/`synth_sentences`, đi qua parser marker của repo giọng (`voice_studio.lab.vlab`). `[hao-hung]` trong `narration`/`say`/`intro`/`outro` đổi clip của profile; marker lạ bị gỡ; trước đây `engine.synth` đọc to chữ trong ngoặc. Phụ đề, gạch đầu dòng và transcript gỡ marker (`voice.strip_markers`). Seed ghim 42 mặc định (hoặc `voice.seed` của spec). Skill `video-routing` thêm bước lời đọc trỏ `voice-routing`. Test: `tests/test_voice_markers.py` (engine giả).

- **Avatar:** skill `local-avatar` đổi tên thành `avatar-create` (nhánh của `video-routing`), kèm 3 reference: `avatar-profile` (đồng ý, tự quay clip nền, chuẩn hoá, prompt cho công cụ tạo video AI, mẫu hồ sơ), `avatar-quality` (cổng tối thiểu, thang SyncNet, A/B, triệu chứng → sửa), `avatar-voice` (nhận giọng từ voice-studio, chuẩn hoá WAV, ghép bản mix). Lệnh `video-studio avatar` thêm `render --engine latentsync|musetalk` (**thay đổi phá vỡ:** mặc định đổi từ MuseTalk sang LatentSync; MuseTalk cần `--engine musetalk`), `optimize --task normalize|mouth`, `qa` (SyncNet), `profile new|list|show|update|revoke` (hồ sơ trong `<trạm>/avatars/`, bắt buộc bản ghi đồng ý; `render --profile` từ chối hồ sơ đã thu hồi hoặc clip đã đổi). LatentSync và GFPGAN vẫn cài tay theo `docs/LATENTSYNC.md`, chưa có receipt `opcos-runtime`. Đã chạy thật `qa`, `optimize`, `render` trên RTX 4070.

- Line-art: thêm toán chuyển động tua được, ba component và hướng dẫn lắp cảnh; component cần helper cùng thư mục. Đã dựng cảnh ba component và dùng lại walker trong project Windows riêng; chuẩn tất định chung, kiểm phát liên tục và bundle nhiều file còn mở.

- SPR-16: bổ sung contract và giao diện template nhiều file, kiểm digest và snapshot bytes; writer hiện bị chặn trên Windows và macOS/Linux do chưa chứng minh được tạo đích an toàn. Chưa xác minh POSIX, host hoặc render thật; xem `docs/CONTRACT.md`.

- SPR-15: từ chối hard link của file thường trong project tự dựng và kiểm snapshot trước/sau chép để giảm TOCTOU; đây không phải sandbox và có thể đã đọc trước khi phát hiện thay đổi. Hạn tổng của đường tải công khai không phải timeout cứng trong mọi pha: DNS đồng bộ có thể chờ quá hạn, socket khi kết nối/TLS có thể chưa được gắn để ngắt.

- Project tự dựng khai `--lib NAME` khi cần cấp thư viện chỉ xuất hiện trong import; `--lib-file` chọn nguồn, không khai nhu cầu. Kiểm HTML giới hạn ở URL script trực tiếp, base, guard SVG bảo thủ và cấu trúc HTML chưa hỗ trợ (gồm marker `<!--` trong raw script, comment không chuẩn và marked section ngoài raw/RCDATA): template bị từ chối, project người dùng cảnh báo và ngừng tự dò nhưng vẫn có thể khai `--lib`; không quét JavaScript hoặc bảo đảm render ngoại tuyến.

- **Thay đổi phá vỡ:** bốn template bản tin và seed dùng GSAP cục bộ thay cho CDN. Trước lần dựng đầu trên mỗi trạm, xem `video-studio libs plan gsap` rồi, sau khi đồng ý, chạy `video-studio libs fetch gsap --yes`; file được kiểm SHA-256. Chưa cấp thì doctor WARN và render bản tin dừng mã 3; file lệch hash bị từ chối.

- SPR-13: cập nhật mô tả số skill trong `AGENTS.md`, bổ sung công cụ đếm và kiểm lệch tài liệu; ghi nhận giấy phép và các nguồn ý tưởng đã kiểm có điều kiện. Hồ sơ: `workshop/records/agent-video-studio/plans/2026-11-14-nen-a-so-giay-phep/`.

- `real-estate-location-video` bản v3: **zoom mượt** — đo được Google Earth web quay ra chỉ ~6 khung/giây thật (19/90 khung khác nhau) nên zoom giật; script mới `camera_path_capture.mjs` quay từng khung (zoom liền mạch toàn quốc → tỉnh → xã → dự án, orbit, nhà 3D mọc) + `camera_paths.example.json`; template thêm viền neon (quầng + lõi trắng + đầu sáng), đường chấm sáng «kiến bò», radar quét trong vòng bán kính, bỏ vòng sóng lặp quanh ghim; `build_v3.example.py` (nhiều góc nhà 3D, cảnh nối tiếp theo bảng SEQ); ghi vào `pacing-and-clarity.md` mục 7–8, `effects-recipes.md` mục G; thêm 2 test.
- `real-estate-location-video`: ghi bài học từ bản draft 1 — **sàn thời gian đọc** (bậc hành chính ≥ 4 s, tag ≥ 2 s, thẻ số ≥ 2,5 s, bản dài 60–75 s), khung quan hệ đủ ba thứ, gọi tên được thì khoanh được, khâu ảnh thật có quyền (`references/pacing-and-clarity.md`, cập nhật workflow, storyboard-template, effects-recipes mục F). Script mới: `water_outline.py` (viền hồ từ mặt nạ nước, mode `mask-water`), `extract_osm.mjs` thêm tên đường/cầu và `views.json`, `build_v2.example.py` + template thêm viền hồ, vòng bán kính, biểu tượng nhóm, chú giải, hộp số, tên đường, mũi tên, màn tối; thêm test `water_outline`.
- Skill mới `real-estate-location-video` (32 skill): quy trình 9 khâu video giới thiệu dự án BĐS từ dữ liệu bản đồ thật, có cổng duyệt Fable/Opus. Script portable (`earth_run.mjs` quay Google Earth tĩnh + chuyển động khung dọc, `maplibre_shots.mjs`, `three_d_capture.mjs` hiệu ứng vệ tinh → nhà 3D mọc lên, `extract_osm.mjs` + `osm_overlay.py` tô viền ranh hành chính đúng toạ độ), công thức hiệu ứng, cài đặt ghim phiên bản + nguồn lấy, mẫu storyboard nhiều tình huống, mẫu brief research. Thêm bộ dựng draft 2 (lớp phủ theo toạ độ từ danh sách `FX`), thu giọng từng câu tự khớp thời lượng cảnh + ghép nhạc nền (`references/voice-and-mix.md`).
- Dịch sang tiếng Việt toàn bộ tài liệu tiếng Trung của rea-video (SKILL.md, 10 references, docs, capabilities, eval/RESULTS: 33 file; Haiku dịch, Fable soát thuật ngữ và đối chiếu): 16 file vào `skills/video-reverse-engineer/references/`, 17 file (kèm `INDEX.md`) vào `skills/video-remix-brief/references/rea-video/`. Mã Python và nhãn eval không dịch. Token `@<ảnh>N`/`@<video>N` ghi bằng điểm mã Unicode vì model chỉ nhận chữ Hán gốc.
- Skill mới `video-reverse-engineer` (31 skill) + lệnh `video-studio reference decompose|review|apply-review|compare|videomd`: nối rea-video (JuneYaooo, Apache-2.0, SHA ghim) như gói ngoài ở venv riêng, VLM luôn tắt, môi trường lọc, không chép code; bỏ phần dựng của upstream. `assets/rhythm_align.py` đo độ khớp nhịp mẫu ↔ bản dựng. ASR/OCR gốc không đọc tiếng Việt.
- `land-plot-map-video`: ranh scene mặc định theo số đo từ video mẫu, chuyển cảnh nhòe ở cuối mỗi scene + hoà trộn chọn lọc 0,25 s ở 2 ranh bản đồ→bản đồ (rea-video thấy 4 cảnh/3 cắt cứng như mẫu), `geo_cfg.py` luôn in UTF-8.
- Skill mới `land-plot-map-video` (30 skill): video giới thiệu lô đất 9:16 trên bản đồ thật. Toạ độ KML → `geo_cfg.py` chiếu Web Mercator ra pixel và sinh CFG của template; `geo-capture.html` (MapLibre) chụp ảnh vệ tinh Esri top-down và nhà 3D OSM đúng toạ độ. Đã thử Esri + OpenFreeMap (chạy), OSM raster (không tải được), Mapbox/MapTiler/Google Static (chưa thử, cần key); điều khoản video thương mại của các nguồn ảnh chưa kiểm.
- Gia cố đường nhận đầu vào ngoài: tải ảnh URL, ảnh B-ROLL Openverse và trang GitHub đi qua một hàm tải công khai (ghim địa chỉ chống DNS rebinding, kiểm lại từng chuyển hướng, trần byte, từ chối máy không phân giải được); URL ảnh vượt trần bị từ chối thay vì cắt cụt; đường tải này không dùng biến proxy.
- Đường UNC/thiết bị Windows không bị chạm hệ tệp, tên ổ chỉ nhận chữ cái ASCII; `render --project-dir` so tệp trước và sau khi chép, ghi file ra qua tệp tạm không đoán được, từ chối liên kết/thư mục ở đích, cảnh báo khi ghi đè, hiện tối đa 60 dòng lỗi `check --strict`.

## 0.10.1 — 2026-11-23

- **Chỉ tài liệu skill:** thêm reference `skills/video-storyboard-design/references/motion-layout-standard.md` (chuẩn chuyển động và bố cục explainer có avatar: duyệt theo đoạn S1…Sn rồi gộp, icon luôn động, liên kết chạy liên tục, nền, nhạc, âm lượng, tất định, 16 mã kiểm `CK-*`, sáu câu soi). Dòng trỏ thêm ở `video-storyboard-design`, `creative-review`, `video-routing/references/video-workflow`, `vlog-design`, `avatar-create`, `video-theme-library/references/gsap-recipes`. Không đổi mã, lệnh hay hành vi.

- **Chỉ tài liệu skill (bổ sung sau khi tập mẫu được chủ kênh duyệt):** hai reference mới của `video-storyboard-design`: `references/creative-icon-brainstorm.md` (từ transcript chủ đề mới ra bảng brainstorm sáu cột, tiêu chí icon động đạt khi các thành phần bên trong tương tác, thư viện mười công thức motion liên kết, bảng mẫu 17 dòng từ tập đã duyệt, phân loại nguồn icon, mẫu đặc tả animation) và `references/storyboard-stills-first.md` (bảy bước, bốn điểm dừng duyệt: storyboard ảnh tĩnh, giọng, từng đoạn S, bản ghép; thời lượng máy đo được; bảng bẫy). `motion-layout-standard.md` thêm ba luật MUST (duyệt ảnh tĩnh trước motion, tương tác bên trong icon, hình sinh từ lời thoại của tập) và mã kiểm thứ 17 `CK-ICON-PARTS`. `video-routing/references/video-workflow.md` thêm mục «Từ transcript tới final cho explainer có avatar»; `gsap-recipes.md` thêm bốn công thức mô tả. Không đổi mã, lệnh hay hành vi.

## 0.10.0 — 2026-11-14

- Mở rộng quy trình lyric video: lập số ảnh và lượt cảnh theo thời lượng, nội dung lời; đề xuất hiệu ứng theo cảnh và demo có hình, nhạc, chữ.
- Thêm thành phần phổ âm thanh hình tròn và nốt bay theo cue từ, dùng dữ liệu đã phân tích và đồng hồ composition; cue nhận dạng tự động vẫn cần đối chiếu trước khi xác nhận.
- Sửa bộ dựng gói thư viện hiệu ứng: manifest phân phối cập nhật băm và thêm các file còn thiếu (audio visualizer, news-image-search, CATALOG), thêm mục quyền cho `audio-visualizer.js`; CI Windows bật vòng gói wheel + sdist (`EFFECT_DIST_TEST=1`) để lệch băm lần sau làm CI đỏ (RQ-036).
- Thêm 32 test tên Windows nguy hiểm cho `effect_library` native; sửa docstring `_native_windows.py`.
- Số skill ghi đúng 29 (8 của repo + 21 HyperFrames) ở README, README.vi và AGENTS.md (RQ-037).
- Review độc lập cho audio visualizer: Đạt có điều kiện, 0 Chặn, 0 Phải sửa; 3 mục Nên sửa còn lại ghi ở RQ-041 (RQ-040).

## 0.9.4 — 2026-11-11

- Bổ sung thư viện component video tái sử dụng, chỉ mục tra cứu và hướng dẫn lưu, tham chiếu các nguồn hiệu ứng.
- Bản ứng viên cục bộ tập trung vào Codex trên Windows; khả năng tự kích hoạt trong phiên mới và đóng gói nhiều file chưa được xác nhận trong mục này.

## 0.9.3 — 2026-11-11

- Bổ sung ghi chú bản quyền theo thông tin đã xác nhận trong bản nháp nội dung social cho lyric video.
- Lưu nội dung YouTube, Facebook và kênh social theo từng file Markdown, kèm thông tin media, trạng thái và ranh giới đăng tải; chưa xác minh tự động đăng bằng công cụ cụ thể.

## 0.9.2 — 2026-11-10

- Cập nhật danh mục FFmpeg: mô tả điểm dùng ffprobe hiện có và ghi rõ chưa có lệnh Media QC tổng quát.
- Giữ tham khảo EditAtlas theo nhu cầu; không cài upstream hay phụ thuộc dịch vụ ngoài. Kiểm tự kích hoạt và offline trên từng host chưa được thực hiện.

## 0.9.1 — 2026-11-10

- Khi chốt hoặc kết phiên lyric video, chủ động tư vấn tổ chức project, dọn file thử trong phạm vi được giao, nội dung YouTube/Facebook và thumbnail từ ảnh mở đầu cùng tên bài.
- Giữ rõ trạng thái kiểm chứng, để người dùng chọn việc thực hiện và chỉ đăng khi được giao.

## 0.9.0 — 2026-11-10

- Nối video mẫu với lyric qua brief, treatment, storyboard và một cây media; kiểm nguồn và quyền,
  đối chiếu composition/audio rồi dựng theo `music-to-video`. Chưa kiểm thử lyric từ mẫu đầu-cuối.
- Thêm `reference lyric-audit` để đối chiếu danh mục tài sản lyric và hash với hồ sơ mẫu; kết quả
  chỉ là `declared_only`, chưa xác minh các phụ thuộc renderer hoặc đầu vào ghép âm thanh thực tế.

## 0.8.3 — 2026-11-09

- Bổ sung quy trình lyric từ MP3, kiểm lời/metadata, hai mẫu storyboard và hướng dẫn cover, thumbnail, cue và đóng gói.
- Bổ sung tìm metadata SFX Openverse, ledger quyền, cue duyệt, phối và mux audio; kiểm asset và giữ bằng chứng riêng ngoài credit công khai.
- Thêm preset chuyển động chữ, ambient và envelope; giữ giới hạn về quyền, kiểm glyph và nghiệm thu file cuối.

## 0.8.2 — 2026-11-08

- Thêm reference `lyric-video-effects`: ba preset A/B/C, 20 họ mở rộng opt-in, icon nét vẽ và kiểm mask/font script tại peak pulse.
- Thêm `photo-ambient-effects`: canvas xác định cho sao, đom đóm, sao băng, mặt nước và tia nắng chéo từ góc; reference GIF/clock/vùng bảo vệ. Không kèm media hoặc font riêng.
- Router/thư viện theme chỉ nạp hai reference khi đúng tình huống; `music-to-video` vẫn sở hữu workflow.
- Bộ lyric mặc định chỉ A/B/C; runtime họ mở rộng mặc định từ chối và cần bật rõ sau yêu cầu của người dùng. Giữ đệm ink và gỡ mask sau reveal cho B.

## 0.8.1 — 2026-11-08

- **Link SKILL.md trong cây skills:** `skills/video-remix-brief/SKILL.md` không còn link `../../docs/…` ra ngoài cây `skills/` (adapter Antigravity của OpcOS từ chối, junction phẳng làm link chết); test cổng khoá link SKILL.md chỉ trỏ trong `skills/`.
- **`CLAUDE.md` dời từ gốc sang `.claude/CLAUDE.md`** (một dòng `@../AGENTS.md`): `claude plugin validate --strict`
  đỏ khi plugin có `CLAUDE.md` gốc («not loaded as project context»); `@import` tính đường từ file chứa nó, nên luật
  `AGENTS.md` nay được nạp thật. `AGENTS.md`, `INSTALL.md`, `hosts/` nêu đường mới; test khoá vị trí và dòng import.
- **`AGENTS.md` nói đúng 27 skill** (6 của repo + 21 HyperFrames), khớp cây `skills/` sau SPR-05 (RQ-025).
- **Venv của video-use ra khỏi trạm khi máy có OpcOS:** `scripts/install-video-use.ps1 -VenvOnly`
  (`.sh --venv-only`) dựng venv ở `$OPCOS_RUNTIME/venvs/agent-video-studio/video-use` (bộ giải: `OPCOS_RUNTIME`
  → `OPCOS_ROOT/runtime` → `~/OpcOS/runtime` khi có `~/OpcOS/paths.json`), cài gói **sao chép** từ bản sao tạm
  của clone, không `-e`, không clone/pull, không gọi git; có công cụ `opcos-runtime` thì nhờ nó theo
  `opcos-runtime.json`. Thêm `-PrintPlan` / `--print-plan` (chỉ in kế hoạch). `station.json` ghi `video_use.python`
  tuyệt đối khi venv runtime có thật, `doctor` nhận đường tuyệt đối. Máy không có OpcOS: hành vi cũ nguyên vẹn
  (venv trong trạm, cài `-e`). Công cụ `opcos-runtime` được tìm ở `$OPCOS_ROOT/system/operations/runtime/` trước,
  rồi cạnh `R`; nhu cầu khai `package: "@source"` (gói luôn đến từ `--source-dir`, băm theo cây, bản sao không mang `.git`);
  venv Windows có thêm ba gói `nvidia-*-cu12` (cublas, nvrtc, cudnn); bóc lời rơi CPU vì lỗi tải thư viện CUDA nay
  cảnh báo rõ ra stderr; thành bại của lời gọi ngoài chỉ theo mã
  thoát (log uv/pip ra stderr không làm hỏng). Chưa kiểm bằng một lần cài thật: test chạy trên cây giả.

## 0.8.0 — 2026-11-07

- **Video mẫu → bản chuyển thể:** thêm `video-studio reference` (init, frames, tiles, transcribe, fetch có cổng, audit) và hai skill `video-reference-analysis`, `video-remix-brief`: đọc video mẫu thành bản đồ có bằng chứng, chuyển thể sang nội dung và media của mình, giữ hồ sơ quyền. Ý tưởng tham khảo Hypit (idea_reference), không chép mã hay chữ; tải video luôn cần phép đích danh.
- **Tải video mẫu: lời phép phải chứa đúng URL, và `granted_at` phải có cả giờ.** `reference fetch` từ chối lời phép không nêu URL (hỏi người dùng nói lại kèm URL, đừng tự chèn) và ngày trần không giờ; không có `--go` thì chỉ in kế hoạch, không tải gì.
- **Windows: yt-dlp phải là `yt-dlp.exe`** (shim `.cmd`, `.bat`, `.vbs` hay tệp không đuôi bị từ chối, mã 3); đặt `YTDLP_DIR` trỏ thư mục chứa nó nếu không nằm trên PATH. `video-studio doctor` nay cảnh báo khi thiếu yt-dlp hay faster-whisper (chỉ cần cho `reference fetch` và `transcribe` bằng ASR).
- **Biết trước khi dùng:** `edit --step render` với `grade: auto` (mặc định) hiện lỗi trên Windows; tạm đặt `"grade": "none"` trong EDL.

## 0.7.0 — 2026-11-07

- **Thư viện motion để lập phân cảnh:** thêm 240 tài liệu tham chiếu Prompt Motion, mã tra cứu,
  URL nguồn và metadata, prompt HyperFrames viết mới, bộ lọc vai trò/tỷ lệ/vùng màn hình và
  hướng thích nghi overlay. Có 170 đề xuất gallery riêng, 68 baseline được gắn nhãn và 2 template
  chi tiết; không phân phối lại toàn bộ prompt, code hoặc media gốc và chưa render kiểm chứng.
- **Tra ngay lúc thiết kế:** cửa vào HyperFrames, hướng sáng tạo, motion-graphics và animation
  nối tới thư viện. Catalog layout riêng của trạm vẫn được ưu tiên; phương án được chọn có mã,
  tên, link xem nguồn, tỷ lệ và vùng màn hình trong đề xuất phân cảnh.

## 0.6.0 — 2026-10-31

- **`render --images` cho cả `news`, `news-weekly`, `topstory`:** một ảnh mỗi cảnh, viết dạng chuỗi hoặc danh sách
  một phần tử, nhận cả URL `http(s)://` (trừ `repo-today`); ảnh người dùng thay ảnh/clip mà spec khai cho cảnh đó;
  bản short của `news` dựng riêng cũng dùng ảnh người dùng; mọi lỗi đầu vào (kể cả hơn một ảnh) là mã 2 trước khi
  tạo `--out`. Chưa hỗ trợ: nhiều ảnh mỗi cảnh. Chưa kiểm bằng một lần dựng video thật có ảnh người dùng.
- **Test CHANGELOG dò mục cố định:** hai test về bố cục trạm đọc mục `0.4.0` thay vì mục bản hiện hành — bản sau
  không phải chép lại đoạn «Nhắc lại khi nâng cấp từ 0.4.0». Trang giới thiệu bỏ con số test.

## 0.5.0 — 2026-10-27

- **`video-routing` chỉ đường giọng/video:** thêm một dòng chỉ đường cho việc lồng tiếng và dựng video đi kèm
  chiến dịch marketing (đợt P5 SPR-42; giữ nguyên lệnh và hành vi).
- **Thêm `render --images <images.json>`:** ghép ảnh cục bộ vào đúng cảnh (số cảnh 1-based) cho project
  `repo-today`; lỗi đầu vào là mã 2. Ảnh đích tên `img/s<số cảnh>_<tên>`; `schema_version` 1 bắt buộc.
  Chưa hỗ trợ `news`/`topstory`, nhiều ảnh mỗi cảnh, ảnh URL.
- **Sửa vỏ `render_and_narrate.ps1`:** máy có Python nhưng thiếu module `video_studio` nay thoát mã 3
  (cài thêm) thay vì mã 1 (thử lại); tham số lạ (vd `-Instruct`) nay thoát mã 2 kèm lời báo thay vì
  lỗi PowerShell. `video-routing` gọi chữ «mode» thay «lane».
- **Nhắc lại khi nâng cấp từ 0.4.0 (bố cục trạm, không đổi ở 0.5.0):**
  - Thư mục trạm cũ ẩn trong thư mục cá nhân không còn được tự nhận; trỏ vào bằng `--station <đường>`.
  - Máy đặt `OPCOS_WORKSPACES` thì `init --yes`, chạy không người và `< NUL` ra trạm OpcOS `<biến>/video`; ai muốn giữ trạm `<repo>/workspaces` trong repo thì chạy `init --mode embedded --yes`.
  - Trạm cũ trong repo đã có dữ liệu thì dữ liệu thắng biến; có người thì hỏi giữ hay chuyển, gõ `chuyen` để dời vào `<biến>/video`. Nếu cả `<biến>/video` cũng đã mang dấu trạm thì có hai trạm: giữ trạm trong repo và nhắc gộp tay.
  - Bản ghi `separate` thiếu `station_path` thoát mã 2 nêu `--station`; Ctrl+C ở câu hỏi thoát mã 2 một dòng, không traceback.

## 0.4.0 — 2026-10-20

**Sửa lỗi dời trạm:** lỗi sau bước dời dữ liệu được hoàn tác theo trạng thái đã xác minh; nếu trạng thái không rõ hoặc phục hồi thất bại thì giữ dữ liệu và báo cách phục hồi, không dọn rộng.

- **Bố cục `workspaces`:** thư mục gốc luôn tên `workspaces`. Cài riêng lẻ thì trạm nhúng là chính
  `<repo>/workspaces` (thay cho `<repo>/workspace`); cài cùng OpcOS thì trạm là
  `<OPCOS_WORKSPACES>/video`. Bản cài cũ có `<repo>/workspace` mang dấu trạm vẫn được nhận kèm một
  dòng khuyến nghị đổi tên thành `workspaces`; có cả hai thì `workspaces` thắng; `init` mới không
  bao giờ tạo thư mục số ít. `.gitignore` và hook `pre-commit` chặn cả hai tên. Chế độ embedded
  không còn tin chuỗi `station_path: workspace` (hay `workspaces`) mà `init` đời trước ghi trong
  `studio.local.json`: luôn đi qua cách chọn trạm nhúng chung, nên đổi tên thư mục theo lời nhắc
  không làm mất trạm và có cả hai thì `workspaces` thắng; `init` ghi lại `station_path: workspaces`.
- **Cảnh báo (đổi hành vi):** máy đặt `OPCOS_WORKSPACES` thì `init --yes` và mọi lần chạy không người
  (pipe, `--non-interactive`, hết dữ liệu ở câu hỏi) nay ra trạm OpcOS `<biến>/video` thay vì
  `<repo>/workspaces` hay mã 2: đã mang dấu trạm thì dùng thẳng, chưa thì dựng mới và in một dòng nêu
  đường cùng `--station <đường>`. Ai quen `--yes` ra trạm trong repo trên máy có biến thì chạy
  `init --mode embedded --yes`.
- Thư mục trạm cũ ẩn trong thư mục cá nhân không còn được tự nhận; trỏ vào bằng
  `--station <đường>`.
- `init`: `--yes` không bao giờ hỏi; không có `OPCOS_WORKSPACES` thì `--yes` ra trạm nhúng, còn
  `--non-interactive` thiếu cả `--yes` lẫn `--mode` thoát mã 2 (không đoán chế độ); `--mode separate`
  thiếu `--station` thì có `OPCOS_WORKSPACES` ⇒ `<biến>/video` (đã mang dấu trạm thì dùng thẳng, không
  hỏi; chưa thì có người hỏi xác nhận/đổi, không người dùng luôn và in một dòng), không có biến ⇒ có
  người thì hỏi đường, không người thì mã 2 đòi `--station`.
- `init` có `OPCOS_WORKSPACES` mà chạy có người: đúng MỘT câu nhận đường (Enter = `<biến>/video`, hoặc
  gõ đường khác), kể cả khi `<biến>/video` đã mang dấu trạm; bảng `[1]/[2]` chỉ còn khi máy không đặt
  biến. Gõ `1`, `2`, `embedded` hay `separate` ở câu đó thoát mã 2 kèm hướng dẫn (trước đây `2` đi tiếp
  sang câu hỏi đường); trạm trong repo thì dùng `--mode embedded`. `< NUL` hoặc pipe hết dữ liệu khi máy
  có biến nay ra trạm OpcOS thay vì mã 2 (trạm cũ có dữ liệu thì giữ, xem dòng dưới).
- `init` trên máy có `OPCOS_WORKSPACES` mà trạm trong repo (`workspaces/`, hoặc `workspace/` cũ) ĐÃ có
  dữ liệu và chưa ghi lựa chọn: dữ liệu có sẵn thắng biến. `--yes`, chạy không người, hết dữ liệu hay
  Enter ⇒ giữ trạm đó, ghi `mode: embedded` và in một dòng chỉ cách dời sau
  (`migrate --to separate --station <biến>/video`); có người thì hỏi một câu "giữ hay chuyển", gõ
  `chuyen` (hoặc `chuyển`, `c`) thì `init` ghi `embedded` rồi hỏi `y/N` của `migrate` để dời vào
  `<biến>/video` (đích không rỗng ⇒ mã 2 trước câu `y/N`; trả lời không ⇒ giữ, mã 0; `--dry-run` chỉ in
  "sẽ dời"). Bố cục có cả `workspace/` cũ mang dấu lẫn `workspaces/` rỗng: giữ, nhắc gộp, không hỏi.
  Nếu `<biến>/video` cũng đã là một trạm thì có hai trạm mang dấu: giữ trạm trong repo và nhắc gộp bằng
  tay hoặc chọn một bằng `--station`.
- `studio.local.json` ghi `separate` mà thiếu `station_path` (bản ghi hỏng) ⇒ mã 2, không hỏi, nêu
  `--station`, với mọi cách gọi (trước đây `init` đoán sang trạm OpcOS và hỏi lại).
- `OPCOS_WORKSPACES` (hoặc `<biến>/video`) trỏ vào một FILE ⇒ mã 2 nêu tên biến, chưa ghi gì (trước đây
  mã 1 kèm traceback).
- `migrate` (và đáp án `chuyen` của `init`) so ĐƯỜNG THẬT: đích đi qua điểm nối (junction) hoặc liên kết mềm vào
  trạm đang dời, hoặc trạm chính là một điểm nối, nay bị từ chối mã 2 TRƯỚC câu `y/N` và trước byte nào (trước
  đây hỏi `y/N` rồi mới hỏng). `init --migrate` khi chưa có trạm nêu cách đi tiếp (`--station <đường trạm đã
  có>` hoặc bỏ `--migrate`) và không còn in dòng "dùng <biến>/video".
- `OPCOS_WORKSPACES` có dấu nháy dính vào giá trị, hoặc ký tự cấm trong đường dẫn Windows (`<` `>` `|` `?` `*`; dấu hỏi của tiền tố
  extended-length vẫn hợp lệ) ⇒ mã 2, một dòng nêu tên biến, 0 câu hỏi, chưa ghi gì (kể cả khi còn trạm cũ có dữ liệu).
- `OPCOS_WORKSPACES` chính nó đã là một trạm video (có `station.json`, `projects/`…) ⇒ mã 2 nêu tên biến, không dựng trạm
  lồng `<biến>/video`; đường mạng không tới được hay ổ chưa gắn ⇒ mã 2 nêu biến và đường, phần đã làm được hoàn tác
  (trước đây mã 1 kèm traceback).
- Ctrl+C ở bất kỳ lệnh nào của `video-studio` ⇒ một dòng "đã huỷ (Ctrl+C)" và mã 2 (với `--json` là
  `{"ok": false, "code": 2, …}`), không traceback; `migrate` đang dời giữa chừng vẫn trả lại thư mục
  đích rỗng như trước rồi mới thoát.
- `migrate` dời hỏng thì trả lại thư mục đích rỗng mà người dùng đã tạo sẵn; đích là một FILE
  (`--station` hay câu trả lời) thì dừng mã 2 với thông báo rõ thay vì traceback.
- Đường dán có cặp ngoặc kép bao quanh (`"C:\\x"`, kiểu "Copy as path" của Windows) được bóc ngoặc ở
  mọi chỗ nhập đường; `migrate` kiểm `.env` trong kho secret trước câu y/N thay vì sau.
- `video-studio migrate --to separate` hỏi nơi dời thay vì tự chọn một nơi: gợi ý
  `<OPCOS_WORKSPACES>/video` nếu biến đã đặt, hiện đường tuyệt đối đích cùng số file/dung lượng
  rồi xin xác nhận y/N. Không có người trả lời (`--non-interactive`, hoặc không có terminal) thì
  `--station DIR` là bắt buộc, thiếu thì thoát mã 2. Đích nằm trong trạm đang dời bị từ chối.

## 0.3.0 — 2026-10-18

- Station contract không còn fallback ẩn `~/.<station>`: trạm phải được chọn tường minh.
- `init` gợi ý (tuỳ chọn) trạm `workspaces` dùng chung.
- Thêm thông tin tác giả vào metadata và ghi chú tác giả.

## 0.2.8 — 2026-10-14

- Ghi nguồn nghiên cứu FlowKit và ý tưởng Hypit trong `upstream.json`/NOTICE: baseline đầy đủ,
  license tại snapshot, phạm vi theo dõi và đích local. Thêm quy trình bảo trì thủ công tại
  `docs/UPSTREAM-UPDATES.md`; không tự nâng pin hoặc nhận `doctor` là bộ theo dõi hai repo.
- Cache transcript theo snapshot bytes nguồn, model/cài đặt ASR và schema; metadata dùng sidecar riêng để pack vẫn chỉ đọc transcript JSON. Mỗi lượt chép source vào ổ tạm, kể cả cache hit; source vượt nửa dung lượng trống của ổ tạm bị từ chối. Model/weights tùy biến chưa rõ luôn miss; batch tên trùng và thư mục cache trỏ ra ngoài work bị từ chối. Transcript cũ thiếu sidecar sẽ được bóc lại, và bản đang có được giữ nếu ASR lỗi hoặc timestamp ASR không hợp lệ.
- Routing bản tin phân biệt 4 nhóm sản phẩm và 9 thẻ tình huống kỹ thuật để chọn profile, kỹ thuật, skill nhận việc và fallback phù hợp.
- Caption news/top-story giữ chữ authored và map timing qua text normalize; fallback chỉ nhận ASR span còn đúng nguồn và thứ tự, còn tuần cùng số giữ anchor riêng. API và schema không đổi.
- Thêm `video-studio cleanup inspect|preview|apply|verify` để chỉnh vùng trong video local bằng
  FFmpeg: delogo, blur, cover và crop; không cần HyperFrames hoặc model GPU.
- Kiểm ROI, thời gian và profile media trước xử lý; xuất file riêng cùng manifest, kiểm lại hash,
  audio, timing, geometry và màu. Không ghi đè nguồn hoặc output có sẵn.
- Thêm skill `video-cleanup`, adapter host và hướng dẫn. Phạm vi ban đầu: MP4 SDR/CFR yuv420p;
  chất lượng vá hình vẫn cần xem lại, không bảo đảm khôi phục nền gốc.

## 0.2.7 — 2026-10-04

Tự chữa render kẹt + chụp chứng cứ (P1-25, Mac mini 02–03/10). Mã thoát và JSON của `probe` không
`--heal` không đổi.

- **`video-studio probe --heal [--diag-dir DIR] [--heal-waits 60,600]`** (`video_studio/heal.py`):
  lần probe đầu ra `RENDER_STUCK` ⇒ (1) chụp **gói chẩn đoán** vào `DIR/<YYYYmmdd-HHMMSS>/`: top CPU,
  tiến trình Chrome/HyperFrames + số mồ côi, thư mục tạm của Chrome, lỗi + output của probe; macOS
  thêm `pmset -g assertions`, `pmset -g therm`, 10 phút `log show` của WindowServer/coreaudiod. Không
  đọc biến môi trường, không ghi dòng lệnh tiến trình (chỉ tên chương trình), che chuỗi dạng token;
  (2) giết Chrome/HyperFrames **mồ côi** của user (POSIX `ppid == 1`, Windows cha không còn) cùng cây
  con — tiến trình còn cha (một lượt dựng khác) không bị đụng; (3) xoá profile tạm
  `puppeteer_dev_chrome_profile-*` / `hyperframes*` / `video-studio-probe-*` cũ hơn 1 h; (4) chờ
  60 s → probe lại; (5) chờ 600 s → probe lần cuối. Qua ⇒ mã 0, JSON có `heal` (bước nào qua, đường
  gói); hết thang ⇒ mã 1 `RENDER_STUCK:` "đã tự chữa … vẫn kẹt — khởi động lại máy" + `diag`. Dòng
  stderr `RENDER_DIAG=` / `RENDER_HEAL=` cho pipeline đọc. Đo trên Windows: probe khoẻ với `--heal`
  9,1 s, JSON y như cũ; giả lập kẹt (`--timeout 1 --heal-waits 1,1`) ⇒ gói 5 file, mã 1.
- **Sau review độc lập (04/10):** chỉ nhận gốc là Chrome headless (chrome-headless-shell, hoặc Chrome
  `--headless` với profile puppeteer) hoặc node đang `hyperframes … render` — không đụng `hyperframes
  preview --background`, bộ cập nhật nền `node -e`, Chrome của chrome-devtools MCP; Windows: chỉ tiến
  trình cùng phiên đăng nhập, chống PID cấp lại bằng giờ tạo (cha sinh sau con = cha đã chết; cây con
  chỉ nhận con sinh sau cha), `taskkill /F` không `/T`, đọc lại danh sách ngay trước khi giết (đổi
  tên/giờ tạo ⇒ bỏ); profile tạm chỉ xoá khi mtime MỚI NHẤT trong cây > 1 h và không tiến trình sống
  nào nhắc tới; danh sách tiến trình đọc hỏng ⇒ dòng WARN (không im lặng "giết 0"); che thêm
  `Bearer <token>` và `"khoá": "giá trị"` kiểu JSON.
  Vòng 2: profile của chính Chrome mồ côi vừa giết được xoá ngay trong lần chữa đó; `node.exe" -e`
  (Windows) cũng bị loại như `node -e`.
- **Hai giới hạn còn lại sau review, sửa trọn (04/10):** (1) Windows lọc theo phiên đăng nhập chưa
  đủ — task "dù user có đăng nhập hay không" chạy ở phiên 0 chung với task của user khác — nên trước
  khi giết còn đối chiếu SID chủ của từng tiến trình sắp giết với SID của chính mình
  (`Invoke-CimMethod GetOwnerSid`, chỉ hỏi các pid sắp giết); không đọc được chủ ⇒ không giết gì,
  có dòng WARN. (2) Che secret ba lớp trên mọi file của gói: theo GIÁ TRỊ (giá trị biến môi trường
  có tên như secret, dài ≥ 8, đọc trong bộ nhớ chỉ để che), theo TÊN KHOÁ (`khoá=…`, `khoá: …`,
  `"khoá": "…"`, `'khoá': '…'`, `--khoá …`, khoá chứa từ nhạy cảm ở bất kỳ vị trí nào như
  `AWS_SECRET_ACCESS_KEY`), theo HÌNH DẠNG (JWT, AWS `AKIA…`, Telegram, GitHub/OpenAI/Slack/Google,
  hex ≥ 40). Test cài sẵn secret vào env + output probe + output lệnh chụp + dòng lệnh tiến trình
  rồi khẳng định không file nào của gói chứa chúng.
- **Review vòng 3 (04/10) — viết lại lần nữa:** (a) regex che bản trước quay lui BẬC HAI (40 KB chữ
  liền 74 s — gói 5 MB treo `--heal`): nay mọi tên khoá neo đầu từ + trần độ dài, giá trị/PEM có
  trần, văn bản cắt về 5 MB TRƯỚC khi che; test đo 8 chuỗi xấu nhất 1 MB (đo trên Windows ≤ 0,54 s
  mỗi chuỗi). (b) Tra SID bằng ctypes `OpenProcessToken`/`GetTokenInformation` (đo: ~200 tiến trình
  trong ~1 s cả liệt kê; bản PowerShell `GetOwnerSid` tốn ~0,5 s mỗi tiến trình ⇒ quá trần từ ~35
  pid); đọc lại danh sách SAU khi hỏi chủ. (c) Hết lọt: mật khẩu trong URL `scheme://<user>:<mật khẩu>@`,
  giá trị trong nháy có dấu cách, header `Cookie:`/`Authorization:` che tới hết dòng, `passphrase`,
  `auth`, `%3D`, khoá Google `AIza…`, GitLab `glpat-`, `npm_`, khối PEM. (d) Không che quá tay: bỏ
  `PWD`/`OLDPWD` khỏi danh sách biến secret, số đếm ngắn (`token_count: 123`, `cookie: 42`) giữ nguyên.
- **Review vòng 4 (04/10):** mọi mẫu hình dạng neo bằng `(?<![\w-])` thay `\b` (`\b` khớp sau `-` ⇒
  `eyJ-eyJ-…` mất 4,65 s/MB; nay ≤ 0,55 s/MB trên 14 chuỗi đối kháng 1 MB, có test); thêm che:
  `redis://:pass@`, token Telegram trong URL `/bot123:…`, JSON thoát `{\"password\":…}`, dấu tách
  `:=`/`=>`, giá trị chứa `,;}`, giá trị trong nháy chứa nháy kia hoặc dài tới 4096, PEM có
  `Proc-Type:`/`DEK-Info:`, thân PEM khi điểm cắt 5 MB rơi giữa khối, `sig=`, `hf_`/`ghr_`/`xapp-`,
  webhook Slack; header `Cookie:`/`Authorization:` chỉ tính ở đầu dòng; không che `true/false/…`,
  `token.js:12:3`, `PWD=`, nhãn log `[com.apple.Authorization:authd]`. Giới hạn đã biết (không
  che): mật khẩu dính liền cờ một chữ (`mysql -pX`), giá trị cờ nằm ở dòng sau (`--token⏎X`).
- **Review vòng 5 (04/10) — sửa hồi quy của bản chống-che-quá-tay:** `Pwd=…` trong chuỗi kết nối
  ODBC/SQL Server lại được che (chỉ `PWD=/đường/dẫn` của shell được giữ); `Cookie:`/`Authorization:`
  giữa dòng (`curl -H "Cookie: …"`) che tới hết dòng; khoá mật khẩu/secret/PIN không bao giờ được miễn
  che kể cả giá trị toàn số; ngoại lệ nhãn log chỉ cho `com.apple.*`; giá trị trần không dừng ở `&`;
  giá trị trong nháy hiểu nháy thoát (`"ab\\"cd"`) và JSON lồng thoát mà không sửa nội dung gói; thêm
  khối PGP private key; không che `signature: valid`, `auth_mode=password`, `tokenizer: loaded`.
  `tests/test_heal.py` gộp mọi ca của 5 vòng review thành bảng hồi quy PHẢI CHE / PHẢI GIỮ, và đo
  5 MB văn bản xấu hỗn hợp (< 10 s).
- Stderr Chrome riêng (`--enable-logging`) chưa vào gói: HyperFrames không mở cờ Chrome ra ngoài;
  output gộp của HyperFrames ở lần probe hỏng đã có trong `probe-error.txt`.

## 0.2.6 — 2026-10-03

Một skill duy nhất cho thư viện theme (bản trùng tên ở bộ skill khác trên máy đã bỏ). Mã engine,
render và mã thoát không đổi.

- **`video-theme-library` đọc catalog của trạm trước.** Skill tìm `THEME-LIBRARY.md` ở gốc trạm
  video (nơi thư viện sống theo từng đợt dựng của người dùng); trạm chưa có thì lùi về
  `docs/THEME-LIBRARY.md` của repo. Nghĩa vụ giữ thư viện còn sống áp cho catalog đang dùng.
  Nội dung `docs/THEME-LIBRARY.md` không đổi. Nhánh này viết khi 0.2.5 còn chờ gộp; 0.2.5 đã gắn
  tag trước nên mục này thành bản riêng. Adapter `.claude/skills` + `.agents/skills` đã sinh lại.

## 0.2.5 — 2026-10-02

Rào cho bước render (P1-24). Mac mini 02/10/2026: Hot AI 18:00 hỏng sau 42 phút — `page.goto …
Navigation timeout of 60000 ms` ở frame 0, ba lần thử, mọi project và cả bản HyperFrames mới nhất
đều hỏng, Chromium/puppeteer mở cùng trang bình thường; **khởi động lại máy là hết**. Lỗi môi
trường, không phải lỗi repo — nhưng pipeline chỉ biết sau 40 phút agent + TTS, và thông báo lỗi
khuyên `doctor --hf`, tức chỉ sai hướng.

- **Lệnh mới `video-studio probe [--timeout 30] [--json]`** (`video_studio/probe.py`): render thật
  một trang 320×180 dài 0,5 s, không tài nguyên ngoài (không font web, không GSAP từ CDN), timeline
  giả tối thiểu (thiếu nó engine chờ 45 s). Đo trên Windows: 7–9 s kể cả khởi động npx. Quá giờ hoặc
  `Navigation timeout` ⇒ mã 1, lỗi mở đầu `RENDER_STUCK:` + "khởi động lại máy rồi chạy lại", giết
  **cả cây** tiến trình (npx → node → Chrome). Hỏng kiểu khác ⇒ mã 1 kèm đuôi log + `doctor --hf`.
  Thiếu `npx` ⇒ mã 3. Không in traceback: hỏng của phép thử là kết quả đo.
  **Làm ấm NGOÀI trần giờ** (`warm_up`): `npx hyperframes@<bản> --version` + `browser ensure` nếu
  `doctor` không thấy Chromium, mỗi bước trần 600 s; hỏng ⇒ mã 3 — lượt đầu sau nâng bản ghim /
  xoá cache không bị gọi nhầm là "kẹt". `Navigation timeout` chỉ tính khi render thử HỎNG.
  Làm ấm chạy qua Popen + giết cả cây khi quá giờ (`subprocess.run` treo trên Windows khi node
  cháu giữ pipe). `docs/CONTRACT.md` ghi rõ `--timeout` chỉ đo phần render.
- **`render_project`**: MỌI lần thử chết vì `Navigation timeout` ⇒ lỗi `RENDER_STUCK:` nói thẳng
  "khởi động lại máy" (kèm `video-studio probe` để kiểm nhanh); hỏng lẫn lộn giữ lời khuyên cũ.
- `docs/CONTRACT.md` §1: tên `RENDER_STUCK:` trong mã 1 và hợp đồng của `probe`. README, trang
  giới thiệu: thêm dòng `probe` vào bảng lệnh.
- **Bên gọi**: agent-marketing-studio 1.1.8 chạy `probe` trước bước nghiên cứu của ba runner tin.

## 0.2.4 — 2026-10-01

ffmpeg phải **đủ bộ lọc chữ**, không chỉ có lệnh. Trên Mac mini (01/10/2026), `brew install
ffmpeg` theo INSTALL cũ cho bản Homebrew core đã bỏ libfreetype + libass ⇒ không có `drawtext`,
`subtitles`, `ass`; `doctor` vẫn PASS, `edit` đốt phụ đề hỏng, và runner truyện của
marketing-studio (dùng chung ffmpeg) chết ở bước dựng video sau 7 giờ đọc. Render bản tin
(HyperFrames) không đổi.

- **INSTALL**: macOS cài `ffmpeg-full` thay `ffmpeg` (INSTALL.md bảng công cụ + lệnh `brew`,
  docs/INSTALL.md, GUIDE, START-HERE); giải thích keg-only. Bảng ghi rõ "bản có libfreetype +
  libass".
- **Dò ffmpeg**: `FFMPEG_DIR` → (macOS) keg `/opt/homebrew/opt/ffmpeg-full/bin` → `PATH`. Keg thắng
  bản core trên `PATH`, không cần symlink hay sửa `PATH`.
- **`doctor`**: dòng mới `ffmpeg-filters` đọc `ffmpeg -hide_banner -filters`, đòi `drawtext`,
  `subtitles`, `ass`. Thiếu là **WARN** (render bản tin không cần) kèm lệnh cài; mã thoát không
  đổi.
- **`edit`**: cần đốt phụ đề mà ffmpeg không có `subtitles` ⇒ **mã 3 ngay**, trước khi cắt/ghép
  đoạn nào (`edit/render.py: require_filters`); `--no-subtitles` vẫn chạy.
- **CI job `ffmpeg`** (Windows + macOS): cài đúng bản INSTALL dạy (keg KHÔNG thêm vào `PATH`), rồi
  kiểm bộ lọc + đốt phụ đề thật; `VIDEO_STUDIO_REQUIRE_FFMPEG=1` biến skip thành đỏ.
- **Nâng cấp máy Mac đang chạy**: `brew install ffmpeg-full`; gỡ symlink tạm
  `~/.local/bin/ffmpeg`/`ffprobe` nếu đã tạo; `video-studio doctor` phải có
  `[PASS] ffmpeg-filters`.

## 0.2.3 — 2026-09-30

Bản dọn theo báo cáo review repo 30/09, chỉ các mục rủi ro không/thấp. **Hành vi render, init và
trạm không đổi** trên Windows lẫn Mac; mã thoát của mọi lệnh giữ nguyên.

- **Tài liệu `init`:** `GUIDE.md`/`GUIDE.vi.md` và skill `video-routing` còn nói `init` tự nhận
  trạm có sẵn — sai từ 0.2.2. Viết lại đúng mã: trạm đã chọn (`VIDEO_STATION`,
  `studio.local.json` ghi `separate`) dùng luôn; `~/.video` chỉ tình cờ có mặt thì `init` hỏi,
  `--yes`/không người là mã 2, nhận bằng `--mode separate`/`--station`/`--migrate`. Cổng
  `tests/test_docs_drift.py` thêm danh sách câu đã sai, cấm quay lại. `START-HERE.md` thêm hai
  dòng dưới `init --yes`: báo "máy đã có trạm video ở …" thì dùng `init --mode separate`.
- **Telemetry HyperFrames:** bước tắt telemetry dời lên **trước** `doctor` (`INSTALL.md` mục 7,
  trước là 7b) vì `doctor` gọi `npx hyperframes doctor`; các mục sau đánh lại số (doctor 8, bài
  mẫu 9, báo cáo 10, gỡ vướng 11). `doctor` thêm một dòng `[NOT_CHECKED] telemetry` in đúng lệnh
  `npx --yes hyperframes@<bản ghim> telemetry disable` — không gọi thêm lệnh nào, không đổi mã thoát.
- **Lời khuyên khi thiếu phụ thuộc render** (mã 3, không đổi): bỏ `pip install -e ".[voice]"` (hỏng
  khi chưa có bản clone repo giọng); nay trỏ `INSTALL.md` mục 5b, `pip install -e "<repo giọng>[engine]"`,
  và in đường thật khi thấy bản clone repo giọng cạnh repo này (như `doctor`).
- **CI:** `actions/checkout` v5.1.0 và `actions/setup-python` v6.3.0 (chạy Node 24), vẫn ghim SHA.
- **`.gitignore`:** thêm `.coverage`, `htmlcov/`, `.mypy_cache/`, `.ruff_cache/`,
  `templates/_seed/package-lock.json`.

## 0.2.2 — 2026-09-30

Bản vá sau lượt kiểm trên Mac mini (báo cáo MAC-REVIEW-FOR-WINDOWS). Máy Windows đã đặt
`VIDEO_STATION` không đổi hành vi.

- **`init` không còn tự nhận `~/.video` có sẵn** (sự cố lượt Mac 29/09). `~/.video` chỉ tình cờ
  mang dấu trạm thì `init` hỏi người dùng; với `--yes` hay khi không có người trả lời, nó in đường
  trạm cũ rồi thoát mã 2 và không ghi gì. Nhận trạm đó phải bằng `--mode separate`,
  `--station <thư mục>` hoặc `--migrate`. `--yes` giữ đúng nghĩa: embedded, `<repo>/workspace/`.
  Trạm đã chọn (biến `VIDEO_STATION`/`VIDEO_ROOT`, hoặc `studio.local.json` ghi `separate`) vẫn
  dùng luôn không hỏi; `studio.local.json` ghi `separate` nay thắng một `~/.video` tình cờ có mặt.
- **Khối `engine` của JSON kết quả (P2-17):** `engine.voice_studio` nay là bản **hợp đồng** của
  repo giọng (`API_VERSION`) ở cả `render` lẫn `narrate`, đúng nghĩa repo giọng tự trả; bản phát
  hành của gói giọng đi khoá mới `engine.voice_studio_version`. Trước đây `render` trả bản phát hành
  dưới cùng khoá. Bảng nghĩa từng khoá ở `docs/CONTRACT.md` §2.
- **`scripts/install-video-use.{ps1,sh}`** không còn đoán trạm là `$HOME/.video`: trạm do package
  phân giải (biến → `studio.local.json` → `<repo>/workspace/`), và lệnh gợi ý cuối cùng khớp chế độ
  cài. Cổng `tests/test_ps1_portable.py` thêm luật chặn mọi script đoán trạm ở home.
- **`doctor`:** chưa cài repo giọng mà bản clone của nó nằm cạnh repo này (cùng thư mục cha, tên gì
  cũng được, nhận bằng nội dung) thì dòng `voice-studio` in sẵn lệnh `pip install -e "<đường>[engine]"`.
- **Tài liệu:** clone vào `<thư mục cha>` người dùng chọn thay cho đường cứng; repo giọng là anh em
  cùng thư mục cha (`INSTALL.md` mục 4, 5b); bước tắt telemetry của HyperFrames
  `npx --yes hyperframes@<bản ghim> telemetry disable` (mục 7b, P2-18); mọi chỗ nói `browser ensure`
  ghi rõ dạng `npx --yes hyperframes@<bản ghim> browser ensure` — đó là lệnh của HyperFrames, CLI
  repo này không có lệnh con `browser` (P2-2); `package.json` của project không quyết bản render,
  `station.json` mới quyết (P3-2); bảng nền tảng ghi macOS arm64 đã render thật bài mẫu (dòng macOS
  của `samples/news-mini/EXPECTED.md`, PR #3).

## 0.2.1 — 2026-09-29

Bản vá tài liệu để một agent trên Mac Apple Silicon mới tinh tự cài được theo `INSTALL.md`, không
biến môi trường nào (chế độ embedded).

- **macOS trong `INSTALL.md`, `START-HERE.md`, `docs/INSTALL.md`:** tạo venv bằng `python3.12`
  (`python3` của Mac mới là 3.9, dưới mức tối thiểu); điều kiện trước cho Mac mới — Xcode Command
  Line Tools, Homebrew do người dùng tự cài (agent không chạy lệnh tải-rồi-chạy), `/opt/homebrew/bin`
  trên `PATH`, `brew install python@3.12 node ffmpeg git`; kiểm biến và `PATH` bằng
  `zsh -lic 'echo $…'` vì shell của agent không nạp `~/.zshrc`. Lần render đầu cần mạng (HyperFrames,
  Chromium, CDN), và bản HyperFrames đang ghim (0.8.54) chưa render gì trên arm64.
- **Một đường cài lồng tiếng duy nhất** (mục 5b mới của `INSTALL.md`): clone `agent-voice-studio`
  cạnh repo này, `pip install -e "../agent-voice-studio[engine]"` vào chính `.venv` của repo video,
  `voice-studio init --yes`, rồi tạo giọng mặc định bằng `make-profile --instruct … --set-default`.
  Bỏ câu "cài vào venv của trạm giọng" ở `docs/INSTALL.md` và trang web, vốn mâu thuẫn với
  `INSTALL.md`. Thiếu bước giọng mặc định thì bài mẫu dừng vì chưa có profile — trước đây tài liệu
  không nói.
- **Bài mẫu `news-mini`:** dòng Windows trong `EXPECTED.md` có số đo thật (HyperFrames 0.8.54,
  113 s, 51,05 s / 24,93 s), đo bằng một bản cài mới theo đúng mục 5b.
- **`INSTALL.md` mục 6:** máy đã có trạm `~/.video` thì `init --yes` tự nhận trạm đó — agent phải
  đọc dòng `station` của `doctor` và hỏi trước khi render thử vào trạm đang chạy lịch.

## 0.2.0 — 2026-09-29

Chuẩn hóa để chạy như nhau trên Windows và macOS, cài được bằng một lời nhờ agent.

- **Trạm mặc định nằm trong repo.** Không đặt biến nào thì trạm là `<repo>/workspace/` (Git bỏ
  qua cả thư mục), kể cả trước khi `video-studio init` tạo nó. Bỏ tầng đoán `~/.video`: máy dùng
  trạm ngoài chọn tường minh bằng `VIDEO_STATION` hoặc `init --station DIR`. Bản cài wheel không
  có repo thì mọi lệnh cần trạm dừng mã 3 và chỉ cách chọn trạm.
- **Trạm giọng không bị đoán.** `VOICE_STATION` → `OMNIVOICE_DIR` → trạm mà repo giọng cài cùng
  venv đã được chọn; không có gì thì là "chưa có trạm giọng".
- **Bài mẫu `samples/news-mini/`** — bản tin hai cảnh, giọng ghim hạt giống, kèm `EXPECTED.md`
  (lệnh chạy, tên file ra, bảng số đo theo máy) và test không cần mạng.
- **CI** chạy trên mọi nhánh, ma trận Windows + macOS × Python 3.10 / 3.12 / 3.13, action ghim
  theo SHA commit.
- **Skill không còn được chép vào trạm.** `init` thôi chép 24 skill vào `<trạm>/.claude/skills` +
  `.agents/skills` và thôi ghi `skills-lock.json`. Gốc repo có adapter `.claude/skills/` và
  `.agents/skills/` (sinh bằng `scripts/build_host_adapters.py`, `--check` báo lệch) trỏ về skill
  gốc trong `skills/` — một nguồn, `git pull` là có bản mới. Trạm cũ: `init --station DIR --migrate`
  gỡ bản đã chép cùng file khoá (dời vào nhật ký, `--undo` trả về), skill riêng của người dùng giữ.
- **`video-studio uninstall`** — chỉ gỡ thứ bộ cài đã đặt (skill bản cũ đã chép nếu chưa sửa, liên kết
  repo → trạm, `.env` chưa điền, hook pre-commit của chính nó), dời vào nhật ký của trạm thay vì
  xoá; trạm và mọi project giữ nguyên. `--dry-run` in kế hoạch.
- **`doctor` có mức `NOT_CHECKED`** cho thứ chưa kiểm được (chạy `--offline`, thiếu npx) và cho
  `render` — doctor không tự render, nên không để một bảng toàn PASS nói thay. Nhãn người đọc
  đổi thành `PASS` / `WARN` / `FAIL` / `NOT_CHECKED` / `SKIP`; JSON thêm danh sách `not_checked`.
- **Cài bằng một lời nhờ agent:** `INSTALL.md` ở gốc repo là hướng dẫn dành cho agent (Windows và
  macOS, hỏi trước khi cài phần mềm, không tải-rồi-chạy, báo nguyên văn từng dòng `doctor`) kèm
  prompt copy-dán tiếng Việt và tiếng Anh; README và START-HERE chép đúng prompt đó.
- `AGENTS.md` (hướng dẫn chung cho mọi agent) với `CLAUDE.md` / `GEMINI.md` là con trỏ, và
  `hosts/` cho Claude Code, Codex, Antigravity, Claude Desktop — nói rõ đường nạp skill nào đã
  chạy, đường nào chưa kiểm.
- Trang web `/install/`: chọn ứng dụng AI, dán prompt (chép nguyên văn từ `INSTALL.md`), đọc nhãn kiểm tra.
- `START-HERE.md` và nhật ký thay đổi này.

## 0.1.0 — 2026-09-22

Bản công khai đầu tiên.

- Lệnh `video-studio`: `init` (hai chế độ `embedded` / `separate`, `--migrate`, `--undo`,
  `--dry-run`), `doctor`, `render`, `edit`, `preview`, `narrate`, `export`, `import`, `backup`,
  `migrate`, `update`.
- Hợp đồng gọi từ chương trình khác: mã thoát 0 / 1 / 2 / 3 và một dòng JSON cuối stdout
  ([CONTRACT.md](docs/CONTRACT.md)), phủ cả `doctor` và lỗi nạp lệnh.
- `render` theo template bản tin `news`, `news-weekly`, `topstory`, `repo-today` từ một spec JSON;
  thương hiệu bắt buộc khai trong spec (thiếu là mã 2).
- HyperFrames ghim bản `0.8.54`, render khai `-q standard` tường minh; `doctor --check-updates`
  chỉ báo, không tự nâng.
- 21 skill HyperFrames chưng cất (thân tiếng Việt, ghi nguồn và hash đối chiếu upstream) cùng 3
  skill riêng: `video-routing`, `video-edit`, `video-theme-library`.
- Cổng chống ghi thoát khỏi `--out` độc lập hệ điều hành, chịu được hai cây trên hai ổ đĩa khác
  nhau trên Windows.
- CI Windows + macOS, và một job riêng so hash skill với manifest upstream.
