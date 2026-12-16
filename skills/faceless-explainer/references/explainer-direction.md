# Chỉ đạo hình cho video giải thích

> Nguồn [doorlessai/explainer-video](https://github.com/doorlessai/explainer-video/tree/94d8889b0caa869d4d901c31a4327c115c728095) · SHA `94d8889b0caa869d4d901c31a4327c115c728095` · MIT · © 2026 Crazy Mei.
> Từ nguồn, tài liệu diễn đạt lại các ý về câu tả hình, phép thử hai giây không chữ, hạng mục
> ngân sách chữ, dựng hình tăng dần và giữ bố cục cuối 0,8–1,2 giây, vùng an toàn và bốn
> tiêu chí tự xem ảnh khung. Các con số, ví dụ và cách mở màn ghi tên OpcOS là phần OpcOS bổ sung.

## Từ lời đọc đến hình

- **Viết một dòng tả hình cho mỗi cảnh.** Ghi người xem nhìn thấy gì, thứ gì đổi và
  kết quả hiện ra ở đâu. OpcOS minh họa bằng cảnh «Ba phiếu cùng chạy vào một hàng đợi,
  rồi từng phiếu đi qua cửa xử lý». Câu này đủ cụ thể để người dựng phác bố cục và chọn chuyển động.
- **Thử hai giây không chữ.** Ẩn chữ trên màn hình và tắt tiếng, rồi xem hai giây
  đầu của cảnh. Người xem cần nhận ra vật chính đang làm gì hoặc quan hệ nào đang
  được minh họa. Nếu phải đoán, đổi bố cục, hướng chuyển động hoặc thứ tự xuất hiện.
- **Chốt ngân sách chữ trước khi dựng.** Theo gợi ý khởi điểm do OpcOS tự đặt, mỗi cảnh có
  một cụm chữ chính (3–7 từ) và tối đa ba nhãn nếu hình cần chú giải (1–4 từ mỗi nhãn).
  Ưu tiên thuật ngữ, số liệu có trong nguồn và đơn vị đo. Đọc thử
  ở kích thước phát thực tế, rồi rút chữ nếu thời gian hiển thị quá ngắn.
- **Dựng hình tăng dần.** Cho thấy vật chính trước, thêm từng thành phần đúng nhịp
  lời đọc, rồi nối, so sánh hoặc làm nổi kết quả. Khi ý đã hiện rõ, giữ bố cục cuối
  **0,8–1,2 giây** để người xem kịp đọc hình trước khi chuyển cảnh.

## Năm cách mở màn trong ba giây

Nguồn nêu hạng mục «5 công thức mở màn 3 giây». Nội dung từng cách dưới đây là diễn giải của OpcOS.

| Cách mở | Hình trong ba giây đầu |
|---|---|
| Cho thấy kết quả trước | Hiện kết quả hoàn chỉnh, rồi chuyển về trạng thái ban đầu để chuẩn bị giải thích cách đạt kết quả đó. |
| Đặt hai trạng thái cạnh nhau | Cùng một vật ở hai phía. Làm nổi đúng một điểm khác biệt mà phần tiếp theo sẽ giải thích. |
| Nêu câu hỏi bằng hình | Cho vật đi đến một điểm rẽ chưa có đích. Câu hỏi ngắn đặt đúng chỗ người xem cần nhìn. |
| Làm rõ một trục trặc | Cho hành động bắt đầu theo dự đoán rồi dừng tại một điểm vướng có thể thấy được. |
| Cho một con số có ngữ cảnh | Hiện số liệu cùng đơn vị và mốc so sánh, chẳng hạn một cột vượt vạch giới hạn. |

Chọn cách mở khớp với điều video sẽ giải thích. Đến giây thứ ba, người xem cần nhận ra
câu hỏi hoặc kết quả mà đoạn sau sẽ làm rõ.

## Vùng an toàn

Tọa độ tính bằng pixel từ góc trên trái. Đặt chữ, số liệu và hành động chính trong vùng
an toàn. Căn lại bố cục khi đổi tỷ lệ khung hình.

| Tỷ lệ | Kích thước khung | Vùng an toàn |
|---|---|---|
| 16:9 | 1920 × 1080 | `x 96–1824`, `y 72–988` |
| 9:16 | 1080 × 1920 | `x 72–1008`, `y 140–1700` |

## Bốn tiêu chí tự xem ảnh khung

Người dựng tự xem ảnh khung ở đầu cảnh, lúc chữ và hình xuất hiện dày nhất và ở đoạn
giữ cuối. Đối chiếu hai ảnh ở hai thời điểm để xem chuyển động.

1. **Chữ cách mép khung ít nhất 14 px.** Kiểm cả chữ ở vị trí xa nhất trong chuyển động
   và đối chiếu với vùng an toàn của tỷ lệ đang dựng.
2. **Phần chồng lấn tối đa 32%.** Ước lượng phần bị che trên vùng chữ hoặc hình cần đọc.
   Dời thành phần che khuất nếu phần giao vượt ngưỡng.
3. **Khung có chủ thể.** Tại mỗi mốc kiểm, người xem tìm được vật, sơ đồ hoặc dấu mốc
   mang ý của cảnh.
4. **Cảnh có chuyển động.** So hai ảnh khung để xác nhận bước thay đổi mà câu tả hình
   đã nêu. Giữ hình ở cuối cảnh để người xem có thời gian đọc kết quả.
