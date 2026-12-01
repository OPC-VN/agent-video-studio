# Ghi chú định tuyến chi tiết

Chuyển từ thân `SKILL.md` của `video-routing` khi viết lại thành bảng tình huống (SPR-24, RQ-081); chữ giữ nguyên trừ: đường link cho đúng vị trí mới, link sang skill khác thành tên trong dấu code, tên hai skill storyboard đã gộp thành tên reference (`storyboard-general.md`, `storyboard-remix.md`), tiêu đề «Bước 3 — chọn đúng việc» thành «Chọn đúng việc». Đọc khi bảng tình huống đã chỉ ra skill nhưng cần luật riêng của việc đó: nghiên cứu concept, thư viện, kỹ thuật sản xuất, FFmpeg, giới hạn genvideo, avatar, cleanup, bất động sản, infographic.

## Chọn hướng sản phẩm

Với mọi yêu cầu tạo video, điều phối theo [workflow chung](video-workflow.md):
chọn nhánh theo đầu ra, dùng video mẫu nếu có, rồi nối brief → treatment → storyboard → dựng →
kiểm. Nếu chỉ yêu cầu phân tích hoặc thiết kế thì dừng đúng đầu ra được giao. Với lyric video có
mẫu, dùng phân tích mẫu trước rồi chuyển sang `music-to-video`; cue lời luôn lấy từ bản thu mới.
Nếu người dùng muốn tạo template tái sử dụng từ mẫu, dùng nhánh riêng của workflow chung; template
được thiết kế chưa đồng nghĩa có mã chạy hay quyền dùng lại media mẫu.

Khi chỉ nghiên cứu hoặc mở rộng concept, phong cách hay kỹ thuật video, vẫn tra thư viện theo
[workflow chung](video-workflow.md) ở bước brief → treatment. Đây là nghiên cứu video;
ý tưởng chiến dịch hay lịch đăng thuộc marketing. Nếu chỉ được giao tra cứu, không ghi catalog
hay tải asset. Trong công việc dựng video có quyền ghi trạm, nguồn mới hữu ích để tái dùng được
lập thẻ liên kết theo `video-library` và kiểm tìm lại qua chỉ mục chung; link không cấp
quyền sao chép nội dung.

Khi cần tìm hiệu ứng hoặc đóng gói pattern dùng lại, chuyển sang `video-library`: phân biệt
thẻ tham chiếu, mã có sẵn và mức kiểm; trong phạm vi đã giao, chủ động lưu dữ liệu đã tách khỏi
project và có quyền vào trạm được chọn. Thao tác tìm không tự ghi và không tự phát hành vào repo.

Khi yêu cầu bắt đầu từ mục tiêu người xem, hãy đọc
[`references/product-profiles.md`](product-profiles.md) trước khi chọn cách dựng.
Chọn **một nhóm chính** theo điều người xem cần hiểu hoặc làm; video lai có thể có rubric phụ.
Engine, phong cách, nền tảng, khung hình và thời lượng không tự quyết nhóm. Reference cũng nêu
intake gọn và các điểm quyết định cần hỏi.

Khi brief có lỗi chất lượng cụ thể hoặc cần bàn giao output, đọc đúng thẻ trong
[`references/production-techniques.md`](production-techniques.md). Đây là checklist
để chọn bước phù hợp; skill hiện có vẫn sở hữu việc thực thi. Với footage quay thật đọc
skill `video-edit`; với cleanup vùng trong video đọc
skill `video-cleanup`. Không mở mọi thẻ nếu brief không gọi tới.

Khi yêu cầu cần xử lý media bằng FFmpeg, tra danh mục `ffmpeg-tool-index.md` trong skill
`video-edit` để chọn luồng đã có; không suy rằng mọi hiệu ứng đề xuất đã được triển khai.

Video giảng dạy/kể chuyện trộn người hoặc avatar + màn hình + hoạt họa (từ lời thoại, clip thô, ý tưởng ra storyboard có mã, manifest tài nguyên, khung hình chính): dùng `video-kit` (kit `vlog`, `references/vlog.md`). Khi cần thiết kế hoặc chỉnh storyboard khác, đọc [`storyboard-general.md`](storyboard-general.md) để phân tích nguồn, tra motion và bàn giao thiết kế từng cảnh. Khi được giao dựng đầy đủ, dùng quy trình ba draft trong workflow chung; nếu chỉ giao storyboard thì dừng ở storyboard.

Nhân vật hoặc vật nét mực chuyển động thủ tục, tua được: dùng `video-library`, reference `line-art-motion.md`.

## Chọn đúng việc

- **Lyric video từ một bản nhạc**: workflow sở hữu là `music-to-video`;
  khi cần chữ theo nhạc đọc thêm `video-library`, reference `lyric-video-effects.md`.
  Khi cần ảnh tĩnh có sao, đom đóm hoặc tia nắng, đọc thêm
  reference `photo-ambient-effects.md` của `video-library`. Hai reference bổ trợ không thay workflow chính.
- **Dựng video từ DỮ LIỆU** (bản tin, deep-dive, repo hôm nay): `render` + một spec
  `schema_version: 1`. `brand` bắt buộc; thiếu là mã 2. Khuôn spec: `docs/CONTRACT.md`.
  Video tin cần 1–2 ảnh thật của chủ thể: làm bước «tìm ảnh» sau dossier, trước storyboard —
  [tìm ảnh cho video tin](news-image-search.md). Project HyperFrames tự dựng: `render --project-dir`.
- **Biến một video dài đã xong thành loạt short/reel 9:16 dựng lại từ nguồn** (đề xuất ý tưởng, cắt giọng theo điểm đo, bố cục infographic dọc, icon động, duyệt ảnh tĩnh rồi mới render): đọc skill `video-long-to-shorts`. Vừa giao xong một video dài thì hỏi người dùng có muốn làm short không. Chỉ có mp4 cần cắt khung + phụ đề thì vẫn là `video-edit`.
- **Đã có video câm, cần giọng**: `narrate`. Ghim `--profile`, đừng dùng `--instruct` cho bản
  giao (mỗi câu một giọng khác).
- **Avatar nói** (mặt người dùng hoặc người đã đồng ý nói theo WAV mới; mở bài, kết bài, khung góc xen slide; hồ sơ avatar dùng lại): đọc skill `avatar-create` TRƯỚC, kể cả khi chỉ cần một lệnh `video-studio avatar`. Skill sở hữu cổng đồng ý, lối đi optimize → render → qa và hồ sơ trong trạm.
- **Có footage quay thật**: `edit` → đọc skill `video-edit` trước khi cắt; quy trình là hỏi →
  chốt → dựng, không phải một nút bấm.
- **Cảnh minh hoạ sinh bằng AI từ chữ hoặc ảnh** (b-roll, cảnh mở, cảnh chuyển, ảnh tĩnh → chuyển động): đọc skill `video-scene-generation` TRƯỚC (sở hữu tiền kiểm, prompt, nháp → bản thật, QA, giấy phép và khối genvideo), rồi `video-studio genvideo` — `doctor` → `plan` → `generate --preset draft --out <project>/genvideo/draft` xem thử → `generate --preset final --out <project>/genvideo` cùng prompt và seed; chi tiết, số đo và giấy phép ở `docs/MINIMAX-H3.md`. Giới hạn: clip 4–8 s, khoảng 8–9,5 phút mỗi clip `final` (prompt mới cộng ~75 s), chỉ Windows + GPU NVIDIA, đầu ra đăng được, kể cả nền tảng toàn cầu không chặn vùng (chủ máy quyết, chấp nhận rủi ro V.4), ghi rõ do máy tạo, không mạo danh người hay thương hiệu; cho bên thứ ba dùng tính năng sinh (V.2/V.5) chưa làm. Mặt người thật (mọi trường hợp, kể cả từ tên trong prompt hay đã đồng ý) đi `avatar-create`, không đi `genvideo`.
- **Cần xử lý một vùng hoặc logo nhìn thấy trong video đã có**: đọc skill `video-cleanup`; chọn
  ROI, thời gian và method rõ ràng, xem preview, rồi apply ra file mới và verify manifest.
- **"Làm video giống video này" (link hoặc tệp mẫu)**: đọc `video-mimic` (phương pháp nhanh) → [`storyboard-remix.md`](storyboard-remix.md) → `render`/`edit`; quy trình ở `docs/reference-to-remix.md`. Chỉ tải khi người dùng nói đúng URL; ý tưởng, hook, lịch đăng thì sang `agent-marketing-team`; nhân bản người trong mẫu thì từ chối.
- **Video giới thiệu lô đất / BĐS dọc 9:16 trên ảnh vệ tinh** (ghim, ranh xã–tỉnh, A×B, khoảng cách, bán kính 5 phút): đọc `video-kit`, kit `real-estate`, cách dựng `land-plot` (`references/real-estate/land-plot.md`) — template `index.html` + `CFG`, dựng bằng `render --project-dir`; cổng quyền ảnh nền trước.
- **Video giới thiệu MỘT dự án BĐS cụ thể từ dữ liệu bản đồ thật** (research có nguồn, storyboard, quay Google Earth/MapLibre bằng script, tô viền ranh, ghim + khoảng cách, hiệu ứng nhà 3D, cổng duyệt Fable/Opus): đọc `video-kit`, kit `real-estate`, cách dựng `location` (`references/real-estate/location.md`, bao trùm cách dựng `land-plot`).
- **Mổ xẻ video mẫu từng cảnh bằng máy** (cảnh, nhịp, khung đổi, chữ phủ, camera, màu; so bản dựng với mẫu): đọc skill `video-mimic`, phương pháp sâu (rea-video offline, VLM tắt), rồi [`storyboard-remix.md`](storyboard-remix.md).
- **Sắp chế một layout mới**: đọc skill `video-library` + `docs/THEME-LIBRARY.md` TRƯỚC —
  chọn từ thư viện rồi mới sáng tác.
- **Người dùng hỏi "đồ của tôi nằm đâu / xoá được không"**: `docs/WORKSPACE.md`.
- **Infographic tĩnh hoặc lớp infographic dùng trong video**: đọc skill `infographic-production` để thiết kế quan hệ thông tin, tạo ảnh thành phần và ghép chữ chỉnh sửa được. Với infographic tĩnh thì không chạy engine video.
- **Deck HTML bài giảng/trình chiếu cần QA bố cục**: ngoài phạm vi video — plugin `agent-design-studio`, skill `design-routing`, mode `static-artifact`.
