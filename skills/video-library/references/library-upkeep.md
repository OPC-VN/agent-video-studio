# Nghĩa vụ giữ thư viện còn sống

Đọc khi dựng xong một pattern dùng lại được, tìm được nguồn online hữu ích, cần đổi tier một template, hoặc định ghi
vào catalog (trạm hay repo). Dời từ `SKILL.md` của skill (RQ-081 SPR-26).

Áp cho catalog **đang dùng**, trong phạm vi người dùng đã giao quyền ghi:

- Khi tạo được pattern hoặc tìm được tài nguyên hữu ích có thể dùng lại, chủ động bổ sung entry và
  index vào thư viện phù hợp trong phạm vi project được giao, kèm nguồn và trạng thái kiểm. Lưu tại
  trạm được chọn khi có quyền ghi và đủ quyền sử dụng; không cần hỏi lại chỉ vì thao tác capture.
  Đưa vào repo phải qua kiểm quyền, dữ liệu riêng và review. Chỉ tra cứu thì không ghi.
- Capture component hoặc prompt mới: điền `description` ngắn về mục đích, đầu vào/đầu ra, tham số,
  cách dùng và giới hạn; ghi “chưa biết” nếu chưa xác minh. Giữ nguồn và trạng thái kiểm riêng;
  thẻ cũ thiếu `description` vẫn hợp lệ.
- Dựng xong một pattern đang ở tier `NEW` → đề xuất đổi tier (S/A), trỏ tới nguồn code và ghi
  bằng chứng; chỉ cập nhật catalog khi được giao quyền ghi.
- Khi đang dựng video trong phạm vi được ghi trạm và phát hiện nguồn online mới hữu ích để tái dùng,
  lập thẻ liên kết `reference_only` kèm nguồn, quyền và trạng thái kiểm; kiểm tìm lại qua chỉ mục
  chung. Nếu chưa rõ quyền, giữ `unknown` và chỉ lưu metadata liên kết, không chép nội dung nguồn.
  Việc chưng cất, đóng gói hoặc phân phối nội dung vẫn cần kiểm quyền và phạm vi riêng.
- Sửa một template theo yêu cầu riêng của một số báo thì **đừng** sửa vào thư viện: thư viện là
  cái dùng lại được, không phải nhật ký của một số báo.

Hai luật nội dung được catalog nêu chi tiết: chữ phụ đề tô **từ khoá**, và bản công khai **không lộ tên công cụ
nội bộ**.
