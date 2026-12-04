# Nét vẽ, camera và hoạt họa trên giấy

## Từ lời kể tới hình có thể vẽ

1. Gạch dưới người hoặc vật, động từ, mối quan hệ và kết quả trong từng câu. Ví dụ, «bé nghe tiếng mưa và mở ô» cần bé, hạt mưa chạm đất, tay kéo cán, ô mở và mưa trượt khỏi mép ô. Một chiếc ô hiện sẵn bỏ mất hành động chính.
2. Chọn thứ tự mà người xem hiểu khi hình còn dang dở. Ví dụ vẽ dáng người trước, ba lô sau, rồi cánh tay vẫy. Chia chữ thành nét hoặc từ. Với tiếng Việt, kiểm dấu đi cùng đúng chữ kể cả khi xuống dòng. Giữ cụm chữ trong khung đủ lâu để đọc thành tiếng.
3. Tách bộ phận cử động, đặt điểm xoay ở khớp hoặc điểm phát. Tiến trình mặc định là phác, viền, màu rồi chuyển động. Có thể bỏ phác hoặc giới hạn màu ở vài chỗ nếu nhịp kể cần nhanh.
4. Mỗi cảnh có điều khơi tò mò và một hình trả lời. Sau nét cuối, dành một khoảng giữ để người xem thấy hành động hoặc nhìn sang kết quả. Giảm chuyển động phụ quanh vùng cần đọc chữ.

## Tay và đầu bút

- Dựng nét bằng SVG có đường tâm thật và thứ tự vẽ rõ. Một đường kín dùng cho mảng màu, một đường tâm dùng cho nét hoặc vệt tô. Chia mọi đoạn rời thành path riêng. Tính độ dài cung trong hệ tọa độ giấy. Dùng cùng tiến độ cho phần nét đã lộ và tọa độ ngòi từ `getPointAtLength()`. Với nhóm có phép biến đổi riêng, đưa điểm về hệ tọa độ giấy trước khi đặt tay.
- Đo điểm ngòi trên tệp tay ở đúng kích thước hiển thị. Đặt lớp ảnh lệch âm theo điểm ngòi, xoay quanh điểm đó rồi mới đặt lên giấy. Giữ cổ tay ổn định và chỉ đổi góc nhỏ theo hướng bút. Khi đi qua góc gấp, ưu tiên vị trí ngòi và chia nét nếu tư thế che quá nhiều.
- Lịch mỗi nét gồm khoảng tì và khoảng nhấc. Khi nhấc, tắt cọ, cho ngòi di chuyển theo cung hoặc rút tay. Kiểm đầu, giữa và cuối nét ở mức phóng lớn nhất. Chọn sai số mục tiêu tối đa một bề rộng nét và soi trên bản xuất.
- Khi tô, để đường biên của vật cắt phần màu thừa. Với cảnh gần có tay tô, mặt trước vùng màu phải theo đường tay quét. Có thể tô bằng các vệt song song có điểm nhấc giữa các lượt.
- Với bản ImageGen, viền và lượt tô mở cùng ảnh gốc. Viền dùng vệt hẹp, tô dùng vệt đủ phủ vùng đã khoanh. Chỉ phần ngòi đã đi qua được mở. Dùng các dải chồng mép nhẹ hoặc vẽ từng vùng thủ công để màu không còn khe trắng. So ảnh sau tô với đúng vùng cắt của ảnh gốc.

## Camera trên tờ giấy

- Dùng một hệ tọa độ cho giấy, nét, tay, điểm phát khói và đường hạt. Giữ nguyên tọa độ nền khi đầu bút đang vẽ. Đặt vị trí hình và biên của khung trước để cổ tay đủ khoảng trống.
- Với bản ImageGen, đổi cảnh bằng cắt thẳng và giữ nguyên khung cả tập. So phép biến đổi của khung và hai điểm nền cách nhau ở đầu, giữa và cuối nét để phát hiện lệch, xoay và phóng. Với biến thể lướt đã được chọn riêng, chỉ dịch vùng nhìn khi tay đã rút, giữ ít nhất một mốc chung giữa hai vùng và dừng máy trước nét tiếp theo.
- Lập timeline hữu hạn và lấy trạng thái theo thời gian tuyệt đối của composition. Dùng pha và tuổi hạt tính sẵn hoặc số ngẫu nhiên có seed. Khi vùng tạm nằm ngoài khung, thời gian của lửa, khói và đối tượng vẫn tiến.

## Chuyển động theo đối tượng

| Đối tượng đã vẽ | Chuyển động | Kiểm trong video xuất |
|---|---|---|
| Người | Xoay quanh khớp vai khi vẫy, đổi dáng chân khi bước, chớp mắt hoặc nhìn theo vật | Chân bám đất, tay xoay tại vai, giữ cùng dáng nhận diện |
| Khói từ điếu thuốc, ấm, bếp | Sinh từ đầu điếu, vòi hoặc chân nguồn, cuộn và nhạt khi lên cao | Nguồn bám vật khi camera lướt, khói tiếp sau khi vẽ và khi quay lại |
| Lửa | Giữ chân ngọn lửa, đổi dáng lưỡi, cho tia nhỏ bốc lên và tắt | Lửa cháy sau nét cuối, tiếng tí tách nhẹ đúng lúc |
| Đường hoặc mũi tên | Vẽ thân tới ngọn, rồi phát hạt theo khoảng cách dọc đường cong từ đầu đến đích | Hạt đúng chiều và xuất hiện sau khi đường đã vẽ |
| Bong bóng thoại | Đuôi neo gần miệng, mặt bóng nở nhẹ, giữ chữ ổn định | Nhìn rõ ai nói, chữ nằm trong bóng |
| Bong bóng suy nghĩ | Chấm nổi từ gần đầu, mép mây trôi nhẹ quanh điểm neo | Hiểu là suy nghĩ và đọc được ý khi camera dừng |

Đối chiếu hai lần tua ở mốc đầu nét, lúc tiếp xúc, nhấc, chuyển vùng, quay lại và gần hết video.
