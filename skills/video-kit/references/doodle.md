# Doodle từ ảnh ImageGen trong khung tĩnh

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

**Khi nào dùng** Một tập hoặc chuỗi kể chuyện, giải thích, dạy học bằng tay đi viền và tô ảnh gốc. Khung đứng yên, tay vẽ và từng hình có thể cử động tại chỗ.

**Engine** `video-doodle` chuẩn bị ảnh, nét, tay, tiếng và cảnh. [Mẫu dựng ImageGen](../assets/doodle/imagegen/README.md) sinh composition từ bản kê. `video-studio render` xuất MP4.

## 1. Nguồn gốc và quyền

Ảnh người và vật do ImageGen của Codex hoặc trình tạo ảnh Gemini tạo cho tập. Lưu ảnh đã chọn và lời nhắc. Dùng chính ảnh để hiện vân, màu và chi tiết sau lượt tô. Video mẫu của bên khác dùng để quan sát qua `video-mimic`. Ghi quyền của ảnh, tay, chữ, nhạc và outro theo [bảng vật liệu](../../video-doodle/references/materials.md).

## 2. Bất biến sáng tạo

- Giấy trắng ấm, mực mảnh, gai nét vừa phải, màu dịu. Chân dung có dáng thật, vật thấy được chất liệu, hình tách nhau đủ xa để khoanh. Tay phải cầm dạ xám nhìn từ trên, cổ tay đi lên từ mép dưới.
- Nét viền và lượt tô đi theo một ngòi. Gần ngòi hiện trước, phần ảnh còn lại giữ giấy trắng. Nhấc bút thì mực và tiếng cọ dừng.
- Giữ nguyên tọa độ khung hình và vùng đọc, cắt thẳng giữa cảnh. Đồ vật cử động sau tô ở đúng điểm neo và giữ nguyên trạng thái khi tua đến cùng mốc.
- Bìa nói thẳng chủ đề trong nhịp đầu. Tiêu đề, vật gợi tò mò và câu hỏi mở phải dẫn thẳng vào phần kể. Thumbnail lấy khi bìa đã hiện đủ và tay đã rút. Outro thương hiệu của chuỗi vào sau câu chốt, lấy từ trạm.

## 3. Hợp đồng câu chuyện và thay thế

Bắt đầu bằng một hình khiến người xem muốn biết chuyện gì xảy ra. Vẽ các chi tiết trả lời dần và chỉ đường bằng dấu nối hoặc hành động. Kết thúc bằng hình cho thấy kết quả, ở khung hiện tại hoặc một góc tổng đã chốt. Mỗi nhịp phân cảnh phải có việc nhìn thấy được khớp một ý trong lời.

| Thay | Tệp trong project | Điều kiện |
|---|---|---|
| Chủ đề, vật và hành động | [brief.md](../assets/doodle/brief.md), [storyboard.md](../assets/doodle/storyboard.md) | Có đối tượng, hành động, kết quả và mốc hình cụ thể |
| Hình, nét và tô | `episode.example.json` trong [mẫu ImageGen](../assets/doodle/imagegen/README.md) | Ảnh gốc, vùng cắt theo ảnh, các đường tâm viền và dải tô theo đúng thứ tự |
| Chuyển động | `motion` cho từng vật trong bản kê | Có hành động, điểm neo và mốc bắt đầu sau tô. Vật cố ý đứng yên có lý do |
| Lời, nhạc, bút | `narration`, `music`, `hand` và lịch chạm | Nhạc dưới lời, tiếng viền và tô bám thời gian của chính các nét |
| Bìa, khung và outro | `layout: "cover"`, `thumbnailAt`, `format`, `outro` | Chủ đề đọc được ở cỡ nhỏ. Outro lấy bản đã duyệt cùng câu nhạc đúng, ở trong thư mục tập |

## 4. Thời gian và khung hình

16:9 (1920 × 1080) hoặc 9:16 (1080 × 1920), ở 30 khung/giây. Mốc khởi đầu cho một tập là 15–180 giây. Sắp lại hình và vùng chữ cho bản dọc. Mẫu ImageGen ngang dài 16 giây.

## 5. Yêu cầu vật liệu

Lời kể, ảnh ImageGen đã kiểm, lời nhắc, mã ảnh, ranh giới và nét theo hệ ảnh, mốc chuyển động, ảnh tay, tiếng bút, nhạc nền và tài sản nhận diện phù hợp. Ghi nguồn và mốc xem trong project. Dùng [quy trình tạo mẫu và ghi nguồn](../../video-doodle/references/materials.md).

## 6. Kiểm duyệt

Dùng [ba lượt kiểm](../../video-doodle/references/production-runbook.md#ba-lượt-kiểm) để rà kịch bản, cảnh thử và MP4 cuối. Xem [danh mục video mẫu](../../../samples/README.md) để đối chiếu bản dựng trung tính và tập giải thích đầy đủ.

Dựng [composition thử](../assets/doodle/imagegen/README.md) từ một thư mục mới. Kiểm ảnh gốc trước, rồi ba mốc viền dở, tô dở và hình hoàn chỉnh. Xem chuyển động tại điểm neo sau tô, so phép biến đổi khung và hai điểm nền xa nhau, kiểm tua thẳng, tua lùi và khung từ phát liên tục. Kiểm MP4, thumbnail, âm bút khi nhấc và điểm cắt outro.

## 7. Tập cũ và tài sản kế thừa

- Sổ tập tại `<ô library>/kits/doodle/episodes.jsonl` theo [khuôn sổ tập](../assets/episodes-template.jsonl).
- Màu, giọng và tài sản chung của chuỗi ở `<ô library>/kits/doodle/`. Chỉ lấy lại tài sản đã có quyền dùng cho tập mới.
- Giữ mã đối tượng, loại bút, chất ảnh, khung tĩnh và hồ sơ nguồn ổn định. Thay chủ đề, lời kể, vật và lịch chuyển động bằng bản kê. [Demo vector](../assets/doodle/README.md) phục vụ brief chọn minh họa vector hoặc camera lướt.
