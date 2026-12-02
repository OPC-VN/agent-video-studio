# Phong cách và chuyển động kể chuyện

Tra khi storyboard chứa hành động, cú cắt và minh chứng cần nhìn thấy. Bắt đầu từ việc shot phải làm rồi chọn style hoặc công thức.

Tra [danh mục phong cách kể chuyện](cinematic-storytelling/style-catalog.md) để so mười hai mẫu cùng cảnh, gồm Sit-com, Pixel art 2.5D, bóng giấy, 3D hình khối, sa bàn đẳng trục và 3D tô bóng. Khi brief để mở, so hai phong cách theo câu chuyện trước khi khóa khung hình.

## Kịch bóng giấy

**Slug** `paper-shadow-theatre`. Nhân vật là bóng cắt có viền sáng, chi tiết chọn lọc, tay rời thân để diễn. Hậu cảnh nhiều lớp đặt cách nhau theo chiều sâu. Đèn hổ phách đẩy chủ thể ra khỏi nền mực xanh xám. Tấm giấy 2D dùng cùng mép, màu và dấu nhận dạng với bìa sách. Dùng vùng tối để dẫn mắt và chuyển động nhỏ ở tay/đạo cụ thay cho chuyển động liên tục. Dùng Three.js cho lớp và camera, GSAP cho nhịp chung, Canvas cho texture gốc và bảng. Phù hợp với cảnh nội thất, ngụ ngôn, lịch sử và khái niệm có một vật dẫn. [Mã cảnh và UAT tái tạo](../../video-kit/assets/video-story-telling/paper-shadow-theatre/README.md)

## Công thức theo hành động

| Việc của shot | Chọn và triển khai | Khung kiểm |
|---|---|---|
| Giữ danh tính nhân vật qua cắt | Dùng hồ sơ cast, silhouette khóa, hướng sáng và vật neo. Dựng hình trong ba lớp tiền, trung và hậu. Duyệt khung tiêu biểu trước tween. | So silhouette, hướng nhìn và các điểm tay chạm qua hai góc. |
| Cho thấy thông tin thuộc cùng một vật | Cắt từ vật sang dấu nhận dạng cùng màu và cùng chữ. Chuyển từ 3D sang chính diện 2D để đọc, quay lại 3D khi hệ quả tác động con người. | Đặt hai khung cạnh nhau và đọc lại dấu nhận dạng. |
| Nối bảng chính xác | Chọn cặp mép gần đích, đi tuyến ngắn không cắt chữ. Tính vị trí dot từ tổng độ dài đoạn. Giữ một dot đi một lần. Chỉ chuyển màu hàng khi dot tới. | Tua trước đích, tại đích, qua đích, rồi lùi. |
| Cho thấy hành động có trọng lượng | Blocking bàn tay và vật cùng qua điểm tiếp xúc, sau đó làm camera phản ứng nhẹ. Giữ gesture thấp nếu mặt cần đọc. | Đo thời điểm chạm và xem chi tiết bị khuất hay không. |
| Giữ một ý qua nhiều shot | Chia đoạn theo biến đổi, dùng một vật hoặc âm nối. Dành khoảng giữ khung cho thông tin cần đọc. | Nghe lời qua điểm cắt. Xem còn gắn được nguyên nhân với kết quả. |

Với shader, ánh sáng vật lý hoặc quay quanh nhân vật, thay mặt phẳng bằng mô hình/rig phù hợp. Mẫu này dùng phối cảnh thật giữa các lớp giấy và chuyển động góc hẹp.
