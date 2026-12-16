# video-story-telling — kit kể chuyện có diễn xuất và đồ họa

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

**Khi nào dùng:** một tin, câu chuyện hoặc khái niệm cần diễn giải thành phim có nhân vật, sự việc và hệ quả.
**Engine:** `hyperframes`, GSAP cho giải thích trực quan, Three.js cho diễn xuất có chiều sâu và tương tác.

## 1. Nguồn gốc và quyền

Dùng nội dung và tài sản được phép. Ví dụ đi kèm tự vẽ bằng Canvas, dùng texture giấy tính từ seed và tự tạo các lớp âm bằng mã. Lưu nguồn, quyền, cách dùng của từng asset thật, kể cả ảnh, font, mẫu giọng, nhạc, âm tạo sinh và tài liệu nghiên cứu.

## 2. Bất biến sáng tạo

Lời kể liền mạch. Mỗi shot có một hành động chính nhìn thấy được. Camera giữ hướng trước và sau điểm cắt. Vật quan trọng có một mã xuyên nhân vật, lớp diễn và lớp minh chứng. Tập kể chuyện toàn khung. Chữ chỉ xuất hiện khi thuộc cảnh hoặc giúp đọc nội dung tại thời điểm đó.

Chọn `style.id` từ [mười hai mẫu 20 giây của kit](../../video-library/references/cinematic-storytelling/style-catalog.md), [27 hướng tham khảo theo loại câu chuyện](../../video-library/references/cinematic-storytelling/style-shortlist.md) hoặc theo brief. Nếu brief để mở hoặc người dùng muốn so nhiều hướng, dùng [quy trình đề xuất và dựng mẫu](video-story-telling/style-pitch.md) trước phim dài. Dùng [công thức chuyển động](../../video-library/references/cinematic-storytelling.md) để chốt bóng dáng, độ sâu, màu và chất liệu trước khi animate.

## 3. Hợp đồng câu chuyện và thay thế

| Thay theo tập | File | Cách điền |
|---|---|---|
| Luận đề, cast, giọng và style | [brief.md](../assets/video-story-telling/brief.md) | Dữ kiện có nguồn, nhân vật hư cấu có đặc trưng quan sát được. |
| Chuỗi câu và phân cảnh | [storyboard.md](../assets/video-story-telling/storyboard.md) | Lời kể trước, tách theo `line_id`; bản dài 5–7 phần, các đoạn ngắn được rút về số hành động cần minh họa. |
| Bản đồ âm | [audio.md](../assets/video-story-telling/audio.md) | Đặt mục đích nghe, nguồn, cue, khoảng lặng, phương án tạo, stem và quyền. |
| Lệnh giao agent | [prompt.md](../assets/video-story-telling/prompt.md) | Đọc theo bước. Dùng đầu ra đã khóa của bước trước. |
| Bảng chọn phong cách và mẫu | [style-pitch.md](video-story-telling/style-pitch.md) | So các hướng trên một cảnh. Ghi ảnh, clip thực tế và mã đã chọn. |
| Hồ sơ máy đọc | [production-profile.example.json](../assets/video-story-telling/production-profile.example.json) | Dùng mốc khung nguyên, ID cast, đạo cụ, câu, shot và cue. |

## 4. Thời gian và khung hình

Khung ngang 16:9, từ 15 đến 240 giây theo [kit.json](../assets/video-story-telling/kit.json). Mẫu kỹ thuật chạy 1280 × 720 ở 30 fps, dài 18 giây. Tập dài ưu tiên 1920 × 1080 nếu máy đủ. Mốc kỹ thuật lấy từ file thoại và hình encode. Phiên bản dọc cần storyboard và kiểm bố cục riêng.

## 5. Yêu cầu vật liệu

Một đề bài, đối tượng xem, nguồn kiểm, thương hiệu nếu cần theo spec, tài liệu được phép và những giới hạn về giọng/hình/âm. Khi tự thiết kế giọng, agent chọn giọng qua từ khóa theo tuổi, thái độ, ngôn ngữ, nhịp và phát âm, rồi lưu engine, phiên bản, mẫu và seed nếu có. Khung tĩnh là bước tùy chọn cho cast, style, bối cảnh hoặc cú cắt mới. Dữ liệu sản xuất lưu ở trạm.

## 6. Kiểm duyệt

Chạy `video-studio doctor --json`, dùng bản cụ thể của HyperFrames, render qua `video-studio render`. Mở [ví dụ và lệnh dựng lại](../assets/video-story-telling/paper-shadow-theatre/README.md). Xem trước/sau điểm cắt và tiếp xúc tay–vật. So hàng trước khi hạt tới với khung hạt chạm. Nghe tên, mã, âm lượng lời và âm bị lặp. Ghi rõ kiểm tự động và đoạn người dùng đã duyệt. Chỉ ghi sổ tập sau nghiệm thu.

## 7. Tập cũ và tài sản kế thừa

Sổ ở `<ô library>/kits/video-story-telling/episodes.jsonl`, thông số riêng trong `kit.local.json`, hồ sơ cast/style/âm dùng lại trong `shared/`. Mỗi tập ghi tập nguồn, ID tài sản, style, phiên bản, giới hạn quyền và ghi chú cho lần sau. Dùng lại giọng, nhân vật và âm đã duyệt với quyền tương ứng. Học từ mẫu bên ngoài qua `video-mimic`.
