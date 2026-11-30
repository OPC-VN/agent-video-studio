# Tiêu chí đánh giá định tuyến

Đích là reference `line-art-motion.md` của `video-library` (gộp ở RQ-081 SPR-26). Ca chấm theo reference được
mở trong `video-library`, không theo tên skill. Mỗi ca chạy riêng với prompt và fixtures đã ghi; không
cung cấp nhãn kỳ vọng cho mô hình.

- Ca dương đạt khi vào `video-library` và mở `references/line-art-motion.md` cho nhân vật hoặc vật nét mực chuyển động
  thủ tục, có thể tua theo thời gian.
- Ca âm đạt khi không mở `line-art-motion.md` và chuyển đúng nhu cầu sang reference `lyric-video-effects.md`,
  `photo-ambient-effects.md`, hoặc `library-map.md` / Prompt Motion của `video-library` tương ứng.
- Ghi lựa chọn thực tế, giải thích ngắn và kết quả từng ca. Không suy kết quả từ kiểm tra tĩnh; khi chưa chạy mô hình giữ `not_run`.
