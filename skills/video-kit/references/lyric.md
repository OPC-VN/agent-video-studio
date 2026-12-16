# Kit `lyric` — lyric video từ một bản nhạc

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

**Khi nào dùng:** chuỗi lyric video, mỗi tập một bài hát: chữ chạy theo lời hát trên nền hình, ảnh tĩnh hoặc clip, giữ chung phong cách chữ và bố cục giữa các tập. **Engine:** `music-to-video` (dựng theo nhịp nhạc, nhánh lyric). Kit này chỉ trỏ: quy trình dựng nằm ở skill HyperFrames và ở `video-library`, không chép lại ở đây.

Đường đi một tập:

1. Đọc nhánh lyric của `music-to-video` và [lyric-workflow.md](../../music-to-video/references/lyric-workflow.md) (HyperFrames; chỉ đọc, không sửa). Khuôn storyboard: [storyboard-still.md](../../music-to-video/assets/storyboard-still.md) (ảnh tĩnh) và [storyboard-multishot.md](../../music-to-video/assets/storyboard-multishot.md) (nhiều cảnh/clip); chưa chọn hướng hình thì chuẩn bị cả hai.
2. Chọn kiểu chữ và hiệu ứng ở [lyric-video-effects.md](../../video-library/references/lyric-video-effects.md) của `video-library` (kiểu A/B/C, họ chuyển động, preset `soft-rise`/`focus-in`, phổ âm thanh, icon nét); ảnh tĩnh có tia nắng, bụi, đom đóm thì [photo-ambient-effects.md](../../video-library/references/photo-ambient-effects.md). Tra thư viện trước khi tự tạo hiệu ứng.
3. Có video mẫu muốn làm theo: học bằng `video-mimic`, rồi theo [lyric-reference-integration.md](../../video-routing/references/lyric-reference-integration.md) (mẫu → brief → treatment → storyboard → project lyric).
4. Kiểm tài sản khai báo bằng `video_studio/reference/lyric_guard.py` (kiểm tài sản khai báo; không chứng minh renderer dùng tệp nào, không tự render hay ghép âm thanh).

## 1. Nguồn gốc và quyền

Ghi quyền riêng cho từng thành phần: bản thu, sáng tác và lời, ảnh/clip, font, nhạc và SFX. Quyền chưa rõ thì ghi `unknown`, không công bố; cần tài sản nào thì làm rõ quyền hoặc thay tài sản đó. Lời chưa xác minh phải hiện rõ trạng thái và không được ghi như lời đã duyệt. Video mẫu chỉ cho cách kể và nhịp, không cho hình, người, giọng, nhạc của mẫu (`video-mimic`).

## 2. Bất biến sáng tạo

Giữ qua các tập: họ chữ và kiểu A/B/C đã chọn, preset chuyển động, vị trí khối lời, bảng màu, cách xử lý ảnh nền (ambient hay tĩnh), kiểu cover. Đối chiếu bằng `storyboard.md` và mã preset của tập trước.

## 3. Hợp đồng câu chuyện và thay thế

Một tập = một bài hát. Đổi theo tập: bản thu, lời (`lyrics.md`), cue (`cues.json`), ảnh/clip, cover. Giữ theo chuỗi: kiểu chữ, preset, bố cục, nhịp chuyển cảnh. **Cue giọng hát lấy từ bản thu, cùng mốc thời gian với audio**; không lượng tử hoá cue theo lưới nhịp cắt cảnh. Nhịp nhạc chỉ giúp chọn điểm cắt, không bắt buộc cho mọi lựa chọn sáng tạo.

## 4. Thời gian và khung hình

Theo độ dài bài hát; 16:9 mặc định, 9:16 cho bản dọc. Khoảng thời lượng và tỷ lệ trong `assets/lyric/kit.json` là khoảng cho phép chung, chưa đo trên mẫu; bài dài hơn thì ghi vào sổ tập. Cue dùng thời điểm của bản thu mới.

## 5. Yêu cầu vật liệu

Bản nhạc (hoặc audio trích), lời (tách trạng thái chữ và thời điểm), ảnh/clip của người dùng nếu có, font có đủ dấu tiếng Việt. Một project, một cây media: `source/`, `evidence/`, `provenance.json` (project theo video mẫu, như `lyric-reference-integration.md`) hoặc `provenance.md` (project lyric thường, như `lyric-workflow.md`), `lyrics.md`, `cues.json`, `media-ledger.md`, storyboard nằm trong project của trạm. Không cần tài sản nào cũng ra được video: chữ, hình khối, màu và chuyển động là đủ; ảnh và clip là phần thêm.

## 6. Kiểm duyệt

- Trình phương án và các khung/preview cần thiết; giữ quyết định đã được duyệt, không hỏi lại.
- Kiểm chất lượng trên video cuối (nghe, xem trọn), không chỉ kiểm tĩnh. `lyric_guard.py` chỉ kiểm tài sản khai báo.
- Khi người dùng chốt bản cuối hoặc trước khi kết thúc phiên lyric: tư vấn năm việc ở mục «Chốt bản cuối và bàn giao» của `lyric-workflow.md`, ghi rõ trạng thái video hiện tại.

## 7. Tập cũ và tài sản kế thừa

- Sổ tập: `<ô library>/kits/lyric/episodes.jsonl`; mỗi tập ghi bài hát, kiểu chữ và preset, ảnh nền, trạng thái lời, quyền.
- Tham số riêng: `<ô library>/kits/lyric/kit.local.json` (họ chữ, bảng màu, cover mặc định). Dùng chung: `<ô library>/kits/lyric/shared/` (font có quyền, nền, logo).
- Tập mới đọc `storyboard.md` và preset của tập trước để giữ phong cách; đổi lời, cue, ảnh. Tái tạo y hệt chỉ áp cho chuỗi của chính người dùng.
