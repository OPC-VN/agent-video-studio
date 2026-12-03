# Thiết kế vật thể, GIF và camera cho Zoom Presentation

Đọc sau khi đã có [brief](brief.md) và trước khi dựng [storyboard](storyboard.md). Dùng [prompt sản xuất](codex-production-prompt.md) để sinh asset và giao bản xuất.

## Chọn cách tạo mỗi tài sản

| Trường hợp | Cách dựng | Chuyển động phù hợp |
| --- | --- | --- |
| Cảnh xác nhận một người, vật, bối cảnh hoặc sự kiện có thật | Dùng tư liệu đã kiểm chủ thể, xuất xứ và quyền. Nếu thiếu, chỉnh cảnh hoặc đánh dấu phần chưa có bằng chứng. | Pan, zoom hoặc chú thích nhẹ để người xem thấy chi tiết cần xác nhận. |
| Đường nối, ô nhớ cần đổi trạng thái, mũi tên, số, nhãn, biểu đồ có dữ kiện, hình khối cơ bản, gạt chắn, vùng clip của viewport | SVG/HTML/CSS của composition. Gắn dữ liệu và tọa độ vào phần tử. | Tô ô, chạy trace, bật ký hiệu, đổi số, nâng tay chắn quanh điểm tựa. |
| Nhân vật hoặc đạo cụ minh họa cần hình nhận diện riêng, như người, xe, nhà hoặc máy móc | Tái dùng art master có quyền nếu khớp chủ đề, theme và vai. Khi thiếu, gọi Codex ImageGen để tạo art master nền alpha và pose cùng nhận diện. | Chớp mắt, bánh quay, chổi cong, LED nhấp, cửa sổ sáng, vệt phản chiếu, thay pose. |
| Ngoại lệ dữ liệu phải rõ hoặc tương tác vật lý cần kiểm soát | Dùng art master cho vỏ ngoài và lắp lớp SVG riêng tại mỏ neo | Ví dụ cổng PNG/GIF + thanh chắn SVG, chip GIF + dữ liệu chạy theo dây độc lập. |
| Chưa có artwork mà cần dựng bố cục sớm | Tạm dùng bóng silhouette có ID và kích thước/mỏ neo như asset cuối | Ghi trạng thái placeholder trong manifest. Thay art và kiểm lại ở khung zoom gần trước khi giao bản hoàn chỉnh. |

Nguồn hình và 2D/3D là hai quyết định riêng. Canvas của kit là 2D. Khi một cue cần giải thích chiều sâu, nhiều mặt hoặc lắp ghép, chuẩn bị clip hay lớp 3D có kiểm riêng rồi đặt lên canvas theo mỏ neo. Ghi rõ ảnh minh họa nếu dễ bị hiểu là hình thật.

## Kể bằng hành động

1. Chia lời thành chuỗi nguyên nhân, thao tác và kết quả. Mỗi cue chọn đối tượng nào đang hành động, đối tượng nào bị tác động và người xem cần chú ý vật gì. Ví dụ chip trượt vào đế → tín hiệu đi theo dây → ô nhớ nhận dữ liệu.
2. Đặt vật thể lên một world chung. Dùng các cụm đối tượng và khoảng trống để phân vùng. Giữ vị trí chân, bánh, trục quay hoặc đế như mỏ neo khi đổi pose hoặc zoom. Hộp hiển thị của camera được crop theo tọa độ. Vật thể thiết bị có thể có vỏ, khu vực kể chuyện dùng khoảng trống thay cho viền slide lặp lại.
3. Xây camera riêng với motion của vật. Pan khi đi theo vật trên cùng tuyến. Lùi để tái định vị rồi tiến khi đổi nhóm ở xa. Ở chi tiết, quan sát hành động trước khi camera rời. Khi camera giữ, vật thể vẫn sống theo cue hoặc vòng lặp nhẹ.
4. Tách ba lớp trong storyboard: camera world, chuyển động ngoại vi của đối tượng (tọa độ/rotation/scale) và motion nội bộ (GIF/pose theo thời điểm). Chữ gắn với đồ họa khi cần giải thích một điểm. Phụ đề giữ ngoài camera.

## Đồng bộ theme và GIF

- Khóa bảng mẫu: silhouette, tỷ lệ đầu–thân, trang phục, đồ nhận vai, hướng nhìn, ánh sáng, bảng màu và chất liệu. Đặt một ID art master cho mỗi vai. Khi theme thay đổi, cho phép đổi màu nhấn hoặc ánh sáng trong phạm vi được duyệt, giữ nhận diện cast, mỏ neo và kích thước tương đối. Tạo sprite theo nhóm cùng style và không dùng chữ hoặc logo trong hình sinh.
- Xuất GIF riêng từng vật thể, nền alpha, crop có lề, mỏ neo giữ nguyên giữa mọi frame. Dùng loop ngắn cho nhịp thở, LED hay bánh xe. Tách chuỗi một lần cho thao tác như quét, va, gật, mở cửa; ở cuối giữ frame kết quả. Giá trị khởi tạo thuận tiện là 12 frame ở 100 ms/frame, chỉnh theo nhịp. Đọc lại disposal và delay thực tế khi lấy GIF bên ngoài, kể cả nền trong suốt hoặc frame chỉ cập nhật một vùng.
- Để render và tua ổn định, giải GIF thành **frame PNG đã composite** hoặc atlas PNG có danh sách duration và frame. Dùng thời gian tuyệt đối từ timeline để chọn frame. Đoạn loop dùng phần dư theo tổng duration, đoạn one-shot giữ frame cuối. Chọn frame đầu khi thời gian cục bộ bằng 0 và chuyển sang frame kế ở đúng ranh giới tích lũy. Dùng quy ước đoạn `[bắt đầu, kết thúc)` cho cut. Dùng GIF để duyệt và bàn giao. Atlas tạo từ art master RGBA giữ alpha mịn cho video. Nếu chỉ có GIF, atlas giữ mức trong suốt mà GIF cung cấp. Tránh giao việc phát GIF cho clock trình duyệt khi render.
- Đưa từng đổi frame atlas vào thuộc tính timeline rời rạc. Ví dụ ở 30 fps với mỗi frame GIF giữ 100 ms, đặt một keyframe đổi offset sau mỗi 3 frame video. Một số renderer tua với callback tắt, nên phần đổi frame chỉ nằm trong `onUpdate` có thể chạy khi xem thử mà đứng hình ở bản MP4. Kiểm một đoạn render thật trước khi xuất toàn bài.
- [`addAtlasFrames`](starter/atlas.js) nhận dải ảnh xếp ngang trong cửa sổ cắt một frame. Truyền chiều rộng frame, danh sách delay theo mili giây, hai mốc timeline `startMs`/`endMs`, và `loop: false` cho cú một lần. Script đặt keyframe trong khoảng `[startMs, endMs)`. Sau mốc cuối, composition quản lý giữ, ẩn hoặc thay ảnh. Cue chuyển vị trí, góc và kích thước nằm trên phần tử bao ngoài.
- Kiểm thêm MP4 toàn bài ở nhiều vị trí có vật thể, gồm ít nhất một đoạn camera giữ. Nếu vật thể có trong đoạn thử nhưng thiếu ở MP4 toàn bài, tạo ca kiểm từ đúng thời điểm lỗi và kiểm thứ tự tải, đường dẫn ảnh, alpha và vùng cắt atlas. Ghi phương thức xuất thực tế trong bàn giao và chạy lại phép kiểm trên MP4 cuối.
- Khi tăng tốc đoạn giữ, chụp một vòng atlas khi camera và pose ngoại vi đứng yên rồi lặp đúng các frame của vòng đó ở phần idle. Cú chuyển và thao tác một lần vẫn có khung chuyển động đã render. Nếu cần giữ pha tại ranh giới, chọn phase theo đúng frame nguồn hoặc kết thúc phần idle tại số nguyên chu kỳ.

**Duyệt trước render toàn bài.** So kích thước, alpha và độ nhận diện ở zoom gần và toàn. Kiểm trực tiếp GIF có nhiều frame và loop kín. So các frame đầu, giữa, cuối thao tác. Với hard cut ở 03.000s/30fps, frame 89 mang trạng thái camera trước, frame 90 mang camera sau. Lặp phép tua 90→89 rồi so cùng mốc trong MP4. Đo một vật thể qua ít nhất một đoạn camera đứng yên để thấy nội bộ vẫn có chuyển động.
