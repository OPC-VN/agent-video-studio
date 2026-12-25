# Chọn phong cách: theme thương hiệu hay phong cách phim

Đọc ở bước 3 của quy trình (sau storyboard, trước khi dựng), khi brief chưa chốt «video trông thế nào». Phong cách là quyết định của người dùng: agent đề xuất **một** hướng khuyến nghị kèm lý do, thêm hướng khác khi chúng thật sự khác nhau, và duyệt chung với bảng ảnh tĩnh. Mức tự do lấy theo [creative-modes.md](creative-modes.md): ở mức Dựa khuôn và Tự do được tự đặt phong cách riêng.

## Hai loại phong cách

| | Theme thương hiệu | Phong cách phim |
|---|---|---|
| Là gì | màu, font, logo, bố cục quen của một kênh hay một công ty | một ngôn ngữ hình cho cả video: cắt giấy, phấn bảng, đồ hoạ dữ liệu, 3D đất sét… |
| Khi nào chọn | video mang tên thương hiệu; tập mới của chuỗi đã có; bản tin, bài giảng, video công ty | phim hoạt hình, video kể chuyện, video cần một chất riêng mà theme kênh không có |
| Nguồn | spec (`brand.a`, `brand.b`, `brand.site`), `channels/<kênh>/STYLE-GUIDE.md` trong trạm, thư viện layout | thư viện phong cách và hiệu ứng (skill `video-library`), skill HyperFrames chủ đề cho cách dựng |
| Ai quyết | thương hiệu đã khai; thiếu thì hỏi, không bịa | người dùng chọn từ đề xuất |

Hai loại có thể đi cùng: phong cách phim cho phần thân, theme thương hiệu cho logo, thẻ tên, màn kết.

## Thứ tự chọn

1. **Có theme kênh** (`STYLE-GUIDE.md` của kênh, hoặc tập cũ của chuỗi): dùng nó. Luật kênh thắng thư viện chung; chỉ đổi khi người dùng muốn đổi.
2. **Có thương hiệu mà chưa có theme:** lấy màu và chữ từ thương hiệu đã khai, chọn layout trong thư viện (`video-library`, `docs/THEME-LIBRARY.md`: một hệ màu, không trộn).
3. **Không thương hiệu, cần chất riêng:** chọn ẩn dụ và cảm giác trước, rồi chọn phong cách phục vụ nó: một mục trong thư viện, một mục pha lại, hoặc phong cách tự đặt. Đừng suy phong cách từ loại video (giải thích không bắt buộc là đồ hoạ dữ liệu hay phấn bảng).
4. **Làm theo video mẫu của người khác:** học cách kể và nhịp, không lấy hình của mẫu; phong cách vẫn chọn theo bước 1–3 (xem `storyboard-remix.md`).

## Kiểm trước khi dựng

- Khung tĩnh cho hướng đã chọn (mỗi hướng một khung nếu đề xuất nhiều), người dùng duyệt rồi mới dựng chuyển động.
- Phong cách lấy từ nguồn ngoài: ghi nguồn và quyền dùng như mọi tài sản (thư viện ghi sẵn mức kiểm và quyền của từng mục).
- Phong cách cần engine hay thư viện chạy riêng (canvas, 3D) chỉ dùng khi engine đó đã qua phép thử dựng ổn định; chưa có thì nói rõ và chọn hướng khác.
