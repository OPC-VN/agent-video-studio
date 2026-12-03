# Storyboard Zoom Presentation

## 1. Chuẩn hình và tài sản

| ID vai | Làm gì trong câu chuyện | Nguồn hình / lý do | Art master / theme | 2D/3D / lý do | Mỏ neo cục bộ | Chu kỳ GIF / cue |
| --- | --- | --- | --- | --- | --- | --- |
| `courier-cart` | Chở kiện hàng tới điểm bàn giao | Minh họa AI khi chưa có hình xe khớp bộ vai | `cart-cel-v1`, thân xanh ngọc, bánh màu than | 2D, bánh và hướng đi đọc được từ bên hông | `contact`: (0.52, 0.88) | Bánh quay khi xe chạy, dừng khi chạm vạch. |
| `loading-dock` | Giải thích tay nâng đưa kiện lên sàn | Dựng bộ phận có thể đặt đúng khớp | `dock-v1`, cam đất | 3D, cần thấy chênh cao và vị trí khớp khi nâng | `hinge`: (0.24, 0.71) | Một lượt nâng và giữ khung kết quả. |
| `track` | Chỉ đường và định vị | SVG có tọa độ | Kiểu vạch chỉ đường, xanh thép | 2D, đọc hướng bằng nét | Theo canvas | Vệt sáng đi theo tín hiệu. |

Mỏ neo cục bộ tính từ hộp ảnh chuẩn hoá. Ghi vị trí kho ảnh, nguồn và quyền vào manifest tài sản ở trạm. Dùng ID cũ khi yêu cầu mở rộng bộ vai cho tập sau, chỉ thay trường được phép đổi.

## 2. Bản đồ và camera

| Vùng | Câu hỏi cần nhìn ra | Hộp tọa độ x/y/w/h | Vật neo giữ chung khi đi tiếp | Chữ cần đọc ở overview / focus |
| --- | --- | --- | --- | --- |
| `loading` | Kiện hàng lên sàn bàn giao bằng cách nào? | `630, 1200, 1400, 530` | Xe, vạch dừng, tay nâng | overview: Bàn giao / focus: Tay nâng |

Đặt camera theo tâm và bề rộng khung nhìn, hoặc một hộp có tỷ lệ video. Ghi vị trí giữ của toàn cảnh trước khi đi chi tiết. Ngăn hai chuyển động lớn ở cùng cue nếu chúng làm người xem mất mục tiêu.

## 3. Cue theo thời gian

| Thời gian / frame | Lời và điều cần thấy | Camera trước → sau | Asset, trạng thái và tọa độ world | Motion nội bộ / motion ngoại vi | Đối chiếu bản xuất |
| --- | --- | --- | --- | --- | --- |
| 02.000–03.000 s, `[60,90)` ở 30fps | “Xe đưa kiện hàng tới vạch bàn giao.” Khán giả theo bánh xe tới vạch. | `loading-near (1190,1330,1750)` giữ; cắt ở frame 90 sang `loading-detail (1535,1330,1240)` | `cart-cel-v1`, `contact`: (1040,1510) → (1280,1510), `run` bắt đầu 60 | Nội bộ: bánh quay. Ngoại vi: tịnh tiến xe, mép bánh giữ đúng mặt đường. | 59 trước cue, 60 bắt đầu, 75 giữa, 89 camera cũ, 90 camera mới. Tua 90→89 và so lại cùng frame MP4. |

Với đoạn giới thiệu mỏ neo hoặc đổi vùng, bổ sung vị trí camera ở đầu, giữa và cuối cú bay, mỏ neo còn nhìn thấy và lúc nội dung trong vùng mới bắt đầu chuyển động.
