# Viết prompt cho cảnh sinh

Phần mô tả viết **tiếng Anh** (model hiểu tốt nhất). Một cảnh một prompt, một ý chính; mô tả cái nhìn thấy, không kể chuyện. File prompt là UTF-8 thuần, không markdown.

## Công thức: một đoạn mô tả + hai dòng âm thanh

Đoạn mô tả gồm, theo thứ tự:

1. **Máy quay và chuyển động:** "A slow aerial drone shot glides over…", "A static close-up…", "The camera pushes in slowly…".
2. **Chủ thể và hành động:** ai/cái gì, đang làm gì, bao nhiêu (2–4 chi tiết cụ thể, không liệt kê dài).
3. **Bối cảnh và ánh sáng:** địa điểm, giờ trong ngày, màu ánh sáng, thời tiết.
4. **Phong cách:** "Realistic documentary style, warm colors, gentle camera movement."

Rồi một dòng trống, và hai dòng âm thanh đặt tên đúng như sau:

```
overall_soundscape: <âm nền mô tả: nước, động cơ xa, tiếng chim…>

non_diegetic_music: <nhạc nền mô tả: một giai điệu đàn tranh êm…>
```

Âm thanh chỉ **mô tả âm nền và nhạc**. Không đặt lời thoại tiếng Việt vào prompt (chất lượng do model tạo chưa đo); lời đọc đi `voice-routing`. Không muốn nhạc thì bỏ dòng `non_diegetic_music:`; không muốn tiếng thì ghi `âm thanh: tắt khi dựng` trong khối genvideo và tắt ở bước dựng.

## Ảnh đầu / cuối

- **Ảnh đầu** (`--first-frame`): prompt mô tả **điều xảy ra tiếp theo**, không mô tả lại ảnh. Khung đầu được giữ đúng.
- **Ảnh cuối** (`--last-frame`): chỉ dùng khi điểm đến cần chính xác; prompt mô tả đường đi.
- Ảnh phải nằm trong trạm (png/jpg/jpeg/webp) và là ảnh người dùng được phép dùng. Ảnh có mặt người thật thì dừng, đi `avatar-create`. Prompt chữ cũng không được nhắm một người thật ("tôi", chủ kênh, ca sĩ X) dù đã đồng ý: dừng và đi `avatar-create`.

## Lỗi thường gặp

| Triệu chứng | Sửa |
|---|---|
| Chuyển động ngẫu nhiên, nhiều chủ thể lộn xộn | giảm còn một chủ thể chính + một chuyển động máy quay |
| Chữ, logo, biển hiệu méo | bỏ chữ khỏi prompt; thêm chữ ở bước dựng (`hyperframes`) |
| Bố cục nháp tốt, `final` khác đi | bình thường (lượt sinh mới); đạt thì giữ `final`, chưa đạt đổi seed |
| Tay, mặt người cận cảnh vỡ | lùi máy xa hơn hoặc đổi sang cảnh không có người cận |

Mỗi lần đổi prompt là một prompt mới (cộng ~1–1,25 phút mã hoá chữ); đổi seed giữ nguyên prompt thì dùng lại kết quả mã hoá.
