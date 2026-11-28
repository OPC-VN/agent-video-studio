# Thư viện hiệu ứng tham chiếu bản đồ

## Mục lục

- [Chọn cách kể](#chọn-cách-kể)
- [Danh sách hiệu ứng](#danh-sách-hiệu-ứng)
- [Công thức ghép cảnh](#công-thức-ghép-cảnh)
- [Kiểm trước khi chọn](#kiểm-trước-khi-chọn)

Các mốc ghi theo giây của bốn mẫu đã quan sát. Dùng để nhận lại cơ chế hình ảnh. Khung mẫu, kết luận chi tiết theo cảnh và tên file nguồn nằm ở hồ sơ tham chiếu trong trạm video. Những công thức dưới đây là đề xuất mới. Ước lượng thời gian dựng của công thức chỉnh theo lời đọc và kích thước bản đồ.

## Chọn cách kể

| Cách kể | Phù hợp nhất | Chuỗi cảnh đề xuất | Dữ liệu cần có |
|---|---|---|---|
| **Ven nước và kết nối** | Lô ven sông, khu du lịch, cầu, bến | Lao xuống → tô mặt nước → vẽ đường bờ → cận cảnh thực địa → mở vùng kết nối → câu hỏi cuối | Điểm ghim, đa giác nước, tuyến thật. Footage có thể lược |
| **Từ quy hoạch đến từng tầng** | Đại đô thị, tổ hợp, chung cư có hồ sơ | Vùng quy hoạch → trục chính → khối công trình → tầng điển hình → căn tách ra → quay về vùng | GeoJSON, footprint, cao độ và mặt bằng có quyền |
| **Công trình hiện lên** | Một công trình có hình khối là trọng tâm | Viền chân → quét lưới → dựng khối → giữ góc nhìn → thu khối hoặc kết | Footprint. Thêm khối minh họa hoặc model được phép |
| **Đọc lô và tiện ích** | Một lô có ranh và số đo cụ thể | Từ vùng về lô → xã/tỉnh → A×B → khoảng cách → bán kính có ghim → câu hỏi cuối | Ranh theo cấp, đa giác lô, hai điểm đo, danh sách điểm tiện ích |
| **Tin tức hoặc giải thích trung lập** | Dự án, hạ tầng, so sánh vị trí | Số lớn → ghim và xoay → thẻ nguồn → một tuyến thật → câu hỏi cuối | Điểm ghim, số liệu có nguồn, hai đầu tuyến công cộng |

## Danh sách hiệu ứng

| Hiệu ứng | Bằng chứng mẫu · giây | Cách tái dựng | Công cụ và điều kiện |
|---|---|---|---|
| Vệt nhòe hướng tâm | 1 · 2,55–3,19 và 19,16–19,80. 4 · 0,46–1,26 | Giữ tâm zoom ở điểm định vị, đẩy blur theo tốc độ zoom. Bật lại chữ phổ thông sau khi nền nét. | Dùng ngay bản nhòe ngắn có sẵn. Nhòe có tia như mẫu cần lớp bổ sung. |
| Chớp màu khi đổi tỷ lệ | 2 · 15,07–15,39 | Đưa lớp sáng lên đúng giữa vùng rộng và cận. Vào cảnh mới thì hạ sáng trước khi hiện chi tiết. | Dùng ngay lớp chớp HyperFrames. Mức sáng và thời lượng lấy theo bài dựng mới. |
| Cắt theo điểm neo | 2 · 33,04–33,20; 43,87–44,03; 76,54–76,70. 4 · 13,47–13,63 | Giữ điểm chú ý gần cùng vị trí khung. Đổi dứt khoát khi thay tỷ lệ hoặc loại bản vẽ. | Có thể ghép hai clip camera bằng HyperFrames. Cần hai cảnh được chuẩn bị riêng. |
| Nhãn bám mặt đất | 1 · 4,40–10,30. 4 · 15,20–19,58 | Đặt nhãn theo tiếp tuyến đường hoặc góc cạnh lô. Khi nghiêng mạnh, giữ nhãn đứng đọc bằng neo điểm. | Nhãn đứng bám tọa độ có sẵn. Chữ chạy theo đường hoặc mặt phẳng cần thêm lớp chiếu. |
| Tô lòng sông và luồng nước | 1 · 3,35–10,14 | Tô polygon mặt nước bán trong. Khi cần, vẽ nét minh họa bên trong dòng nước và làm nổi ngã giao. | Cần đa giác mặt nước có nguồn. Tra phần mặt nước của `real-estate-location-video`. |
| Áo đường, tim đường và nhãn trục | 1 · 6,60–10,14. 2 · 4,95–8,25 | Vẽ đường thành ba lớp: quầng rộng, thân sáng, nét đứt tim đường. Căn nhãn theo hướng tuyến. | Đường hiện dần có sẵn. Tim đường và nhãn chạy dọc dùng lớp bản đồ bổ sung. |
| Ranh hành chính lồng nhau | 4 · 8,90–13,62 | Ghim lô đứng xuyên hai cấp. Hiện viền cấp nhỏ trước, kéo rộng rồi bật viền cấp lớn có sắc khác. | Dùng `land-plot-map-video` và hai ranh từ nguồn được phép. |
| Vùng quy hoạch theo lớp | 2 · 1,65–15,18; 81–93,76 | Viền từng polygon mảnh, ít đục và giữ đường tiêu điểm. Khi so ba vùng, mỗi màu có nhãn riêng. | Cần GeoJSON hoặc KML theo phạm vi đã duyệt. Các vùng có thể dựng bằng lớp GeoJSON từ `real-estate-location-video`. |
| Đa giác lô và nhãn A×B | 4 · 13,62–19,58 | Vào cận cảnh trước khi điền màu. Chỉ gắn nhãn kích thước sau khi cạnh đọc được trong khung. | Dùng template `land-plot-map-video` cùng đa giác thật. Với lô méo, ghi đúng hai cạnh được đo. |
| Thẻ giữ điểm gốc | 1 · 2,71–41,82. 2 · 19,80 và 77,55 trở đi | Giữ thẻ nhỏ khi đổi camera. Khi bản đồ kéo rộng, có thể đổi sang thẻ ghim chứa ảnh đơn giản. | Thẻ chữ neo tọa độ có sẵn. Bản thẻ chứa ảnh cần ảnh riêng và thiết kế thêm. |
| Cửa sổ footage thực địa | 1 · 10,62–19,64 | Hiện ảnh hoặc footage trong dải giữa. Đổi góc cùng khung, rồi thu cả cửa sổ về điểm neo. | HyperFrames ghép được video đã cấp quyền. Cần thêm khung và hoạt hình cho nhóm footage + nhãn. |
| Tuyến kết nối theo thứ tự | 1 · 28,58–39,63 | Giữ ghim dự án. Mỗi nhịp bật tên và vẽ một nhánh, giảm sáng phần đã giải thích khi tuyến mới xuất hiện. | Mã bản đồ có một tuyến chính và tối đa hai tuyến phụ. Nhãn động cho từng tuyến phụ cần bố trí riêng. |
| Mạng nhánh và nút giao | 2 · 20–33,18 | Cho thấy trục chính rồi nhóm các nhánh phụ quanh nó. Bật nhãn ở nút mang ý nghĩa cho câu đọc. | Có thể chuẩn bị lớp GeoJSON riêng. Mạng nhiều nhánh cần lớp đồ họa bổ sung ngoài ba tuyến có sẵn. |
| Cung nối biểu thị liên hệ | 1 · 39,63–41,82. 2 · 80,85–93,76 | Dùng cung để nói về hướng kết nối hoặc quan hệ giữa hai vùng. Cho icon chạy theo độ dài cung nếu cần. | `connector` vẽ cung minh họa có sẵn. Icon chạy và nhãn từng cung dùng thêm lớp HyperFrames. |
| Đường chim bay dạng nét đứt | 4 · 20,22–22,07 | Bắt đầu ở ghim lô, kết thúc tại tâm đích. Giữ hai đầu trong khung đủ thời gian đọc. | Template lô đất dùng được với hai tọa độ. Ghi khoảng cách chim bay bằng phép đo theo tọa độ. |
| Vòng bán kính và ghim tiện ích | 4 · 22,23–26,74 | Vòng nở quanh điểm gốc. Sau đó lần lượt hiện chấm và pin theo nhóm. Cố định chú giải màu của từng loại. | Template lô đất có vòng theo mét. Vùng đi trong N phút cần đường bao định tuyến riêng và thông tin phương thức. |
| Hai dãy chú thích quanh đối tượng | 2 · 36,30–43,98 | Cho thẻ đi ra từ sát thân công trình. Giữ đường dẫn ngắn và dịch lên/xuống khi thẻ cấn nhau. | Cần dàn trang HyperFrames riêng. Dùng nhãn ngang ở phía có chỗ đọc. |
| Lưới quét mặt bằng | 3 · 0,84–2,57 | Chia ô theo mặt phẳng chân công trình. Cho lưới hiện dần nhưng giữ viền đất ổn định. | Cần SVG hoặc lớp lưới theo footprint đã duyệt. Có thể làm riêng trên một cảnh top-down. |
| Khối mọc và dải hạt leo theo mép | 3 · 2,57–6,57. 2 · 51,64–52,44 | Giữ cao độ gốc bằng 0. Tăng chiều cao khối và đưa dải hạt chạy theo cạnh trên. Bật chi tiết mái khi dừng. | Khối đơn giản có đường dựng trong `real-estate-location-video`. Model chính xác, mái và hạt cần tài sản hoặc lớp dựng riêng. |
| Xoay giữ và thu khối về lưới | 3 · 6,57–14,37 | Giữ khối đủ lâu trong lúc camera xoay. Khi thu khối, cho hạt chạy theo mép xuống. Lưới xuất lại ở chân. | Camera xoay có sẵn. Với khối 3D, cần dữ liệu chiều cao và một dải chuyển ngược được kiểm riêng. |
| Tách lớp công trình và cắt tầng | 2 · 44,03–62,40 | Đổi toàn khối → mặt bằng → chồng cao → hạ mép cắt. Làm mờ phần trên để tầng đang nói vẫn dễ đọc. | Cần mặt bằng, cao độ tầng và hình khối đúng phạm vi sử dụng. Dựng thêm cảnh theo lớp, đơn giản hóa bằng đồ họa 2D nếu dữ liệu thiếu. |
| Tách căn từ mặt bằng | 2 · 62,40–76,65 | Đưa từng căn ra bên ngoài bằng thẻ nhỏ. Kéo dây dẫn từ thẻ về vị trí gốc, giữ tỷ lệ và màu nhất quán. | Cần bộ mặt bằng có quyền và đánh dấu vị trí căn. Dùng HyperFrames ghép lớp với dàn trang riêng. |
| Nhân vật tách nền dẫn mắt | 4 · 4,79–6,68 và 28,18–30,77 | Nhân vật vào cạnh thấp khi cần đổi nhịp. Vị trí tay hoặc cơ thể dẫn sang câu chữ ở phía còn trống. | Nhân vật “Bạn” dạng hình que có sẵn. Cutout ảnh hoặc video cần tài sản được phép và lớp ghép riêng. |
| Từ khóa hai tầng và chữ xuất hiện theo lời | 1 · 13,85–19,05; 20,16–28,58. 4 · 1,42–4,79; 26,74–28,18 | Đặt một câu chính, thêm dòng nhỏ theo lời. Chỉ đổi màu từ đang mang thông tin mới. Giữ chữ ngang khi bản đồ đổi góc nhanh. | Dùng ngay hiệu ứng chữ gõ, thay chữ và nhấn trong template. Kiểm mốc thoại theo bản tổng hợp mới. |

## Công thức ghép cảnh

### Camera và lớp phủ có chung điểm neo

1. Chọn điểm không đổi giữa hai cảnh, như tâm lô hay chân công trình. Lấy tọa độ chiếu của điểm theo từng khung nếu camera chuyển liên tục. Giữ vùng chữ ở phần trống nhất của ảnh.
2. Với nhòe hướng tâm, lấy hướng sáng/nhòe từ tâm phóng thật. Có thể thử nhòe ngắn 0,4–0,8 giây, thấp ở hai đầu. Các mốc camera của template vẫn cách ít nhất 1,2 giây. Thời gian nhòe có thể ngắn hơn khoảng giữa các mốc camera.
3. Nếu đổi từ vùng rộng sang mô hình, có thể dùng cắt theo điểm neo hoặc chớp 0,1–0,2 giây. Sau cắt, để người xem nhìn rõ điểm chính trước khi gọi tên chi tiết.

### Tô nước, vẽ đường, hiện điểm đến

1. Chuẩn bị hình học theo lớp. Polygon nước, tim đường và điểm đến lấy từ những nguồn phù hợp từng loại.
2. Vẽ mặt nước trước, rồi tới tuyến. Route đang được nói sáng nhất. Các tuyến trước giảm sáng nếu còn cần so sánh, hoặc ẩn nếu vùng nhìn đã dày.
3. Nhãn địa danh đặt theo tọa độ. Giữ một điểm gốc rõ suốt cảnh. Một cung biểu thị quan hệ và một tuyến chạy xe chọn màu, kiểu nét hoặc chú giải khác nhau.
4. Khi dùng đường chim bay, ghi km chim bay. Khi dùng vòng tròn, ghi bán kính theo mét. Khi dùng số phút, tính đường bao theo phương thức và điều kiện đi lại, rồi ghi hai thông tin đó.

### Từ lưới đến khối và tầng

1. Vẽ footprint trước, sau đó quét lưới trong ranh. Gắn chân model theo cùng footprint.
2. Cho chiều cao tăng theo thời gian. Một dải hạt có vị trí tái lập đi theo phần đang hình thành. Giảm hạt khi công trình đủ cao, giữ góc nhìn để đọc hình. Dùng một đường viền chân nhất quán trong cả pha thuận và ngược.
3. Nếu giới thiệu tầng, giữ lại khung tầng đã chọn. Làm mờ các tầng ngoài. Hiện từng căn với đường dẫn tới đúng vị trí trên mặt bằng.
4. Thiếu model hoặc mặt bằng được xác minh thì dùng khối 3D minh họa có nhãn, hoặc chuyển sang sơ đồ 2D. Với một đường địa giới hay số liệu thương mại, dẫn nguồn cạnh claim.

### Footage và nhân vật trên bản đồ

1. Dùng cửa sổ giữa khung khi có hình thực địa liên quan trực tiếp đến lời. Giữ nhận diện điểm gốc khi cửa sổ vào và ra, cho footage đổi góc bên trong cùng khung nếu cần.
2. Chọn lớp nhân vật nhỏ hoặc hình que khi mục đích là chỉ hướng. Nếu nhân vật vào lớn, chuyển chữ sang phía trống. Nhân vật tách nền từ clip, ảnh hoặc video phải có quyền sử dụng.
3. Chỉ tạo tín hiệu âm thanh theo mốc chuyển động đã đo của **bản dựng mới**. Nhạc và tiếng nhấn được chọn theo lời mới và quyền sử dụng tài sản.

## Kiểm trước khi chọn

- Ở brainstorm, đề xuất một chuỗi và tối đa hai hiệu ứng nổi bật cho mỗi nhịp. Ghi ở storyboard hiệu ứng nào dùng template hiện có, hiệu ứng nào gọi thêm công cụ đã có, hiệu ứng nào cần tạo đồ họa hoặc thêm tài sản.
- Với lựa chọn cần dữ liệu chưa có, đề xuất phiên bản gần nhất dựng được rồi đưa người dùng duyệt ở Câu 4. Một cảnh 3D minh họa có thể dùng khối đơn giản thay cho một thiết kế chưa xác lập.
- Kiểm nguồn địa lý, vị trí nhãn, quyền ảnh/footage, dữ liệu khoảng cách và tỷ lệ người xem di động. Ưu tiên kiểm 1–2 giây quanh mỗi lần đổi cấp bản đồ, đổi hình học hoặc đổi tài sản.
- Chỉ gọi một kỹ thuật là đã chạy khi đã có đầu ra được kiểm. Hồ sơ mẫu chứng minh hình xuất hiện trong clip nhìn thấy, còn cách dựng và cài đặt thời gian ở đây là công thức để áp dụng vào dự án mới.
