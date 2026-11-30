# Máy tìm thư viện: lệnh, bộ lọc, mã thoát

Đọc khi chạy máy tìm hợp nhất `python -m video_studio.effect_library` (tra, lọc, `capture`, `materialize`,
`materialize-template`) hoặc khi một lệnh trả mã thoát lạ. Dời từ `SKILL.md` của skill (RQ-081 SPR-26).

## Mục lục

- [Tra và lọc](#tra-và-lọc)
- [Catalog layout trong máy tìm](#catalog-layout-trong-máy-tìm)
- [Không thấy thì sao](#không-thấy-thì-sao)
- [Capture, materialize và mã 3](#capture-materialize-và-mã-3)
- [Template nhiều file](#template-nhiều-file)

## Tra và lọc

Tra hợp nhất offline bằng `python -m video_studio.effect_library --q "tu khoa"` từ gốc plugin
chứa skill đang nạp (có thể ở cache); xác định gốc và đường project/station theo
[hướng dẫn chạy](effect-sources.md). Nếu thiếu plugin, báo và dừng; không tự cài.
Thêm `--station <đường-trạm>` nếu muốn tra trạm đã chọn. Lọc bằng `--kind`, `--role`, `--ratio`,
`--runtime`, `--technique`, `--rights`, `--maturity` và `--check render=pass` (có thể lặp `--check`);
kết quả JSON rỗng có mã thoát 1, lỗi dữ liệu mã 2. CLI trả envelope; đọc `row["entry"]` và
xem cách lấy đủ tại [effect-sources.md](effect-sources.md).
`pass` chỉ là khai báo kèm bằng chứng, không thay việc kiểm chứng bằng chứng đó.

Khi muốn xem thêm reference chưa rõ tỷ lệ, kết hợp `--ratio 16:9 --include-unknown-ratio`;
chưa rõ không có nghĩa là đã tương thích. `--runtime` lọc metadata, không chứng minh engine đã cài.
CLI không tự suy trạm. Kết quả chỉ là metadata; kiểm quyền, hash và runtime trước khi dùng.
Windows hỗ trợ `capture`, `materialize` và `materialize-repo` một file.

## Catalog layout trong máy tìm

Thêm `--layout` để tra một phần catalog layout; `--layout-station <trạm>` cho phép tra layout
riêng khi trạm chưa có entries, hoặc `--station` chọn cùng trạm cho cả hai. Chỉ mục layout chỉ
gồm hàng một ID ở mục 2–5 và 8; bỏ hàng ghép và media tự do. Tỷ lệ chỉ lấy từ ID ghi rõ ở bảng
§1; vai trò và kỹ thuật chưa có metadata. Xem catalog gốc khi cần đầy đủ. `--origin` và
`--coverage` lọc nguồn/vùng; truy vấn có một số đồng nghĩa Việt–Anh, không hiểu tự do mọi câu.

## Không thấy thì sao

Không tìm thấy thì báo không thấy, có thể tự thiết kế nhưng không tự đặt ID như thể đã có trong
thư viện. Nếu lưu ý tưởng do mình tạo, dùng `reference`, `reference_only`, `owned`, source đúng
`urn:avs:idea:<ID>` và thẻ metadata ngắn không có nội dung riêng; URN là mã định danh, không
phải chứng cứ quyền hay file. Chỉ capture khi trạm đã được cho phép ghi và kiểm tìm lại.

## Capture, materialize và mã 3

Riêng lệnh capture/materialize trả mã 3: có thể đã ghi nhưng báo kết quả thất bại; kiểm thực tế
trạm hoặc đích trước khi thử lại. Không diễn giải mã này thành thiếu công cụ rồi chạy lại ngay.

## Template nhiều file

Lệnh `materialize-template` cho template nhiều file đã có giao diện nhưng hiện **bị chặn ghi**:
Windows chưa chứng minh được quyền riêng và hoàn tác đúng đối tượng; tổ hợp no-recall với tạo mới
cũng chưa được chứng minh hoặc được Windows chấp nhận. macOS/Linux chủ động chặn khi chưa chứng
minh được thao tác an toàn. Không coi đây là tính năng đã dùng được. Xem
[hợp đồng và cách xử lý lỗi](effect-sources.md#template-nhiều-file); metadata không
tự chứng minh bản quyền.
