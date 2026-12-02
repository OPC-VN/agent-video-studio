---
name: video-library
description: "Find a video style, effect or asset: look up, choose, advise on, reuse or save small video building blocks - layouts and templates, motion references (Prompt Motion), effect components and presets, GSAP recipes, lyric typography A/B/C and line icons, seekable ink line-art characters, still-photo ambient overlays (sun rays, lens flare, dust, fireflies), online library links. Station catalog first, otherwise the repo catalog; check provenance, rights and evidence; save reusable patterns only where writing is allowed. Not for running the whole video process (video-routing), learning a sample video (video-mimic), rendering, narration or footage editing."
metadata:
  version: "0.14.0"
  author: agent-video-studio
---

# Tìm thành phần trước, sáng tác sau

Skill chính thứ ba của bộ video: thư viện thành phần nhỏ. `video-routing` dẫn quy trình và gọi skill này ở bước chọn
phong cách; `video-mimic` học video mẫu rồi gửi pattern về đây. Skill này **tìm và giữ** thành phần, không dựng video.

## Catalog nào là nguồn sự thật — tìm theo thứ tự

1. **Catalog của trạm:** `THEME-LIBRARY.md` ở gốc trạm video (trạm = `VIDEO_STATION`, hoặc
   `studio.local.json`; `video-studio doctor` in đường trạm đang dùng). Có file này thì **đó là nguồn duy nhất** —
   trạm là nơi thư viện sống và lớn lên theo từng đợt dựng.
2. **Không có catalog ở trạm** → lùi về `docs/THEME-LIBRARY.md` trong repo (bản gốc dùng chung).

Đọc file đó — **không làm theo trí nhớ**, vì thư viện đổi theo từng đợt dựng. Không trộn hai catalog trong cùng một
video, và **không sửa catalog khi chỉ đang tra**.

Đọc [phong cách và chuyển động kể chuyện](references/cinematic-storytelling.md) khi cần khóa phong cách phim, cắt theo hành động, nối bảng hoặc dùng cảnh 3D cùng đồ họa 2D.

## Bảng tình huống tìm kiếm

| Cần tìm | Mở | Lệnh / bộ lọc |
|---|---|---|
| layout, template theo vai trò cảnh và tỷ lệ | catalog ở trên (§1 bảng chọn nhanh) | đọc catalog; `--layout` |
| cách chuyển động cho từng beat | [Prompt Motion INDEX](assets/prompt-motion/INDEX.md) | `python scripts/motion_find.py --role explain --ratio 16:9` |
| hiệu ứng, component, preset có sẵn | [library-map.md](references/library-map.md), [effect-sources.md](references/effect-sources.md) | `python -m video_studio.effect_library --q "tu khoa" --kind component` |
| chữ chạy theo lời, icon nét vẽ, phổ âm thanh | [lyric-video-effects.md](references/lyric-video-effects.md) | `--q lyric` |
| nhân vật, vật nét mực chuyển động thủ tục, tua được | [line-art-motion.md](references/line-art-motion.md) | `--q line-art` |
| ảnh tĩnh có tia nắng, lens flare, bụi, đom đóm | [photo-ambient-effects.md](references/photo-ambient-effects.md) | `--q "sun rays"` |
| phong cách phim cả bộ (sách tranh, bảng phấn, giấy cắt, sơ đồ nét, 3D mô hình…) | [film-styles.md](references/film-styles.md) | `video-studio styles list --category "line"`; dựng thành phim: kit `animated-film` của `video-kit` |
| mẫu bố cục, chuyển cảnh, chữ, ý → hình cho vlog và video dạy học (kit `vlog`) | [pattern-index.md](assets/vlog-catalog/pattern-index.md), [library-contract.md](assets/vlog-catalog/library-contract.md) trong `assets/vlog-catalog/` | đọc chỉ mục mã mẫu trước, mở đúng file chủ đề |
| công thức GSAP (draw, morph, split text, flip…) | [gsap-recipes.md](references/gsap-recipes.md) | `--q gsap` |
| prompt, asset, thư viện online, nguồn mới | [effect-sources.md](references/effect-sources.md) | thẻ liên kết `reference_only` |

Đừng đọc thẳng `index.json` (≈1,8 MB): lọc bằng `motion_find.py` (mỗi entry một dòng: mã `PM-*`, ý chính, link nguồn,
file). Lọc vai trò và fullscreen/panel trước, rồi xếp theo `ratio_fit` của tỷ lệ đầu ra; không loại mẫu ngang chỉ vì
cần dựng dọc. Đưa mã, tên và link nguồn vào đề xuất phân cảnh. Kết quả máy tìm chỉ là metadata: nêu ID, nguồn, quyền,
mức kiểm và giới hạn; link không phải quyền sao chép; `pass` là khai báo, không thay kiểm chứng.

## Skill engine và máy tạo nội dung được gọi

Thư viện chọn thành phần; dựng thì chuyển:

| Việc sau khi chọn | Skill |
|---|---|
| viết composition HyperFrames từ thành phần đã chọn | `hyperframes` |
| khối dựng sẵn có tên (CRT, glitch, chart, terminal…) | `hyperframes-registry` |
| luật chuyển động, blueprint, runtime GSAP/Lottie/Three.js | `hyperframes-animation` |
| motion graphic ngắn không lời (count-up, lower-third, logo) | `motion-graphics` |
| ảnh, âm thanh, SFX, cue | `media-use` |
| cảnh quay sinh bằng máy (b-roll, cảnh minh hoạ) | `video-scene-generation` |
| infographic tĩnh hoặc động | `infographic-production` |

## Template tin tức không đi qua thư viện motion

Các template `news`, `news-weekly`, `topstory` và `repo-today` của `video-studio render` tự dựng bố cục và chuyển động;
chúng **không** đọc catalog layout hay thư viện motion ở trên. Muốn áp motion từng cảnh thì dựng project HyperFrames
tuỳ biến (`index.html` + `assets/`) rồi `video-studio render --project-dir <thư mục> --out <thư mục ra>` (kiểm
`check --strict`, render bằng engine ghim trên bản chép cô lập; project có `.npmrc`, `package.json` hay `node_modules/`
bị từ chối, mã 2). Top Story ảnh phải: [topstory-image-right.md](references/topstory-image-right.md).

## Quy trình bốn bước

1. **Phân loại từng đoạn nội dung theo việc nó làm.** Loại mở và giữa: mở màn/hook · con số chủ đạo · N điểm ·
   quy trình/chuỗi sự kiện · so sánh A-B · xếp hạng. Loại khác: phát ngôn · demo/clip nguồn · cảnh báo · chốt hạ ·
   kết + kêu gọi.
2. **Tra bảng chọn nhanh** (§1 của catalog) → template **tier cao nhất** khớp việc đó VÀ khớp tỷ lệ khung (16:9 hay
   9:16 — hai cột khác nhau). Tier `NEW` mới có mô tả, chưa có code: dựng theo mô tả rồi ghi nguồn code vào catalog.
3. **Chọn một hệ màu theo thương hiệu** (§9 nếu có), **không trộn hai hệ** trong một video.
4. **Tuân luật cứng** (§6). Vi phạm luật cứng là video **hỏng**, không phải video xấu.

Với lyric video và ảnh tĩnh có lớp phủ, sau layout mở reference chuyên đề ở bảng trên; không tự thêm style ngoài bộ
người dùng đã duyệt.

## Ba luật hay bị quên nhất

- **Cấm lặp vô hạn** (`repeat: -1`): tiến trình render phình tới khi chết, sau vài phút chứ không ngay.
- **Tái lập được:** phần tử định thời có `data-start`/`data-duration`; timeline `paused` đăng ký vào
  `window.__timelines`; không `Date.now()`, không `Math.random()`.
- **Ghim một bản engine.** Xem trước và render thật phải cùng một bản.

## Reference — khi nào đọc

| Reference | Khi nào đọc |
|---|---|
| [library-map.md](references/library-map.md) | chưa biết loại thành phần nằm đâu, tìm bằng trục nào |
| [search-cli.md](references/search-cli.md) | chạy máy tìm, `capture`/`materialize`, gặp mã thoát 1/2/3 |
| [effect-sources.md](references/effect-sources.md) | cần nguồn, quyền, cách tiếp nhận nguồn mới |
| [library-upkeep.md](references/library-upkeep.md) | dựng xong pattern dùng lại được, định ghi catalog |
| [template-contract.md](references/template-contract.md) | dùng template nhiều file |
| [gsap-recipes.md](references/gsap-recipes.md), [gsap-core-draw.md](references/gsap-core-draw.md) | dùng công thức GSAP |
| [lyric-video-effects.md](references/lyric-video-effects.md) | chữ lyric, icon nét vẽ, phổ âm thanh |
| [line-art-motion.md](references/line-art-motion.md) | nét mực thủ tục |
| [photo-ambient-effects.md](references/photo-ambient-effects.md) | lớp phủ ảnh tĩnh |
| [film-styles.md](references/film-styles.md) | chọn phong cách phim, hoặc người dùng nhắc «phong cách lemo» |
| [hyperframes-port.md](references/hyperframes-port.md) | chuyển một cảnh demo (canvas, three.js, SVG, `window.render(t)`) sang composition HyperFrames render tất định |
| [topstory-image-right.md](references/topstory-image-right.md) | Top Story ảnh phải |
