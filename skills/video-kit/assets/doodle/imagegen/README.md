# Mẫu dựng Doodle từ ảnh ImageGen

Lấy đường `<ô projects>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot projects`.

Mẫu này dùng chính ảnh đã chọn làm hình hoàn chỉnh. Các đường vẽ điều khiển đầu bút và phần ảnh được lộ. Cảnh giữ cùng tờ giấy và chuyển bằng cắt thẳng.

## Chạy thử từ một thư mục mới

Từ gốc repo, chọn thư mục tập mới trong trạm Video Studio. Thay `<ô projects>` bằng đường đã phân giải cho ô đó. Cần Node.js, FFmpeg có FFprobe và GSAP đã cấp cho Video Studio. Tập mẫu dài 16 giây, có bìa, đèn pin và viên pin, âm bút và chuyển động sau lượt tô.

Tải [gói dựng thử](https://github.com/OPC-VN/agent-video-studio/releases/download/video-samples-2026-12/doodle-starter.zip) và giải nén trong thư mục project của trạm. Gói có ảnh tay, ảnh đèn pin và bộ dựng. Chạy từ thư mục chứa `doodle/` đã giải nén.

```powershell
node doodle/imagegen/build.cjs doodle/imagegen/episode.example.json "<ô projects>/doodle-demo/compose"
video-studio render --project-dir "<ô projects>/doodle-demo/compose" --lib gsap --out "<ô projects>/doodle-demo/out" --json
ffmpeg -ss 6.1 -i "<ô projects>/doodle-demo/out/compose.mp4" -vf scale=1280:720 -frames:v 1 -q:v 2 -update 1 "<ô projects>/doodle-demo/out/thumbnail.jpg"
```

Nếu lệnh Video Studio chưa có trên PATH, dùng `python -m video_studio render` từ checkout. Lệnh dựng cấp `gsap.min.js` theo trạm. Nếu xem bằng máy chủ tĩnh ở project đã sinh, lấy đúng GSAP đã cấp của trạm vào cạnh `index.html`.

## Làm tập thật

1. Viết câu hỏi bìa, lời kể và lời đáp ở kết. Một cảnh có một hành động hoặc phát hiện mà người xem nhìn thấy. Dùng một vật hoặc ví dụ lặp lại nếu nó giúp nối cả câu chuyện.
2. Tạo bảng ảnh bằng ImageGen tích hợp trong Codex hoặc trình tạo ảnh của Gemini. Dùng bố cục nền giấy trắng ấm, nét bút mực mảnh trầm, màu đất và xanh dịu, chất liệu nhỏ vẫn đọc được khi thu nhỏ. Chọn hình có góc nhìn và tỷ lệ tự nhiên, tách khỏi các vật khác, có biên rõ, không chữ hay khung đè lên. Tạo các trạng thái động cần thiết, giữ cùng tỷ lệ và dấu nhận diện. So mặt, bàn tay, khớp và dáng vật ở khung phát trước khi chia nét. Tạo lại hình chưa đạt.
3. Đặt ảnh gốc, lời nhắc, hồ sơ nguồn, lời kể đã thu và tài sản âm vào thư mục tập. Lấy ảnh từ đúng tệp đã duyệt. Dùng tọa độ cắt hoặc đường biên tách vật ngay trong sơ đồ, giữ nguyên tệp gốc. Kiểm mẫu hình cạnh trạng thái hoàn chỉnh. Từng ảnh có một mã nhận diện.
4. Chép `episode.example.json` làm khởi điểm. Với mỗi vật, đi từ đường bao nhận dạng đến nếp hoặc chi tiết chính, chia mỗi lần nhấc thành đường riêng. Dùng `trace` cho lượt viền và `paint` cho lượt tô trên ảnh đúng vùng. Kiểm tay ở đầu, giữa và cuối nét. Nét chính đi theo tay, chi tiết nhỏ hiện cùng khu vực đã tô. Gỡ hoặc giảm độ đậm nét phác khi ảnh đã hiện đủ để biên không bị đúp.
5. Tách vật hay khớp cần động thành nhóm riêng. Chỉ bắt đầu chuyển động sau lượt tô của nhóm đó. Luồng sáng bám đèn, hơi nước bám vòi, hạt đi theo đường, tay nhân vật xoay tại vai. Chọn động tác có tác dụng kể chuyện. Một tài sản nền đứng yên cần lý do. Giữ tờ giấy và vùng đọc đứng yên.
6. Đặt tiêu đề chính lên bìa ngay đầu video, rồi đưa hình hoặc câu hỏi đầu dẫn thẳng vào lời kể. Giữ khu vực tiêu đề dễ đọc ở kích thước thumbnail. Chọn khung bìa đã hoàn thành và tay đã rút. Nhạc nền dưới lời, tiếng bút khớp lịch chạm giấy. Khi tập có outro thương hiệu, dùng tài sản đã duyệt ở trạm với âm và thời lượng tương ứng. Chờ hết ý cuối trước khi vào outro.
7. Dựng một nhịp có mặt hoặc vật khó nhất, rồi xem ba khung viền, tô dở, hoàn thành. Tiếp tục dựng cả tập. Kiểm bản xuất từ đầu bìa, lúc nhấc bút, bước tô, chuyển động sau tô, điểm cắt, câu chốt và outro. Đối chiếu thumbnail trên màn hình nhỏ và phụ đề tiếng Việt. Ghi bằng chứng và mốc đủ đặt đoạn vào sổ tập.

## Dữ liệu tập

| Khóa | Ý nghĩa |
|---|---|
| `format` | `16:9` hoặc `9:16`. Khổ tọa độ lần lượt là 960 × 540 hoặc 540 × 960. Sắp lại bố cục cho khổ dọc. |
| `assets` | Mã hình, `file` nằm trong thư mục bản kê, `size` kích thước ảnh, `source` và `rights`. Builder chép nguyên byte ảnh. |
| `scenes[]` | `title`, `duration` tính giây theo 30 khung/giây, `layout: "cover"` cho bìa, thêm `lead` và `deck` khi chúng có nội dung. Có thể thêm `labels`, `lines`, `captions`. |
| `objects[]` | `id`, mã `asset`, `crop: [x, y, width, height]` trong hệ ảnh, `at: [x, y]` trên giấy, `scale` và tùy chọn `clip` theo ảnh. |
| `trace` | `time: [đầu, cuối]` tính tương đối trong cảnh. `paths` là đường tâm SVG trong hệ ảnh, một đường liền cho một lần đặt bút. Dùng đối tượng `d, width, weight` để sửa độ rộng phần ảnh lộ và kéo dài nét phức tạp. |
| `paint` | `time` sau viền. `bands` tạo dải tô đi và về trong vùng cắt. Với hình nghiêng, lõm hoặc thon như đèn pin mẫu, khai `paths` bám từng vùng để tránh tô trên phần giấy trống. Mỗi đường tô dùng chung thời gian với đầu bút và âm. |
| `motion` | `type` gồm `glow`, `steam`, `particles`, `shift`, `rotate` hoặc `hold`. Ghi `anchor` trong hệ ảnh, `start` sau tô và `duration`. `shift.offset` tính trong hệ giấy, `rotate.angle` theo độ, `glow.size` và `steam.size` theo hệ ảnh, `particles.path` bắt đầu tại điểm phát. `hold` cần `reason`. |
| `narration`, `music` | Tùy chọn `file, gain`, WAV PCM 16-bit mono hoặc stereo, đặt mốc từ đầu tập. Nếu có lời, chừa đoạn bìa trong tệp lời. Builder hạ nhạc tại chỗ có tiếng và tự phát âm bút ở các đoạn chạm. |
| `hand` | Tùy chọn `file, size, tip, scale` nếu thay ảnh tay. Mặc định dùng ngòi (312, 127) trên ảnh 1024 × 1536. |
| `outro` | Tùy chọn `video` MP4, `audio` nếu tách riêng, `duration` tính bằng giây và khớp mốc khung 30 fps. Tệp ở thư mục của tập, có giấy phép và đã kiểm hình tiếng. |
| `thumbnailAt` | Mốc bìa đầy đủ trong phần thân. Xem giá trị đã dùng ở `delivery.json` rồi xuất JPG 1280 × 720 cho tập ngang. |

Ví dụ gắn lời và outro vào bản kê khi các tệp đã nằm cạnh bản kê.

```json
{
  "narration": { "file": "input/voice.wav", "gain": 0.92 },
  "music": { "file": "input/music.wav", "gain": 0.20 },
  "outro": { "video": "input/ending.mp4", "audio": "input/ending.wav", "duration": 10.5 },
  "thumbnailAt": 6.1
}
```

`build.cjs` tạo project mới và giữ file đầu vào. Lệnh kiểm kích thước ảnh, giọng có đủ chỗ trước outro, độ dài tài sản outro, lịch dùng đầu bút và thứ tự tô trước động. Khi sửa nội dung, giữ bản kê làm nguồn và sinh project khác. Repo chứa ảnh mẫu đèn pin và ảnh tay được tạo riêng. Nhạc, giọng, outro thương hiệu và file xuất của tập nằm trong trạm.

Ảnh mẫu đèn pin và pin trong `assets/flashlight-study.png` là vùng cắt chứa hai vật từ hình do Codex ImageGen tạo. Cảnh mẫu dùng chính tệp PNG này để hiện chi tiết. Ảnh tay và điểm neo có hồ sơ ở [hướng dẫn Doodle](../README.md).
