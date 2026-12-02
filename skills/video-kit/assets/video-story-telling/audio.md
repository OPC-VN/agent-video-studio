# Thiết kế âm theo câu chuyện

## Lập luồng âm trước khi tra mẫu

1. **Thoại** giữ thông tin và cho biết góc nhìn. Đo từ, cue và khoảng nghỉ bằng audio đã chọn.
2. **Room tone** là nền không gian mỏng. Ghi trong/ngoài phòng, xa/gần, mở/khép và mốc thay đổi.
3. **Foley/SFX** phát ra do vật hay hành động. Chọn mốc nhìn thấy, vật liệu, độ cứng, cự ly, đầu âm và độ ngân.
4. **Nhạc** giữ tâm trạng qua nhiều cảnh. Ghi mood, nhạc cụ, nhịp/BPM nếu cần, tăng giảm năng lượng, điểm vào/ra và khoảng giảm dưới lời.
5. **Khoảng lặng** cho việc đọc, bất ngờ hoặc khoảnh khắc cần nghe một âm riêng.

## Chọn hoặc tự làm

| Đường | Làm thế nào | Ghi bằng chứng |
|---|---|---|
| `library` | Tìm theo vật liệu, hành động và mood. Với BGM tra `voice-studio bgm list` rồi `voice-studio bgm pick <style> --json` khi trạm đã có file. So đoạn 2–5 giây dưới lời trước khi chọn. | ID, quyền của file thực, điểm cắt, biến đổi, file stem. |
| `generated` | Chuyển mô tả sang prompt engine có trên máy và quyền phù hợp. Chỉ định có/không lời, loop, nhạc cụ hoặc texture, thời lượng, nhịp và điều tránh. Nghe vài biến thể. | Engine/model/phiên bản, prompt, seed hoặc mã lượt sinh, quyền và WAV. |
| `procedural` | Dùng dao động và envelope cho tín hiệu, nhiễu đã lọc cho chất liệu, nhiều nốt cho bed. Trộn riêng theo tần số và khoảng cách. Dùng [mẫu dựng có tham số](paper-shadow-theatre/sound-profile.json). | Script, phiên bản runtime, seed, tham số, SHA và stem. |
| `intentional-silence` | Cho khán giả đọc, chờ kết quả hoặc nghe đúng một thao tác. Có thể giữ room tone rất nhẹ. | Lý do và khoảng `in/out`. |

Nếu BGM trạm trống, xem hướng dẫn `docs/bgm-generation.md` của Agent Voice Studio và quyền của model thực tế. Engine tạo giọng đi theo `voice-routing`. Khi dùng nhạc tổng hợp ngoài trạm, quyền gọi dịch vụ và quyền dùng đầu ra được kiểm riêng.

## Chốt từng cue và kiểm bản phối

Mỗi cue có `cue_id`, `shot_id`, `line_id` khi bám lời, nguồn phát, chất liệu, cự ly, `in/out`, vị trí tương đối với giọng, nguồn và quyền. Xuất thoại, nhạc, phòng, Foley và mix riêng. Giảm nhạc lúc thoại, nghe lại âm đầu và phụ âm cuối. Với âm chạm rõ, kiểm mốc onset dưới 2 khung so với sự kiện. Đo mức tích hợp/đỉnh, đọc phụ đề và kiểm lại sau AAC. Không căn lời theo ngưỡng của Foley.
