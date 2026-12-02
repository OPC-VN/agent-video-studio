---
id: video-storytelling-roadmap
kind: plan
title: Cinematic storytelling integration plan
status: accepted
created: 2026-12-03
---

# Kế hoạch tích hợp video kể chuyện

Mở rộng quy trình hiện tại theo ba lớp. Video Routing xác định khi nào cần tiền kỳ kể chuyện. Video Kit giữ mẫu sản xuất và sổ tập. Video Library giữ phong cách và công thức có thể đem sang kit khác.

| Cách làm | Công sức | Khi chọn và đánh đổi |
|---|---|---|
| **Khuyến nghị. Mở rộng các skill hiện hữu** | Vừa | Dùng điểm vào và engine sẵn có. Phải kiểm đường dẫn, hợp đồng shot và hai nguồn âm thanh. |
| Làm kit thử chỉ ở trạm | Thấp | Nhanh để kiểm mỹ thuật. Người dùng repo khó tìm được quy trình và mẫu. |
| Mở plugin riêng | Cao | Hợp khi có vòng phát hành và engine độc lập. Cần thêm cài đặt và hợp đồng giữa plugin. |

## Đầu ra và tiêu chí

1. Một brief từ tin, chuyện hoặc khái niệm đi tới lời kể liền, 5–7 phần ở bản dài, shot có mã câu và biến đổi nhìn thấy. Tập thử được phép rút ngắn để kiểm đường dựng.
2. Một kit có tên `video-story-telling`, đăng ký ở bảng kit và bản đồ skill của plugin. Hồ sơ giữ cast, phong cách, khung tĩnh tùy chọn, quyền, cue hình và các lớp âm.
3. Một style có mã `paper-shadow-theatre`, với nhân vật bóng cắt phẳng nhiều lớp, ánh sáng ngược và camera có chiều sâu. Phải thấy cùng vật thể qua cảnh diễn, cảnh đồ họa và cảnh trả kết quả.
4. Một đoạn nghiệm thu nén thật bằng HyperFrames, mix có lời, bed, môi trường và Foley. Ghi mốc đo, cách chạy lại và phần phải duyệt bằng tai/mắt.

## Thứ tự triển khai

| Việc | Sửa ở đâu | Hành vi và cách kiểm | Hoàn tác |
|---|---|---|---|
| Định tuyến | `video-routing/SKILL.md`, workflow và skill map | Phân biệt phim kể chuyện với tin, infographic rời và phim style ngắn; bấm tới contract và kit. Chạy kiểm routing/map. | Bỏ dòng dẫn và nhánh mới. |
| Chốt hợp đồng sản xuất | Kit reference, prompt, mẫu brief/storyboard và manifest máy đọc | Mỗi nhân vật có vai, hành vi, tuổi, hình hài, hướng thiết kế giọng. Shot có `line_id`, động từ, trạng thái trước/sau, góc, lớp 2D/3D, vật neo, asset và cue. Kit qua schema, mọi link tồn tại. | Dùng kit trước cho tập cũ. |
| Chưng cất kỹ thuật | Reference motion/style trong Video Library | Một hành động chính mỗi shot, blocking trước animation, khung chuẩn ở các cú máy khó, thiết kế cast nhất quán, camera phản ứng với sự kiện, cắt theo vật/hành động và kiểm kiểu tua xa. Kiểm trên UAT thay vì chỉ trên ví dụ mô tả. | Bỏ style mới khỏi danh mục. |
| Thiết kế âm | Hướng dẫn âm và ví dụ dựng | Agent làm bản đồ âm theo mục đích kể rồi so nguồn thư viện và engine tạo. Với nhạc ghi mood, nhịp, nhạc cụ, chỗ vào/ra và mức lùi dưới thoại. Với Foley ghi chất liệu, cự ly, đầu âm, đuôi và mốc khung. Kiểm cue và giải mã AAC. | Giữ voice và stem để thay từng lớp. |
| Đóng gói và nghiệm thu | ZIP độc lập; clip, still, stem, log ở trạm | Render 3D phân lớp → 2D → 3D phân lớp. Kiểm cảnh ngay trước và tại lúc hạt đến, vị trí đạo cụ, độ đọc, âm và phiên bản engine. Chạy pytest toàn repo. | Bản trước và UAT lưu ở các đường riêng. |

## Quyết định sản xuất

- Lời kể là văn bản liền. Mã câu và timestamp được lập sau khi duyệt mạch kể và đo lời đọc. Ba lớp cần so khớp ở mỗi điểm cắt là hành động, vật neo và âm chuyển.
- Tạo keyframe trước là bước tùy chọn khi mới hoặc khó về cast, bối cảnh, style hay chuyển từ diễn xuất sang bảng. Ghi ảnh tham chiếu, asset 2D hoặc rig/mô hình thực thi theo từng shot. Dùng ảnh từ công cụ đã cấp quyền hoặc dựng khung thử tại chỗ.
- Xuất xứ và quyền của tài sản thực dùng được ghi theo từng file. Tài nguyên riêng, giọng, video và nhạc của tập ở trạm. Mẫu trong repo dùng chất liệu tự tạo.
- Khi engine âm thanh tạo ra âm, lưu prompt hoặc tham số, phiên bản, seed, định dạng và file stem. Với sample có sẵn, lưu quyền, ID và phần cắt. Chọn theo độ đúng hành động, rõ dưới lời và quyền sử dụng.
- Kiểm kỹ thuật và nghiệm thu sáng tạo là hai kết quả riêng. Người dùng duyệt phong cách và giọng trước khi ghi dòng vào sổ tập. Giai đoạn này áp dụng cho nguồn repo cục bộ và gói kiểm thử.

## Điểm duyệt trước và sau render

| Điểm duyệt | Bằng chứng đủ để chuyển bước | Xử lý khi lệch |
|---|---|---|
| Tiền kỳ | Có hồ sơ cast, trạng thái trước/sau, góc máy, vật neo, mẫu phát âm và vùng đọc rõ. Nếu dựng khung trước, có ít nhất hai khung chứng minh continuity ở cú cắt khó. | Sửa hồ sơ hoặc thay cách dựng trước khi tạo thêm ảnh và video. |
| Blocking | Thấy rõ ai hành động, bàn tay hoặc đạo cụ chạm ở đâu, sự kiện nào kích hoạt bảng. Có thể tái hiện cùng trạng thái khi tua trở lại một mốc. | Đơn giản hóa hướng đi, giữ trạng thái theo thời gian tuyệt đối, rồi so ảnh ở 1 khung trước và tại cue. |
| Phối âm | Logic âm bắt đầu từ sự kiện và không gian. Có nguồn, quyền và stem. Âm chạm rõ lệch dưới hai khung. Lời kể rõ ở âm đầu/cuối câu. | Đổi envelope, chuyển cue hoặc giảm nhạc dưới lời. Giữ nguyên stem thoại để so phiên bản. |
| Bản nén | Phát được đủ, phụ đề đối chiếu với lời, mốc chuyển đúng, đúng kích thước và fps. Người xem hiểu quan hệ giữa vật thật, mã và hệ quả. | Sửa đúng đoạn và kiểm lại trước/sau mối nối. Ghi số đo và phần cần người duyệt. |

## Phát hành và đăng ký

Kiểm Video Routing, Video Kit và Video Library tìm được cùng kit sau khi thay đổi. Giữ một mục kit trong bản đồ skill, một mục style trong thư viện và một tài liệu kế hoạch trong chỉ mục tài liệu Anh–Việt. Đối chiếu mã repository hiện hành với danh mục OpcOS trước khi đề xuất thêm mục. Gói ZIP chứa mẫu và mã cảnh tái dùng. MP4, lời, nhạc và hồ sơ tập ở trạm. Sau khi nghiệm thu, dùng quy trình phát hành hiện hành để đưa bản nguồn mới tới host cần dùng.


## Kết quả triển khai

Quy trình đã có điểm vào trong Video Routing. Kit, style, prompt, brief, storyboard, hồ sơ máy đọc, thiết kế âm hai nguồn và ví dụ kết xuất nằm trong Video Kit và Video Library. Đoạn nghiệm thu 18 giây kiểm cắt 3D → 2D → 3D, một hạt dẫn đúng hàng, tiếng chạm theo khung và stem tạo tại chỗ. Phong cách Kịch bóng giấy đã được nghiệm thu trên đoạn mẫu và bản kể chuyện sáu phần. Bước tạo ảnh tham chiếu qua công cụ ngoài vẫn là lựa chọn theo tập.
