# Bản đồ thư viện: loại thành phần × cách tìm

Đọc khi cần biết một loại thành phần (layout, motion, hiệu ứng, preset chữ, nét mực, lớp phủ ảnh, hiệu ứng bản đồ,
chuẩn khung dọc) nằm ở đâu và tìm bằng bộ lọc nào, trước khi mở reference chi tiết. Đường trong dấu code tính từ gốc
plugin; link chỉ trỏ file trong skill này.

## Mục lục

- [Loại thành phần](#loại-thành-phần)
- [Bốn trục tìm](#bốn-trục-tìm)
- [Thành phần nằm ở skill khác](#thành-phần-nằm-ở-skill-khác)

## Loại thành phần

| Loại (`kind`) | Có gì | Ở đâu | Tìm bằng |
|---|---|---|---|
| layout, template | layout theo vai trò, tỷ lệ, tier | `THEME-LIBRARY.md` của trạm; thiếu thì `docs/THEME-LIBRARY.md` | đọc catalog; `--layout` của máy tìm |
| thẻ motion (`reference`) | 240 thẻ Prompt Motion `PM-*`, có nguồn và trạng thái kiểm | [Prompt Motion](../assets/prompt-motion/INDEX.md) | `python scripts/motion_find.py --role … --ratio …` |
| hiệu ứng, component, preset | 30 mục `VE-*` của catalog repo (`reference` 16, `preset` 9, `component` 5) | `assets/effect-library/entries.json`; nguồn: [effect-sources.md](effect-sources.md) | `python -m video_studio.effect_library --q … --kind …` |
| phim kể chuyện | Kịch bóng giấy, cắt theo vật, đường nối nhấn đích khi tới, điểm tiếp xúc | [cinematic-storytelling.md](cinematic-storytelling.md) | tra slug `paper-shadow-theatre` tại reference này |
| công thức GSAP | draw, morph, motion path, split text, flip, ease, scramble, seek-check | `assets/gsap-recipes/`; [gsap-recipes.md](gsap-recipes.md), [gsap-core-draw.md](gsap-core-draw.md) | máy tìm, `--q gsap` |
| template nhiều file | contract, materialize vào project | [template-contract.md](template-contract.md) | `python -m video_studio.effect_library materialize-template --id … --into …` |
| chữ lyric, icon nét vẽ, phổ âm thanh | preset A/B/C, `soft-rise`/`focus-in`, motion families, script ink, audio visualizer | [lyric-video-effects.md](lyric-video-effects.md), `assets/lyric-video-effects/` | máy tìm, `--q lyric` |
| nét mực thủ tục | nhân vật đi bộ, vật treo theo gió, cảnh mực ngày–đêm, tua được | [line-art-motion.md](line-art-motion.md), `assets/line-art-motion/` | máy tìm, `--q line-art` |
| lớp phủ ảnh tĩnh | ambient painter, tia nắng góc, lens flare, bụi, đom đóm, envelope | [photo-ambient-effects.md](photo-ambient-effects.md), `assets/photo-ambient-effects/` | máy tìm, `--q "sun rays"`; xem trước: mẫu `effect-preview` của `video-studio render` |

## Bốn trục tìm

Máy tìm `python -m video_studio.effect_library` (gốc plugin) gộp catalog repo, Prompt Motion, nguồn distill và catalog
trạm khi có `--station`. Bốn trục thường dùng ứng với cờ có sẵn:

| Trục | Cờ | Ví dụ |
|---|---|---|
| loại | `--kind reference\|preset\|component` | `--kind component` |
| phong cách | `--q`, `--technique`, `--role` | `--q "nét mực"`, `--technique stroke` |
| tỷ lệ khung | `--ratio 16:9\|9:16\|1:1` (`--include-unknown-ratio` nếu cần) | `--ratio 9:16` |
| engine dựng | `--runtime` (khớp token runtime, không kiểm đã cài) | `--runtime hyperframes` |

Kết quả là thẻ tham chiếu kèm nguồn, quyền và mức kiểm; thẻ không phải bằng chứng đã render.

## Thành phần nằm ở skill khác

Các mục dưới đây chưa dời vào thư viện; ghi ở đây để tìm một chỗ.

| Thành phần | Ở đâu hiện nay | Ghi chú |
|---|---|---|
| hiệu ứng bản đồ đất nền (polygon phát sáng, đường đo, bán kính 5 phút) | `skills/video-kit/references/real-estate/land-plot/effects-map.md` | kit `real-estate` của `video-kit`, cách dựng `land-plot` |
| công thức hiệu ứng video vị trí bất động sản | `skills/video-kit/references/real-estate/location/effects-recipes.md` | kit `real-estate` của `video-kit`, cách dựng `location` |
| thư viện hiệu ứng bản đồ vệ tinh khung dọc | `skills/video-kit/references/real-estate/short-map/effect-library.md` | kit `real-estate` của `video-kit`, cách dựng `short-map` |
| chuẩn bố cục khung dọc 9:16 (vùng an toàn, phụ đề đáy, icon động) | `skills/video-long-to-shorts/references/vertical-layout.md` | chuẩn chung cho mọi short dọc |
