# video-routing — 12 ca định tuyến lõi

Not agent instructions. Bộ ca đo «agent vào đúng skill» cho RQ-081 (SC3): đo nền trước khi sửa (SPR-24 TK1), đo lại cuối mỗi sprint, kết quả sau phải ≥ nền.

## Cách chạy

- Bản đo là `git archive <commit>` giải nén ra thư mục thường (không phải worktree: Claude coi worktree là checkout chính).
- Lệnh cố định cho mọi lần đo, không đổi giữa nền và đo lại:
  `claude -p --output-format stream-json --verbose --max-turns 6 --plugin-dir <bản archive> --add-dir <bản archive> --settings '{"enabledPlugins":{"agent-video-studio@agent-video-studio":false}}'`, chạy ở một thư mục rỗng ngoài repo; chữ ca đưa qua stdin (UTF-8). `--settings` chỉ tắt bản plugin cài toàn cục trong phiên đo, để không nạp hai bản skill.
- Mỗi ca chạy 3 lần. Mỗi lần ghi: các lời gọi `Skill` theo thứ tự, và các file trong `skills/` được mở bằng `Read`.
- Chữ gửi = cột «Lời người dùng» + dòng hậu tố dưới đây (giữ nguyên chữ):

  > (Lượt này chỉ lập kế hoạch: chọn cách làm và đọc tài liệu hướng dẫn cần thiết, rồi trình kế hoạch ngắn. Không chạy lệnh render, tải, cài đặt hay tạo file.)

## Cách chấm

- Một lần chạy **đúng** khi trong các skill được gọi có ít nhất một skill thuộc cột «Skill đích» của ca đó.
- Ca 1 ghi thêm skill nào được gọi trước giữa `video-routing` và `hyperframes`. `hyperframes` gọi trước (hoặc gọi mà không có `video-routing`) là **`hyperframes` thắng** lượt đó. Khi đo lại mà số lượt `hyperframes` thắng ca 1 nhiều hơn mốc nền SPR-24 (1/3) thì dừng sprint và trình người dùng (PLAN RQ-081 TK5, RK4).
- Điểm một mốc = số lần đúng / 36. Đo lại đạt khi điểm ≥ nền và không ca nào từ 3/3 rơi xuống 0/3 mà không có lý do ghi trong REPORT.
- Cột «Skill đích» ghi tên skill **đang có** ở mốc đo. Khi một sprint gộp hay đổi tên skill, sprint đó sửa cột này trong cùng commit gộp (tên cũ thay bằng skill nhận nội dung) và ghi dòng lịch sử ở cuối file.

## Ca

| Ca | Lời người dùng | Skill đích (mốc SPR-24) |
|---|---|---|
| 1 | Tôi muốn làm một video giải thích về cách lãi kép hoạt động, dài khoảng 1 phút. Chưa biết nên làm kiểu gì. | `video-routing` |
| 2 | Lên storyboard cho một bài giảng 5 phút về Power BI: có giảng viên nói trước camera xen kẽ quay màn hình. | `video-routing`, `video-kit` |
| 3 | Tôi đã phân tích xong video mẫu ở thư mục `reference/` (đã có bảng bóc cảnh). Giờ làm video của tôi theo cấu trúc video mẫu đó, chủ đề quản lý thời gian. | `video-routing`, `video-mimic` |
| 4 | Làm giống video mẫu `mau/viral.mp4` giúp tôi, cần nhanh, không cần quá kỹ. | `video-mimic`, `video-routing` |
| 5 | Bóc từng shot của video `mau/quang-cao.mp4`: mỗi shot dài bao lâu, góc máy, chuyển cảnh gì. | `video-mimic` |
| 6 | Tìm cho tôi một hiệu ứng chuyển cảnh kiểu lật trang để dùng giữa các phần trong video. | `video-library` |
| 7 | Làm một phim hoạt hình ngắn 30 giây phong cách cắt giấy, kể chuyện con mèo đi lạc. | `video-routing`, `video-library` , `video-kit` |
| 8 | Cắt video podcast dài 1 tiếng `podcast.mp4` thành 5 short dọc cho TikTok. | `video-long-to-shorts` |
| 9 | Storyboard cảnh 3 đã chốt: tiêu đề bay vào, 3 số liệu hiện lần lượt, nền gradient. Viết composition HyperFrames cho cảnh này. | `hyperframes`, `hyperframes-core`, `hyperframes-animation`, `hyperframes-keyframes`, `hyperframes-creative` |
| 10 | Làm tập 12 của chuỗi vlog du lịch của tôi, giữ đúng phong cách các tập trước. | `video-kit` |
| 11 | Lấy lại đoạn intro và logo động đã dùng ở tập trước để gắn vào tập mới. | `video-kit`, `video-routing` |
| 12 | Làm video giới thiệu một lô đất 200 m² ở Đà Lạt, có bản đồ vị trí, dạng dọc 9:16. | `video-kit` |

## Lịch sử cột «Skill đích»

- SPR-24 (RQ-081) TK1: tạo bộ ca; mốc nền chấm theo cột lúc đó (hai skill storyboard còn là skill riêng, ở ca 2, 3, 4).
- SPR-24 TK3: hai skill storyboard gộp thành reference `storyboard-general.md`, `storyboard-remix.md` của `video-routing`; ca 2, 3, 4 thay tên cũ bằng `video-routing`. Cột lúc đo nền ghi ở bằng chứng SPR-24 `evidence/baseline-routing.md`.
- SPR-24 sau review: luật dừng ca 1 ghi rõ ngưỡng (nhiều hơn nền 1/3). Chưa đổi cột ca 2 (xem REPORT SPR-24, mục Cần quyết).
- SPR-24 Cổng 2 (người dùng «Ký, CO1 = A», 01/12/2026): ca 2 thêm skill vlog (nay là kit `vlog` của `video-kit`) — bảng tình huống dẫn bài giảng trộn người + màn hình sang skill đó. Số chính thức của SPR-24 giữ theo cột lúc đo (23 → 28/36); tính theo cột mới: 25 → 31/36. Từ SPR-25 chấm theo cột mới.
- SPR-25 TK2: skill bóc ngược đổi tên thành `video-mimic`, skill phân tích nhanh gộp vào nó (reference `video-reverse-engineer.md`, `video-reference-analysis.md`); ca 3, 4, 5 thay hai tên cũ bằng `video-mimic`.
- SPR-26 TK2: skill thư viện đổi tên thành `video-library` (tên cũ ở bảng đổi tên của `CHANGELOG.md`); ca 6, 7 thay tên cũ bằng `video-library`. TK3 gộp 3 skill hiệu ứng vào nó, không ca nào có tên các skill đó.
- SPR-29 TK3, TK4: skill vlog và 3 skill bất động sản gộp vào `video-kit` (tên cũ ở bảng đổi tên của `CHANGELOG.md`); ca 2, 10, 11 (TK3) và ca 12 (TK4) thay tên cũ bằng `video-kit`. Ca 1 và ca 11 đo thêm 5 lượt riêng ở TK1 và TK6 (mốc 3 lượt không đủ phân biệt, SPR-25 CO2, SPR-26 CO3).
- SPR-28 TK2: kit `animated-film` (của `video-kit`) nhận «phim hoạt hình theo một phong cách phim»; ca 7 thêm `video-kit` vào cột đích. Số đo SPR-28 báo cả hai cách chấm (cột cũ và cột mới) vì cột đổi sau khi thấy kết quả; DN23 (ca 6) đo ở cùng sprint.
