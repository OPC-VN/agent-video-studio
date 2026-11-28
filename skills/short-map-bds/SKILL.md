---
name: short-map-bds
description: "Build Vietnamese vertical moving-map explainers on real satellite imagery. Use when making short real-estate, infrastructure, or geographic stories with sourced facts, camera keyframes, ground-anchored graphics and voice. Route ordinary footage edits to video-edit."
---

# Video bản đồ chuyển động dọc

Dựng video tiếng Việt 30–45 giây từ một BRIEF đã chốt. Bản đồ kể chuyện bằng camera, hình neo vào mặt đất và chữ khóa ngắn. Dùng cho bất động sản, hạ tầng và địa lý. Với đề tài địa chính trị, dùng nguồn công khai có ngày và ghi rõ cách thể hiện các khu vực tranh chấp.

## 0. Chốt nội dung

Phỏng vấn qua [prompt brainstorm](brainstorm/brainstorm-prompt.md), từng câu một. Đầu ra gồm `BRIEF.md` có `SCRIPT_JSON` và `Storyboard.md` có thời gian, camera, cảm xúc và vị trí lớp chữ. Lưu dữ liệu riêng trong trạm video. Chưa có tên, nguồn hay hướng kể đã chốt thì hoàn thiện brief trước. Khi đề xuất cách kể, tra [thư viện hiệu ứng tham chiếu](references/effect-library.md) để chọn chuỗi phù hợp rồi ghi mã cảnh và điều kiện tài sản ở Câu 4.

## 1. Chuẩn bị bản đồ và nguồn

- Tìm địa danh trong đúng vùng bằng Nominatim hoặc Photon. Đọc lại nhãn đầy đủ và đối chiếu công báo, trang chủ dự án, hoặc hồ sơ địa phương.
- Đo tuyến lái xe trong OSRM từ hai điểm trên đường công cộng. Lưu cả hình tuyến, cự ly, điểm thực sự được chọn và tên đường. Nếu dịch vụ dời đầu đáng kể hoặc đường hạn chế tiếp cận, đổi sang đầu nối đã kiểm và ghi rõ nhãn. Số liệu chưa chắc ghi `[CẦN KIỂM CHỨNG]` trong hồ sơ.
- Dùng viền Natural Earth với nguồn và phiên bản rõ ràng. Với Việt Nam, ghi riêng nguồn và cách thể hiện Hoàng Sa, Trường Sa. Vòng quanh dự án phải được ghi là minh họa trừ khi có ranh pháp lý.
- Kiểm điều khoản ảnh cho mục đích sử dụng. Esri World Imagery có yêu cầu ghi công và giới hạn một số mục đích. Giữ ghi công bên cạnh bản duyệt và trên bản phát hành nếu nguồn yêu cầu. Lưu URL và nhãn bản đồ. Xem [hợp đồng dữ liệu và lệnh](references/production.md).

## 2. Giọng đọc và thời điểm chữ

Ưu tiên hồ sơ và engine có sẵn được chọn trong brief. Giọng cá nhân dùng đúng hồ sơ đã được phép. VieNeu-TTS, Thiện Minh là lựa chọn mặc định cho brief mới khi có sẵn. Đọc số bằng chữ. Tổng hợp từng nhịp từ SCRIPT_JSON, nghe/chép ngược bằng whisper.cpp large-v3-turbo nếu có, lưu mốc từng từ làm cue. Nếu chỉ đo được theo cụm hay theo nhịp thì ghi rõ độ phân giải và canh lại những lần hiện số. Xin trước khi cài phần mềm hoặc tải model còn thiếu.

## 3. Camera và lớp chữ

- Dựng camera bằng các khóa cách nhau ≥1,2 giây. Mở toàn quốc và vẽ viền, lao xuống thành phố với nhòe ngắn rồi nghiêng 55–60°. Khi đọc tuyến, kéo rộng thấy hai đầu. Quay về sân ở câu hỏi cuối.
- MapLibre GL trong Chrome headless dựng ảnh vệ tinh thật, mặt nạ tối, tuyến, viền, cung nối và ghim. Xuất video bản đồ và vị trí màn hình từng khung cho lớp nhãn. Chụp khung giữa mỗi nhịp trước khi dựng cả đoạn.
- HyperFrames nhận video nền cục bộ và dàn chữ tạo bằng [build.py](scripts/build.py). Dùng màu vàng #FFC83D cho chữ khóa và ghim, xanh ngọc #3DD6F5 cho tuyến kế tiếp, xanh dương cho địa danh, đỏ cho phủ định. Khung 1080×1920, lề 80 px, vùng tiêu đề 150–450, chủ thể khoảng 800, thông tin 1250–1500, dòng gõ khoảng 1630.
- Chọn 1–2 lớp/nhịp. Sau khoảng 2–4 giây có một thay đổi. Xếp số–đơn vị–nhãn, thẻ nguồn riêng, bút tô đúng số, dòng gõ/đổi/gạch chữ, nhân vật “Bạn” khi cần. Mặc định dùng chữ khóa. Bật karaoke khi brief nói rõ. Các cảnh mở rộng gồm ranh lồng nhau, kích thước lô, mạng kết nối, cửa sổ thực địa và các lớp công trình. Tra cột công cụ trong thư viện trước khi đưa vào storyboard. Thiếu KML, mặt bằng, mô hình hoặc footage có quyền thì dùng phương án gần nhất đã đủ dữ liệu.

## 4. Kiểm và bàn giao

Dùng [mix.py](scripts/mix.py) để trộn lời và hiệu ứng tự tạo khi chưa có nhạc hoặc kho âm thanh phù hợp. Canh tiếng boom, pop, whoosh, click, dấu và ping theo hình, mục tiêu khoảng ±0,1 giây. Boom gần mức giọng, impact/pop thấp hơn 3–6 dB, whoosh thấp hơn 6–10 dB. Nhạc thấp hơn 9–12 LU, rút khoảng 2 giây trước câu hỏi. Dùng hiệu ứng tự tạo hoặc âm thanh có quyền, ghi nguồn.

Chạy HyperFrames check ở bản đã ghim, kiểm ảnh giữa mọi nhịp và khung chuyển, đọc báo cáo toàn bộ khung để phát hiện khung tối, trùng hoặc hỏng. Xem/nghe bản mã hóa. Render qua `video-studio render --project-dir`, chuẩn hóa bản giao −16 LUFS, đỉnh tối đa −1 dBTP. Giao MP4, brief, storyboard và hồ sơ kiểm. Để caption, hashtag và nguồn ảnh sẵn cho người dùng. Điều chưa đo phải ghi cùng kết quả.

## Lỗi thường gặp

- Mặt nạ toàn thế giới dễ biến mất. Giới hạn hộp quanh điểm ghim khoảng ±1,5°.
- Hook giữ một dòng bằng `white-space: nowrap`, tối đa ba từ.
- Ẩn nhãn sân lúc kéo rộng ra tuyến.
- Dùng phần tử con để tween nếu lớp ngoài đã có CSS `transform`.
- Mọi hiệu ứng và nhãn theo cùng đồng hồ tua được. Dùng lặp hữu hạn và nhiễu có seed.
