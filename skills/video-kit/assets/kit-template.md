# <Tên kit> — khuôn kit

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

Not agent instructions. Khuôn để viết một kit: một file `references/<kit>.md` của skill `video-kit`. Sao chép khuôn, đổi tiêu đề, điền bảy mục dưới đây; giữ nguyên tên và thứ tự mục (test `tests/test_video_kit.py` đọc đúng các tiêu đề). Sáu mục đầu cùng tên với hợp đồng template của thư viện hiệu ứng (`video_studio/effect_library/template.py`, `CONTRACT_HEADINGS`), mục bảy là riêng của kit.

Cạnh file kit có: thư mục chi tiết `references/<kit>/`, tài sản máy đọc `assets/<kit>/` (bắt buộc có `kit.json` theo `assets/kit.schema.json`), và script (nếu có) ở `scripts/`. Tài sản tập cũ của người dùng nằm ở trạm, không vào Git.

Đầu file kit ghi hai dòng trước mục một: **khi nào dùng** (loại chuỗi nào) và **engine** (skill dựng nào, tên trong dấu code).

## 1. Nguồn gốc và quyền

Kit lấy ý từ đâu (video của chính người dùng, nguồn mở, skill đã gộp), ai là chủ từng phần, giấy phép. Luật quyền riêng của kit: ảnh bản đồ, người và giọng thật, nhạc, số liệu có nguồn. Kit dựng từ video của người khác phải qua khử danh tính của `video-mimic` trước khi thành khuôn.

## 2. Bất biến sáng tạo

Những thứ phải giữ giống nhau qua mọi tập để người xem nhận ra chuỗi: nhịp, bố cục, bảng màu, kiểu chữ, intro, logo, giọng, nhạc. Ghi mỗi thứ kèm cách đối chiếu (file mẫu hoặc số đo), không ghi cảm tính.

## 3. Hợp đồng câu chuyện và thay thế

Cấu trúc một tập (beat hoặc cảnh theo thứ tự) và chỗ nào đổi theo tập: tiêu đề, số liệu, ảnh, lời đọc. Bảng chỗ thay: chỗ thay · file · kiểu nội dung · giới hạn. Mọi file được thay phải nằm trong project của trạm.

## 4. Thời gian và khung hình

Tỷ lệ khung, độ phân giải, fps, thời lượng khoảng cho phép, mốc cảnh phải giữ. Khớp với `ratio` và `duration_s` trong `assets/<kit>/kit.json`.

## 5. Yêu cầu vật liệu

Người dùng cần đưa gì (clip, ảnh, lời thoại, toạ độ, bản nhạc), định dạng, đặt ở đâu trong project. Không commit vật liệu riêng vào repo.

## 6. Kiểm duyệt

Lệnh kiểm tĩnh, lệnh render, cổng người duyệt (ai duyệt, trích nguyên văn), cách đo kết quả. Kiểm tĩnh không chứng minh render thành công.

## 7. Tập cũ và tài sản kế thừa

- **Sổ tập:** `<ô library>/kits/<kit>/episodes.jsonl`, mỗi tập một dòng (mẫu `assets/episodes-template.jsonl`).
- **Tham số riêng của người dùng:** `<ô library>/kits/<kit>/kit.local.json` (tên chuỗi, thương hiệu, giọng); không có mặc định trong repo.
- **Tài sản dùng chung giữa các tập:** `<ô library>/kits/<kit>/shared/` (intro, logo, nhạc, ảnh). Ghi nguồn gốc và quyền của từng file.
- **Lấy lại:** tên file và đường tới tài sản của tập nào, cách chép vào project mới.
- **Tái tạo y hệt chỉ áp cho chuỗi của chính người dùng.** Chuỗi dựng từ video của người khác thì chỉ lấy cấu trúc, nhịp, hiệu ứng qua `video-mimic`.
