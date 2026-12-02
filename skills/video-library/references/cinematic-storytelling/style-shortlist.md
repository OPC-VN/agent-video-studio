# Phong cách tham khảo theo loại câu chuyện

Danh sách 27 mã dưới đây lấy từ [chỉ mục phim](../../assets/film-styles/style-index.json) đang có trong Video Studio. Đọc để đề xuất nhanh khi brief chưa chốt hình, rồi đọc hồ sơ của từng mã được chọn. Mười hai mẫu trong [danh mục của kit](style-catalog.md) có cùng tình huống để so. Các mã ở trang này mở rộng tập ứng viên và có bản xem tham khảo từ thư viện. [Gallery nguồn](https://lemomo-ai.github.io/lemo-opuscar/)

| Câu chuyện cần làm gì | Ba ứng viên | Cảnh nào đáng dựng thử |
|---|---|---|
| Giải thích cơ chế hoặc chuỗi vận hành | `precise-mechanism` tô màu theo chức năng · `iso-infographic` đường đi qua không gian · `teardown` tách cụm lắp ráp | Đầu vào đi qua một bộ phận rồi đổi trạng thái. Với `teardown`, cần mô hình, bản lắp hoặc thông số thật khi nói về sản phẩm cụ thể. |
| Làm số liệu dễ hiểu | `data-physical` quy số thành vật · `dataviz` kể bằng biến đổi biểu đồ · `briefing-board` so phương án trên bảng | Cho người xem đọc đơn vị rồi thấy một chênh lệch. Số liệu dùng trong clip phải nối được đến nguồn. |
| Dạy một bước hoặc làm quen sản phẩm | `marker-paper` nét bút dạ từng bước · `chalkboard` bảng phấn · `instruction-manual` góc ráp nhất quán | Một thao tác dễ sai. So trước và sau khi đặt đúng hoặc khóa đúng. |
| Kể qua nhân vật và vật dẫn | `paper-popup` sách bật thành sân khấu · `isometric-picture-book` một địa điểm có người và vật · `crayon-world` thế giới 3D vẽ bằng chất bút sáp | Mở không gian, cho nhân vật đổi trạng thái của vật, rồi cắt sang hệ quả. |
| Dẫn qua cảm xúc, không khí hoặc ký ức | `watercolor` mảng màu loang · `impasto` lớp sơn dày · `stained-glass` kính màu có ánh sáng ngược | Chọn một nhịp chuyển ánh sáng hoặc màu mà người xem liên hệ được với câu chuyện. |
| Đọc vật chứng, hồi tưởng hoặc đối chiếu nguồn | `visual-investigation` so chứng cứ · `newsreel` nhịp phim tư liệu · `halftone-dossier` hồ sơ hạt in | Một chi tiết được đối chiếu hoặc một đoạn tái hiện có nhãn rõ. Gắn nguồn theo hình khi dùng tư liệu thật. |
| Giới thiệu sản phẩm, giao diện hoặc mô hình nơi chốn | `glass-product` cận bề mặt và phản xạ · `hologram-hud` hình quét bằng nét sáng · `white-model` chiếu thông tin lên mô hình | Hai góc của vật chính và một công dụng. Chốt hình học, nhãn và quyền trước khi cho thấy sản phẩm hoặc địa điểm có thật. |
| Kể chuyện văn hóa, thủ công hoặc dân gian | `woodcut` vết khắc · `papercut-red` giấy cắt phẳng · `ukiyoe` mảng in và nét viền | Một hành động và một dấu hiệu không gian/văn hóa. Kiểm xuất xứ của motif, chữ và vật dụng. |
| Dẫn bằng nét mặt, hài hoặc hoài niệm | `rubber-hose` động tác co giãn · `midcentury-toon` nét in và mảng màu · `cel-anime-80s` nhân vật cel trên hậu cảnh có ánh sáng | Cùng một câu thoại, một chuyển biểu cảm và một vật chuyển tay. Duyệt danh tính nhân vật qua hai góc. |

## Cách mở rộng ngoài danh sách

1. Lọc trong chỉ mục theo nhóm và từ khóa bằng `video-studio styles list --category "Line Diagrams" --json`. Dùng `--q` để lọc thêm theo tên hoặc loại video. Đọc `uses`, `needs_image` và trạng thái `available`. Dùng gallery để tìm khác biệt về cách nhìn.
2. Với từng mã vào vòng thử, mở `video-studio styles show <slug> --json` rồi đọc tệp tại `style_md_path` nếu đã có trên runtime. Khi tài liệu chưa có, ghi trạng thái và dùng đường đã có tài sản. Hai mục bị loại trong [tài liệu tích hợp](../film-styles.md) không vào danh sách sản xuất.
3. Kiểm điều kiện chất liệu. Ví dụ `visual-investigation` cần nguồn độc lập, `white-model` cần dữ liệu hình học có nguồn, `glass-product` cần mô hình hoặc dựng mẫu hư cấu có ghi. Ước lượng công sức khi còn thiếu asset.
4. Một số mã trông gần nhau vì dùng kỹ thuật giống nhau. `isometric-diorama` hiện có là sa bàn rời, còn `isometric-picture-book` có thể giữ cả địa điểm tràn khung. `technical-blueprint` dùng để đọc tuyến, còn `precise-mechanism` nhấn cơ chế của bộ phận. Ghi ID đã dùng và mã tham chiếu riêng.

## Mẫu mở ngay

- Bản nguồn Video Studio có mã dựng `papercut-red`, `dataviz` và `lowpoly-island` dưới [kit phim hoạt hình](https://github.com/OPC-VN/agent-video-studio/blob/main/skills/video-kit/references/animated-film.md). Dùng chúng khi cần đối chiếu cách triển khai HyperFrames.
- Một số trang có ảnh và phim tham khảo. [Cơ chế tô màu](https://lemomo-ai.github.io/lemo-opuscar/styles/precise-mechanism/) · [Số liệu thành vật](https://lemomo-ai.github.io/lemo-opuscar/styles/data-physical/) · [Sách bật](https://lemomo-ai.github.io/lemo-opuscar/styles/paper-popup/) · [Địa điểm có người](https://lemomo-ai.github.io/lemo-opuscar/styles/isometric-picture-book/) · [Đối chiếu vật chứng](https://lemomo-ai.github.io/lemo-opuscar/styles/visual-investigation/).
- Tự dựng ảnh và clip theo câu chuyện của tập. Đọc quy định ghi công ở [tài liệu tích hợp](../film-styles.md) khi dùng một phong cách bên ngoài. Nếu dùng footage, ảnh, nhạc, giọng hoặc mô hình thì xác minh giấy phép của tài sản cụ thể. [Điều khoản nguồn đã ghim](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE)
