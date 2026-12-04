---
name: video-doodle
description: "Build colored doodle stories from original ImageGen or Gemini illustrations. Use when a hand must trace outlines and paint details on locked paper, with synchronized pen sounds, post-paint object motion, a cover, or a thumbnail. Also covers pencil, marker and chalk variants. For learning from a reference, start with video-mimic."
metadata:
  version: "0.14.0"
  author: agent-video-studio
---

# Doodle màu có tay vẽ và hình chuyển động

Dựng video từ câu chuyện, lời đọc hoặc storyboard. Bản mặc định dùng ảnh ImageGen gốc, tay đi từng nét viền rồi tô để hiện chi tiết. Mỗi cảnh đứng yên, mỗi vật có chuyển động gắn với hành động trong câu chuyện.

Dùng [quy trình sản xuất và ba lượt kiểm](references/production-runbook.md) khi cần làm trọn tập, mở rộng lời kể hoặc bàn giao bộ dựng.

## Quy trình

1. **Kể bằng từng nhịp.** Chốt chủ đề, lời kể, câu hỏi mở, một hình hoặc hành động đối đáp với câu hỏi đó, rồi câu chốt. Chuẩn bị bìa vào sớm để người xem biết chủ đề. Dùng [brief và bảng phân cảnh](../video-kit/references/doodle.md). Nếu có video mẫu của người khác, đi qua `video-mimic` để học bố cục, nhịp và hình thức.
2. **Tạo và kiểm ảnh trước khi dựng.** Dùng ImageGen của Codex hoặc trình tạo ảnh Gemini để tạo ảnh cho nhân vật, vật chính và bối cảnh cần vẽ. Chốt tỉ lệ, góc nhìn, vân và chất liệu, vị trí phần sẽ động. Với chân dung, kiểm mặt và tay ở cỡ phát. Lưu ảnh gốc, lời nhắc và nguồn. Ảnh sai phong cách thì điều chỉnh và tạo lại.
3. **Mở bản dựng từ kit.** Dùng [mẫu dựng ImageGen](../video-kit/assets/doodle/imagegen/README.md) và một bản kê mới. Giữ tờ giấy, tỷ lệ và góc đứng yên từ bìa đến hết phần Doodle, đổi cảnh bằng cắt thẳng. Dành chỗ cho tay và phụ đề. Chỉ dùng biến thể tờ giấy lướt hay dụng cụ khác khi brief chọn rõ.
4. **Viền, tô và giữ ảnh gốc.** Tách hình theo ranh giới trong ảnh. Vẽ một đường tâm SVG cho mỗi nét liên tục, đi từ dáng đến chi tiết chính. Mặt nạ bám đường và tiến độ của ngòi. Khi xong viền mới tô từng dải hoặc vùng theo tay. Mở chính các điểm ảnh của hình đã duyệt để giữ tóc, vải và chất liệu. Nét phác dịu đi sau tô. Giữ nguyên ảnh nguồn cho trạng thái hoàn chỉnh.
5. **Tách chuyển động và đồng bộ tiếng.** Chọn điểm neo và mốc sau tô cho từng vật, ví dụ đèn sáng tại chóa hoặc hơi nước thoát ở vòi. Tách riêng bộ phận cần cử động. Đầu bút, nét đang hiện, vùng tô và tiếng cọ dùng chung lịch. Lời rõ, nhạc nền dưới lời, tiếng bút ngừng khi nhấc. Xem [cách dựng trên giấy](references/drawing-and-motion.md) và [vật liệu](references/materials.md).
6. **Kiểm pilot rồi dựng tập.** Dùng cảnh khó nhất để thử từ giấy trắng, đang viền, đang tô đến hình gốc đã rõ và chuyển động tại chỗ. So các khung với ảnh nguồn, kiểm đầu bút và hai điểm nền cách nhau tại các mốc giữa nét và sau tô. Kiểm tua đi, tua lại và bản MP4. Chọn thumbnail từ bìa đã đủ chữ và hình. Ghép outro thương hiệu đã duyệt khi có và rà điểm cắt hình tiếng.

## Quy tắc giữ xuyên tập

- Nét và đầu bút cùng lấy một vị trí dọc đường vẽ. Khi nhấc bút giữa hai nét rời, tay vẫn di chuyển nhưng mực và tiếng cọ dừng.
- Hình có màu khi câu chuyện cần nhấn. Gắn chuyển động vào bộ phận có nghĩa, như cổ tay vẫy, chân bước hoặc khói thoát ra từ đầu điếu thuốc. Giữ tĩnh các chi tiết giúp đọc cảnh.
- Bản ImageGen được nghiệm thu bằng ảnh gốc xuất hiện đúng chi tiết sau tô, đầu bút bám vùng đang lộ, khung đứng yên, vật chính có chuyển động sau tô. Thay chủ đề bằng bản kê, ảnh, lời và thời gian của tập mới.
- Người xem phải lần được hành động và quan hệ giữa các vùng. Mũi tên được vẽ đủ trước đợt hạt đầu tiên. Đuôi bong bóng thoại hướng về miệng, các chấm suy nghĩ hướng về đầu.

Video quay sẵn chỉ cần cắt dùng skill `video-edit`. Video quay sẵn chỉ cần phụ đề dùng skill `embedded-captions`. Lưu bằng chứng và tài sản riêng ở trạm.
