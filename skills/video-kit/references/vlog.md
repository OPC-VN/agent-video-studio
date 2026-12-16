# Kit `vlog` — video kể chuyện / giảng dạy: người hoặc avatar + màn hình + hoạt hoạ

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

**Khi nào dùng:** chuỗi video giảng dạy, chia sẻ cộng đồng, vlog kiến thức hoặc kể chuyện có người dẫn (hoặc avatar), xen quay màn hình và hoạt hoạ; tập mới của một chuỗi vlog đã có. **Engine:** `hyperframes` (dựng), `video-edit` (cắt footage thật), `voice-routing` (giọng). Kit này thiết kế rồi giao dựng; nó không tự dựng.

Cách làm một tập, từ lời thoại + clip thô + ý tưởng ra storyboard có mã mẫu, manifest tài nguyên và khung hình chính đã duyệt, nằm ở [vlog-design.md](vlog/vlog-design.md) (bảy bước, luật cứng, gotchas). Chi tiết từng bước ở [workflow.md](vlog/workflow.md); ví dụ điền sẵn ở [example-storyboard.md](vlog/example-storyboard.md). Thư viện mã mẫu (bố cục LY, chuyển cảnh TR, hình VO, chuyển động MO, chữ TX, infographic IG, ý → hình ST/RC, âm thanh AU) nằm ở `video-library/assets/vlog-catalog/`; đọc `pattern-index.md` trước.

## 1. Nguồn gốc và quyền

- Thư viện mẫu học từ 5 video mẫu và mở rộng qua `video-mimic` (gói mẫu + `library-merge.md`); chỉ lấy ngữ pháp (vị trí, nhịp, kiểu chuyển), không chép hình, người, giọng, nhạc của video mẫu.
- Hình vẽ và vật thể tự làm hoặc lấy nguồn mở có giấy phép ([asset-sourcing](../../video-library/assets/vlog-catalog/asset-sourcing.md)).
- Không bịa cảnh quay thật. Không có clip người thì dùng avatar có lời đồng ý trong hồ sơ (`avatar-create`) hoặc bố cục không người, và ghi rõ.
- Tải hay tạo tài nguyên, gọi dịch vụ tạo ảnh là thao tác ra ngoài: chỉ khi người dùng cho phép trong phiên.

## 2. Bất biến sáng tạo

Giữ qua các tập để chuỗi nhận ra được: bộ bố cục LY dùng cho từng chế độ, họ icon và phong cách nhân vật, font có đủ dấu tiếng Việt, kiểu chữ động TX, cặp chuyển cảnh TR giữa chế độ, bảng màu kênh. Kênh có `channels/<kênh>/STYLE-GUIDE.md` thì luật kênh thắng thư viện chung. Đối chiếu bằng mã trong `pattern-index.md` và `STORYBOARD.md` của tập trước, không bằng mô tả cảm tính.

## 3. Hợp đồng câu chuyện và thay thế

Một tập = chuỗi beat (một ý người xem phải hiểu, 1–3 câu, khoảng 6–15 s), mỗi beat một chế độ hình: **P** người toàn khung · **PA** người + hoạt hoạ/slide · **A** hoạt hoạ · **S** màn hình · **PS** người + màn hình. Đổi theo tập: lời thoại, clip, số liệu, ảnh, tiêu đề, chương. Giữ theo chuỗi: cặp mã bố cục, intro, outro, logo, nhạc nền. Đầu ra cuối của mỗi tập là một `STORYBOARD.md` theo `assets/vlog/storyboard.md`.

## 4. Thời gian và khung hình

16:9 mặc định, 1920×1080. Video dài 60 s đến khoảng 15 phút. Nhịp kiểm bằng `python skills/video-kit/scripts/pace_check.py <pacing.md> --profile presenter|animation` (tỉ lệ người, cảnh liền cùng bố cục, độ dài cảnh, khoảng đổi chế độ, hở/chồng thời gian); thoát 0 đạt, 1 lỗi nhịp, 2 không đọc được bảng. Mốc thời gian storyboard là ước lượng, căn lại sau khi có audio thật.

## 5. Yêu cầu vật liệu

Lời thoại, clip thô (người nói, màn hình, nền), avatar đã có lời đồng ý nếu thiếu clip người, nhạc và SFX có quyền. Khuôn điền: `assets/vlog/` (`brief.md`, `clip-inventory.md`, `beat-sheet.md`, `pacing.md`, `storyboard.md`, `scene-card.md`, `asset-manifest.md`). Dữ liệu tập (lời thoại, clip, khung hình) nằm trong project của trạm, không ghi vào repo.

## 6. Kiểm duyệt

- `pace_check.py` thoát 0 (hoặc cảnh báo có lý do); `python skills/video-library/assets/vlog-catalog/build_index.py --check` khi sửa thư viện.
- **Khung hình chính là cổng duyệt:** chưa có người dùng duyệt (trích nguyên văn) thì không dựng cả video.
- Manifest tài nguyên không dòng thiếu nguồn hay giấy phép; báo rõ phần chưa kiểm (chưa nghe audio, chưa render đủ).
- Sau khi video dài đã giao: hỏi người dùng có muốn đóng gói thành short 9:16 không, kèm ít nhất 3 ý tưởng cắt; đồng ý thì chuyển `video-long-to-shorts`.

## 7. Tập cũ và tài sản kế thừa

- Sổ tập: `<ô library>/kits/vlog/episodes.jsonl`; mỗi tập ghi mã bố cục đã dùng, intro/outro, nhạc, giọng, avatar.
- Tham số riêng của chuỗi (tên kênh, giọng, avatar): `<ô library>/kits/vlog/kit.local.json`.
- Dùng chung giữa các tập: `<ô library>/kits/vlog/shared/` (intro, outro, logo động, nhạc nền, họ icon). Lấy lại bằng cách chép file vào `assets/` của project mới và ghi vào `asset-manifest.md`.
- Tập mới đọc `STORYBOARD.md` và `pacing.md` của tập trước để giữ cặp mã bố cục và nhịp chế độ; đổi nội dung, không đổi ngữ pháp hình.
