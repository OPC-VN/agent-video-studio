# Chạy campaign News bằng Video Studio

## Ranh giới

Repo giữ skill, mẫu, bộ dựng, bộ kiểm brief/ảnh, hợp đồng trạng thái mô phỏng và tài liệu. Tên kênh, logo, giọng, prompt biên tập, hồ sơ quyền, lịch, đầu ra và cấu hình phát hành nằm tại trạm.

Mỗi thư mục campaign tại trạm có `campaign.json`, `assets/logo.png`, hướng dẫn branding và hướng dẫn biên tập riêng. Dùng [mẫu khai báo](campaign.example.json). Tên thư mục do trạm quyết định. `job` chọn tuyến nội dung và cover trong engine. Hot Repo dùng `weekly-repo`. OPC News dùng `opc-news`. Danh sách job dùng chung nằm ở `news_edition.py`.

## Luồng chuẩn

1. `video-routing` nhận yêu cầu, `video-kit` chọn News và mở `skills/video-kit/references/news.md`. Lấy nhận diện từ campaign. Dữ liệu nghiên cứu, lịch sử tin đã phủ và nhãn nguồn đi vào brief.
2. Chạy `news_pipeline.py request-research --campaign <campaign.json> --edition <YYYY-MM-DD> --seen <history.json> --edition-dir <lượt>` để tạo `research-request.md`. Nếu chưa có lịch sử, truyền tệp JSON chứa `[]`. Lệnh đưa tài liệu `editorial_guidance` của campaign vào dữ liệu đã khóa. Giao yêu cầu này cho agent rồi nhận kết quả bằng `accept-editor` và `accept-assets`. Mỗi phản hồi gắn SHA-256 của yêu cầu. Brief chuẩn có mở/kết riêng, 7–10 cảnh nội dung, ít nhất một 2D và một 3D, style ID riêng. Ảnh khóa theo cảnh; ảnh không đạt đi về nhánh sửa hoặc minh họa dự phòng theo hợp đồng. Cover Repo cần đúng một ảnh owner/repo đã kiểm, cùng `repo.full_name` và nguồn. Sao, ngôn ngữ, giấy phép chỉ khai khi đã kiểm. Dữ liệu ảnh đầu vào là cục bộ, hoặc tải HTTPS với opt-in từ người vận hành.
3. Chạy `run_campaign.py` để kiểm nhận diện, đóng khóa brief/ảnh và dựng Full + Short. Tham số `--edition-dir` nằm bên dưới thư mục đã tồn tại. Dùng cùng Python có Pillow và Video Studio. Runtime trạm cần GSAP 3.15.0, Three.js 0.187.0, HyperFrames 0.8.54, Chromium và FFmpeg/ffprobe. Chỉ định `--video-source` nếu cần dùng checkout Video Studio khác với module Python đang cài.
4. Mở MP4 và SRT. Kiểm thương hiệu, chuyển cảnh, độ đọc chữ, lời tiếng Việt, nội dung và quyền. Gói READY kỹ thuật nhận dạng bằng hash. Tuyến `release --simulate` của engine là mô phỏng. Khi chuyển sang kênh thật, dùng publisher của campaign đã nghiệm thu và duyệt quy trình riêng. Job live trong Marketing có lịch và profile riêng.

| Công việc | Skill và tài liệu |
| --- | --- |
| Biên tập và chọn kit | [video-routing](../../skills/video-routing/SKILL.md), [video-kit](../../skills/video-kit/SKILL.md), [reference News](../../skills/video-kit/references/news.md) |
| Chọn bố cục và mô tả chuyển động | [Storyboard](../../skills/video-routing/references/storyboard-general.md), [video-library](../../skills/video-library/SKILL.md), [hyperframes-animation](../../skills/hyperframes-animation/SKILL.md), [hyperframes-keyframes](../../skills/hyperframes-keyframes/SKILL.md) |
| Dựng và kiểm bản ngang/dọc | [hyperframes](../../skills/hyperframes/SKILL.md), [hyperframes-cli](../../skills/hyperframes-cli/SKILL.md), [hyperframes-audio](../../skills/hyperframes-audio/SKILL.md) |
| Lời đọc theo campaign | Voice Studio riêng của trạm, dùng `voice-routing` khi cần chuẩn bị lời và chọn profile |

Hai chế độ cần kiểm riêng. Với một brief mẫu, `run_campaign.py` chạy từ ảnh cục bộ đến MP4. Với một số mới, agent nghiên cứu và lấy ảnh qua hai yêu cầu trước khi dựng. Review-only giữ đầu ra để duyệt. Trình tự YouTube → website → Facebook Page và nội dung riêng từng kênh thuộc bài kiểm tích hợp publisher của campaign. Với Hot Repo, kiểm đích website theo cấu hình riêng trước khi bật. Với weekly, kiểm thêm newsletter tại những campaign có cấu hình đó.

Hồ sơ có `story_visuals: true` giữ một khung hình bên phải theo bố cục Daily AI cho ảnh, đồ họa 2D và canvas 3D. Bên trái tóm tắt. Bên phải trình bày quan hệ, cấu trúc hoặc thao tác, dùng nhãn ngắn. Mô tả sơ đồ trong `motion_plan.diagram` và mô tả các đối tượng 3D trong `motion_plan.objects`. Bố cục cover Hot Repo đặt ảnh tròn ở giữa, huy hiệu sao phía trên bên phải, tên chuyên mục phía dưới và tiêu đề căn giữa. Chỉ đặt dấu cộng cho tăng trưởng đã đối chiếu theo kỳ. Dùng tổng sao khi chỉ có một mốc và bỏ huy hiệu nếu thiếu số liệu.

Hồ sơ `original_motion: true` trên `story_visuals` dùng bố cục và chuyển động do biên tập thiết kế cho từng cảnh. Khai `visual_purpose`, `composition` và `signature_motion`. 2D dùng `choreography` gồm 3–10 lớp, mỗi lớp có `effect`, `timing: [start, duration]` tính theo tỷ lệ thời lượng, `shapes`, và `offset: [x, y]` khi dịch chuyển. Mỗi cảnh dùng ít nhất hai icon có nghĩa và hai hiệu ứng ngoài `hold`. Các lớp được tua theo timeline chính. Những cảnh có cùng hình học và hành động bị từ chối dù đổi tên, chữ hoặc màu.

Tọa độ artwork là 800 × 520:

| `kind` | Hợp đồng |
| --- | --- |
| `rect` | `at: [x, y, width, height, radius]`, `fill`, `stroke` tùy chọn |
| `circle` | `at: [cx, cy, radius]`, `fill`, `stroke` tùy chọn |
| `path` | `d` là lệnh đường vẽ SVG, `stroke`, `width`, `fill` tùy chọn |
| `text` | `at: [x, y, size]`, `value`, `fill` tùy chọn |
| `icon` | `at: [x, y, size]`, `symbol`, `stroke` |

Tra tên màu, icon và hiệu ứng trong `news_choreography.py`. Dùng `hold`, `lift`, `slide`, `pop`, `wipe`, `tilt`, `pulse`, `travel`. Với 3D mới dùng `geometry: "authored-layout"` và `spatial_layout` gồm 2–18 `models`, đường `camera` và điểm `look_at`. Mỗi mô hình có `kind` (`box`, `cylinder`, `ring`), `color`, `size`, `poses` và `rotation_y` tùy chọn. Với box, size là ba chiều. Với cylinder là bán kính và chiều cao. Với ring là bán kính và bề dày. Mỗi mốc của camera hoặc vật thể là `[t,x,y,z]`, tăng từ 0 đến 1. Ít nhất một vật đổi vị trí. Ví dụ hợp lệ có trong yêu cầu nghiên cứu. Runtime dùng nội suy theo timeline, từ các giá trị đã kiểm.

Dấu so sánh của engine bắt trùng hình học và hành động chính xác trong một brief. Xem cả hai tỷ lệ quanh cue lời, đối chiếu bố cục và hành động với hai tập gần nhất để bắt trùng ý tưởng. Mở `storyboard.html` để đọc câu hỏi, bố cục và hành động từng cảnh. Dùng thư mục kỳ mới khi đổi engine, kit hoặc logo vì runner có thể dùng lại gói READY theo dữ liệu đã khóa.

```bash
python scripts/news_campaigns/run_campaign.py \
  --campaign "<trạm>/campaigns/<tên>/campaign.json" \
  --brief "<tập>/brief.json" --media-root "<tập>/media" \
  --edition-dir "<trạm>/runs/<kỳ>" \
  --kit "<trạm>/kit" --station "<trạm-video>" \
  --voice-python "<python-trạm-giọng>"
```

Chạy cùng đối số trên Windows PowerShell. Có thể thay `--voice-python` bằng `--narration <thư mục>` để kiểm render với âm thanh cục bộ. Thư mục âm thanh chứa `full/<scene_id>.wav` và `short/<scene_id>.wav`. JSON canh từ cùng basename được đọc nếu có, nếu thiếu dùng phân bổ theo clip cho bản kiểm. Khi chạy `--voice-python` với kit, môi trường giọng cần thấy cả Voice Studio, Video Studio, soundfile và cache mô hình ASR tiếng Việt. Tạo một đoạn lời ngắn và kiểm đọc mô hình cục bộ tại máy đích trước khi dựng đủ tập. Profile, cache, bí mật phát hành, web checkout và lịch do từng máy quản lý.

## Đồng bộ sang Mac mini

1. Trong checkout repo trên Mac, chạy `git switch main` rồi `git pull --ff-only`. Scripts News chạy từ checkout. Cài môi trường theo [INSTALL.md](../../INSTALL.md), gồm Pillow cho xử lý hình ảnh. Thiết lập Voice Studio riêng theo hướng dẫn cài đặt khi dùng giọng của campaign.
2. Tạo trạm theo [hướng dẫn cài đặt trạm](../../INSTALL.md). Chỉ định đường trạm bằng `video-studio init --station "$VIDEO_STATION"`, với `VIDEO_STATION` trỏ vào thư mục trạm được chọn. Dùng `video-studio doctor --json` và chuẩn bị GSAP, Three.js cục bộ bằng `video-studio libs plan gsap`, `video-studio libs fetch gsap --yes`, rồi làm tương tự với `three`. Đối chiếu phiên bản trong phần luồng chuẩn.
3. Đặt gói campaign vào một thư mục riêng trong trạm, chẳng hạn `projects/news-campaigns`. Giữ `campaigns/`, `kit/` và `samples/` cùng cấp. Chạy `python verify_workspace.py` tại thư mục gói để kiểm checksum. Dữ liệu giọng, tài khoản và lịch dùng cấu hình cục bộ của máy đích.
4. Dùng lệnh mẫu ở trên với trạm và profile của Mac. Dựng fixture trong thư mục kỳ mới và xem Full/Short. Kiểm riêng quy trình tự động và đích phát hành trước khi đổi runner hoặc lịch. OPC News ở chế độ duyệt cho đến khi xác nhận được profile và đích phát hành.
