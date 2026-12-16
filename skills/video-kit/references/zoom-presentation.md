# Kit Zoom Presentation

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

Dùng cho bài giảng, giải thích quy trình, bản đồ ý tưởng hoặc phân tích một hệ thống trên **một canvas 2D**. Camera đi từ toàn cảnh đến cụm nội dung, giữ khung cho một hành động, rồi pan sang cụm liền kề hoặc lùi ra để định vị chương mới. Dựng với `hyperframes` và GSAP.

## 1. Nguồn gốc và quyền

Nếu học từ video, dùng [Video Mimic](../../video-mimic/SKILL.md). Lưu bản đồ beat, mốc khung và tư liệu nguồn trong `reference/` tại trạm. Ghi nguồn và quyền cho từng hình, font, giọng hoặc âm thanh của tập mới. Khi học từ mẫu bên ngoài, chỉ chuyển nguyên lý về camera, cách nhóm ý và nhịp chuyển động sang kịch bản mới.

## 2. Bất biến sáng tạo

- Vẽ bản đồ quan hệ trước. Mỗi vùng trả lời một câu hỏi. Đặt các vùng cùng nhóm gần nhau để người xem có thể theo dõi cả hướng dịch chuyển.
- Dùng một viewport cố định và một hệ tọa độ canvas. Mỗi vùng cần điểm neo hoặc một hộp bao cho camera. Giữ một dấu mốc quen thuộc trong khung khi chuyển gần. Khi đổi chủ đề xa, lùi ra toàn cảnh đủ lâu để người xem thấy vùng tiếp theo.
- Pan ngang hoặc dọc khi ý vẫn cùng tuyến. Zoom vào khi cần đọc chi tiết. Zoom ra khi so hai vùng, tóm tắt hoặc chuyển chương. Để hình đứng yên khi người xem cần đọc. Hạn chế xoay và tránh đẩy đồng thời camera, chữ và nhiều icon.
- Camera quyết định người xem nhìn đâu. Motion cục bộ giải thích điều xảy ra ở đó, chẳng hạn tín hiệu chạy theo cạnh, trạng thái đổi màu, biểu đồ vẽ thêm, vật được chuyển giao. Một ngôn ngữ hình, chung đường nét, kích thước, màu theo vai trò và quy tắc lặp nhân vật.
- Nhãn dài có ở khung gần. Nhìn toàn cảnh chỉ cần đọc được nhãn nhóm và hướng luồng. Tiêu đề màn hình, phụ đề và chỉ báo vị trí giữ ở lớp ngoài canvas để không phóng cùng background.

## 3. Hợp đồng câu chuyện và thay thế

Đọc [brief](../assets/zoom-presentation/brief.md), [tài sản và motion](../assets/zoom-presentation/asset-and-motion.md) và điền [storyboard](../assets/zoom-presentation/storyboard.md). Chốt world, ID vật thể và điểm neo. Với từng cue, xác định nguyên nhân, thao tác, kết quả, trạng thái camera, motion ngoại vi và motion nội bộ. Dùng [prompt sản xuất Codex](../assets/zoom-presentation/codex-production-prompt.md) để chuyển storyboard thành bộ asset và bản dựng.

Demo độc lập kể một quy trình nhận, kiểm, bàn giao yêu cầu. [index.html](../assets/zoom-presentation/starter/index.html) chứa bản đồ SVG. [camera.js](../assets/zoom-presentation/starter/camera.js) giữ khung nhìn và timeline. [atlas.js](../assets/zoom-presentation/starter/atlas.js) đặt keyframe cho dải ảnh có delay theo frame. Thay nội dung, tài sản và keyframe theo storyboard của tập.

Khi bắt đầu tập, chép riêng nội dung `starter/` vào thư mục `composition/` của project trong trạm. Trỏ `--project-dir` vào `composition/` và đặt ảnh render trong `composition/assets/`. Brief, storyboard, GIF bàn giao và tài liệu của tập nằm ngoài `composition/`.

## 4. Thời gian và khung hình

Khung 16:9. Đặt `viewBox` theo `x y width height` trong tọa độ canvas và giữ tỷ lệ 16:9 ở mọi keyframe. Với vùng có tâm `(cx, cy)`, chọn rộng `w` đủ chứa hộp và lề, tính `h = w × 9 / 16`, rồi lấy `x = cx − w/2`, `y = cy − h/2`. Khi muốn pan thuần, giữ nguyên `w, h`. Bắt đầu với cú bay khoảng 0,8–1,6 giây rồi chỉnh theo lời. Quyết định thời gian giữ theo số chữ và hành động cần quan sát. Dựng dọc cần đặt lại nhóm và đường máy.

## 5. Yêu cầu vật liệu

- HyperFrames, Chromium, FFmpeg và GSAP cục bộ nghe theo phiên bản ghim của trạm. Starter dùng SVG thuần và GSAP lõi. Render qua `video-studio render`. Dùng [quy tắc keyframe](../../hyperframes-keyframes/SKILL.md) để giữ khả năng tua đúng tại mỗi khung.
- Chọn tư liệu thật cho cảnh xác nhận sự thật. Vẽ trực tiếp hình khối, sơ đồ và dữ kiện cần chỉnh được. Với vai minh họa, tái dùng hình có quyền và khớp chủ đề hoặc tạo bằng Codex ImageGen khi thiếu. Khóa theme và ID nhân vật trước khi tạo pose. Xuất GIF alpha để duyệt, dùng các frame từ cùng bộ ảnh để render theo timeline. [Quy tắc chọn nguồn hình và 2D/3D](../../video-routing/references/storyboard-general.md#chọn-nguồn-hình-và-độ-sâu).
- Remotion phù hợp khi đã có composition React hoặc hiệu ứng con được tính theo frame. Nếu có mã nguồn phù hợp, dùng [Remotion to HyperFrames](../../remotion-to-hyperframes/SKILL.md) để chuyển, hoặc làm clip cục bộ đặt vào timeline chính. Dùng một engine làm chủ camera. Xác nhận tên công cụ và định dạng xuất nếu chọn một trình animation 2D khác. [Remotion frame API](https://www.remotion.dev/docs/use-current-frame) · [GSAP Timeline](https://gsap.com/docs/v3/GSAP/Timeline/)

Từ checkout repo, ví dụ này chọn thư mục thử riêng trong ô xuất bản `out` của trạm.

```powershell
$stationOut = python "./scripts/station_resolve.py" slot out --ensure
$zoomOutput = Join-Path $stationOut "zoom-starter"
python -m video_studio render --project-dir skills/video-kit/assets/zoom-presentation/starter --lib gsap --out $zoomOutput --json
```

## 6. Kiểm duyệt

Đọc toàn cảnh, một cú bay, chuyển động của một GIF trong đoạn camera giữ, và khung trước/sau ranh giới cut trên MP4. Kiểm tiêu đề rõ, điểm neo nằm trong khung, đường nối thể hiện đúng hướng, zoom dừng trước lời cần đọc và không có cảnh đen. Tua mốc giữa cú bay và quay ngược để kiểm hình ổn định. Với giọng thật, đối chiếu cue và kiểm mix audio. Giữ bản demo kỹ thuật và nghiệm thu nội dung như hai lượt kiểm.

## 7. Tập cũ và tài sản kế thừa

Giữ bản đồ chuyên mục, bộ icon và nhân vật, palette, font và quy ước camera trong `<ô library>/kits/zoom-presentation/`. Lưu sổ tập theo Video Kit. Mỗi kỳ giữ brief, storyboard, asset kèm quyền và tệp xuất trong project riêng.
