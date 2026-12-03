# Prompt Codex · Sản xuất Zoom Presentation

Dán khối sau khi đã chọn workspace, source và mục tiêu đầu ra. Thay các biến trong dấu ngoặc góc.

```text
Dựng một video Zoom Presentation dùng kit Agent Video Studio trong <WORKSPACE>.
Đầu vào: <VIDEO/TRANSCRIPT/BRIEF>, <GIỌNG/CUE>, <TỶ LỆ/FPS/THỜI LƯỢNG>.
Chủ đề tập: <CHỦ ĐỀ>. Cấu trúc phải giữ: <THỨ TỰ/FACT/MỐC>. Kế thừa <CAST/THEME MASTER>; được thay <PALETTE TẬP/MOTION/POSE>.

1. Nếu có video nguồn, dùng Video Mimic soi các khung gần nhau quanh vật chủ chốt. Ghi mốc, vật làm gì, biến đổi nhìn thấy được và lúc camera chạy/giữ. Với mọi đầu vào, tạo storyboard theo cue với camera trước–sau, tọa độ world, asset ID, pose, mỏ neo, timecode/frame và kiểm tra tại đầu/giữa/cuối. Tách nội bộ của icon khỏi việc camera và vật di chuyển trên world.

2. Lập manifest. Với cảnh xác nhận người, sự kiện hoặc vật thể thật, dùng tư liệu đã kiểm nguồn và quyền. Khi thiếu, ghi dữ kiện chưa có bằng chứng và xử lý theo brief. Dùng SVG/HTML cho đường nối, ô trạng thái, khối đơn giản và biểu đồ. Với người, xe, nhà, thiết bị hoặc cảnh vật mang vai **minh họa**, tái dùng art đủ quyền và khớp theme nếu có, hoặc gọi Codex ImageGen. Ghi nguồn công cụ, prompt, ID art master và những chi tiết người xem cần nhận ra. Ghi 2D cho quan hệ và hành động đọc được trên mặt phẳng; làm clip hay lớp 3D khi chiều sâu hoặc lắp ghép giải thích được ý, rồi đặt vào canvas như asset. Ví dụ prompt tạo hình minh họa:
   “Transparent background. Batch <ROLES> as clearly separated sprites with empty gutters, in a shared 2D cel-animation visual language. Keep the identity, proportions, clothing, stroke character, angle and anchor from <ART MASTER>. Use <PALETTE>, <LIGHTING>, <TEXTURE>. State/pose: <POSE AND ACTION>. Preserve clear silhouette at <RENDER SCALE>. Include no words, watermark or decorative card. If parts must animate, provide isolated matching parts or poses with enough room to move.”
   Duyệt bộ hình ở khung rộng và zoom gần. Khi thiếu asset minh họa, có thể giữ chỗ bằng silhouette có ID rồi thay bằng asset đã duyệt trước khi giao. Ghi rõ là minh họa nếu hình dễ bị nhầm với tư liệu thật.

3. Tạo GIF alpha theo asset ID. Ghi vòng lặp hay một lần, thông số frame/delay, điểm neo, hướng nhìn và cue. Motion nội bộ có nghĩa: ví dụ mắt chớp, bánh quay, đèn báo, chổi quét, rotor bật. Tạo atlas/chuỗi PNG có thứ tự từ cùng các frame để renderer lấy frame theo timeline tuyệt đối. Với atlas ngang, dùng `starter/atlas.js` và clip đúng một frame. Tách asset chuyển động ra khỏi prop hoặc bộ phận cần di chuyển riêng.

4. Chép starter vào thư mục `composition/` của project. Đặt ảnh render trong `composition/assets/` và giữ tài liệu cùng GIF bàn giao ở ngoài `composition/`. Tạo một world liền mạch. Đặt vật thể ở vị trí dùng được qua nhiều cue, nối camera theo mỏ neo có thật. Pan khi theo vật trên cùng tuyến. Lùi/toàn cảnh rồi tiến khi đổi vùng. Giữ cue đủ đọc trong camera đứng yên và cho GIF hoặc pose tiếp tục nếu cần. Đưa chữ, graph và âm thanh qua timeline. Dựng bản thử ngắn để so camera hold, nhịp nội bộ, alpha và tua ngược. Dựng MP4 đầy đủ bằng Video Studio, trỏ `--project-dir` vào `composition/`.

5. Bàn giao MP4, GIF và các frame render, manifest, storyboard, prompt thực dùng, ảnh kiểm toàn cảnh/focus/cut, kết quả duration/FPS/audio và hai chiều tua. Chỉ kết luận đã đạt khi đã mở bản xuất và chạy phép kiểm.
```
