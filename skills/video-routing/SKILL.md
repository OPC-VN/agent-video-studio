---
name: video-routing
description: Use when an agent must choose a video product approach, clarify a brief, or set up, check or drive a HyperFrames video station through the video-studio CLI. Covers training, explainers, data news and character stories across engines and styles, or adapt a reference or viral video into an original one (routes to video-reference-analysis then the storyboard-remix reference); not for writing a composition's HTML/CSS/animation or cutting footage by hand.
---

# Định tuyến việc dựng video qua `video-studio`

Skill này là **cửa vào**: nó nói việc nào đi lệnh nào, thứ tự an toàn, và chỗ phải dừng hỏi
người dùng. Mọi lệnh tuân **một hợp đồng**: mã thoát `0` ok · `1` lỗi render (chạy lại được) ·
`2` gọi/cấu hình sai (sửa rồi mới chạy) · `3` thiếu trạm/công cụ (cài tiếp); có `--json` thì
dòng cuối stdout là một dòng JSON, log người đọc ở stderr.

## Chọn hướng sản phẩm

Với mọi yêu cầu tạo video, điều phối theo [workflow chung](references/video-workflow.md):
chọn nhánh theo đầu ra, dùng video mẫu nếu có, rồi nối brief → treatment → storyboard → dựng →
kiểm. Nếu chỉ yêu cầu phân tích hoặc thiết kế thì dừng đúng đầu ra được giao. Với lyric video có
mẫu, dùng phân tích mẫu trước rồi chuyển sang `music-to-video`; cue lời luôn lấy từ bản thu mới.
Nếu người dùng muốn tạo template tái sử dụng từ mẫu, dùng nhánh riêng của workflow chung; template
được thiết kế chưa đồng nghĩa có mã chạy hay quyền dùng lại media mẫu.

Khi chỉ nghiên cứu hoặc mở rộng concept, phong cách hay kỹ thuật video, vẫn tra thư viện theo
[workflow chung](references/video-workflow.md) ở bước brief → treatment. Đây là nghiên cứu video;
ý tưởng chiến dịch hay lịch đăng thuộc marketing. Nếu chỉ được giao tra cứu, không ghi catalog
hay tải asset. Trong công việc dựng video có quyền ghi trạm, nguồn mới hữu ích để tái dùng được
lập thẻ liên kết theo `video-theme-library` và kiểm tìm lại qua chỉ mục chung; link không cấp
quyền sao chép nội dung.

Khi cần tìm hiệu ứng hoặc đóng gói pattern dùng lại, chuyển sang `video-theme-library`: phân biệt
thẻ tham chiếu, mã có sẵn và mức kiểm; trong phạm vi đã giao, chủ động lưu dữ liệu đã tách khỏi
project và có quyền vào trạm được chọn. Thao tác tìm không tự ghi và không tự phát hành vào repo.

Khi yêu cầu bắt đầu từ mục tiêu người xem, hãy đọc
[`references/product-profiles.md`](references/product-profiles.md) trước khi chọn cách dựng.
Chọn **một nhóm chính** theo điều người xem cần hiểu hoặc làm; video lai có thể có rubric phụ.
Engine, phong cách, nền tảng, khung hình và thời lượng không tự quyết nhóm. Reference cũng nêu
intake gọn và các điểm quyết định cần hỏi.

Khi brief có lỗi chất lượng cụ thể hoặc cần bàn giao output, đọc đúng thẻ trong
[`references/production-techniques.md`](references/production-techniques.md). Đây là checklist
để chọn bước phù hợp; skill hiện có vẫn sở hữu việc thực thi. Với footage quay thật đọc
skill `video-edit`; với cleanup vùng trong video đọc
skill `video-cleanup`. Không mở mọi thẻ nếu brief không gọi tới.

Khi yêu cầu cần xử lý media bằng FFmpeg, tra danh mục `ffmpeg-tool-index.md` trong skill
`video-edit` để chọn luồng đã có; không suy rằng mọi hiệu ứng đề xuất đã được triển khai.

Video giảng dạy/kể chuyện trộn người hoặc avatar + màn hình + hoạt họa (từ lời thoại, clip thô, ý tưởng ra storyboard có mã, manifest tài nguyên, khung hình chính): dùng `vlog-design`. Khi cần thiết kế hoặc chỉnh storyboard khác, đọc [`storyboard-general.md`](references/storyboard-general.md) để phân tích nguồn, tra motion và bàn giao thiết kế từng cảnh. Khi được giao dựng đầy đủ, dùng quy trình ba draft trong workflow chung; nếu chỉ giao storyboard thì dừng ở storyboard.

Nhân vật hoặc vật nét mực chuyển động thủ tục, tua được: dùng `line-art-motion`.

## Bước 1 — chọn đúng tiền kiểm

- Các lệnh cần HyperFrames hoặc trạm: chạy `video-studio doctor --json` trước. Mã `3` ⇒ đọc
  `errors` + `hint`, hướng dẫn người dùng cài phần thiếu (Node ≥ 22, ffmpeg, trạm). Đừng tự cài
  thay khi chưa được giao.
- `cleanup` là luồng FFmpeg độc lập; không cần doctor, Node, HyperFrames hay trạm. Nó tự báo mã
  `3` nếu thiếu ffmpeg/ffprobe.
- `--offline` khi không được phép gọi mạng (không chạy `npx`/`npm`).
- `--check-updates` chỉ **báo** bản HyperFrames mới; nâng bản là việc có chủ đích (render hồi quy
  trước, đổi `HYPERFRAMES_VERSION` sau). Không bao giờ dùng `latest`.

## Bước 2 — trạm: `video-studio init`

Trước khi chọn trạm, cài, di trú hoặc tra lệnh, đọc [trạm và bảng lệnh](references/station-and-commands.md).
Chi tiết từng lệnh, tiền kiểm, biến môi trường, chỗ hay hỏng: [cli-guide](references/cli-guide.md).
Trên máy có `OPCOS_WORKSPACES`, `--mode embedded --yes` chọn trạm trong repo.

## Bước 3 — chọn đúng việc

- **Lyric video từ một bản nhạc**: workflow sở hữu là `music-to-video`;
  khi cần chữ theo nhạc đọc thêm skill `lyric-video-effects`.
  Khi cần ảnh tĩnh có sao, đom đóm hoặc tia nắng, đọc thêm
  skill `photo-ambient-effects`. Hai skill bổ trợ không thay workflow chính.
- **Dựng video từ DỮ LIỆU** (bản tin, deep-dive, repo hôm nay): `render` + một spec
  `schema_version: 1`. `brand` bắt buộc; thiếu là mã 2. Khuôn spec: `docs/CONTRACT.md`.
  Video tin cần 1–2 ảnh thật của chủ thể: làm bước «tìm ảnh» sau dossier, trước storyboard —
  [tìm ảnh cho video tin](references/news-image-search.md). Project HyperFrames tự dựng: `render --project-dir`.
- **Biến một video dài đã xong thành loạt short/reel 9:16 dựng lại từ nguồn** (đề xuất ý tưởng, cắt giọng theo điểm đo, bố cục infographic dọc, icon động, duyệt ảnh tĩnh rồi mới render): đọc skill `video-long-to-shorts`. Vừa giao xong một video dài thì hỏi người dùng có muốn làm short không. Chỉ có mp4 cần cắt khung + phụ đề thì vẫn là `video-edit`.
- **Đã có video câm, cần giọng**: `narrate`. Ghim `--profile`, đừng dùng `--instruct` cho bản
  giao (mỗi câu một giọng khác).
- **Avatar nói** (mặt người dùng hoặc người đã đồng ý nói theo WAV mới; mở bài, kết bài, khung góc xen slide; hồ sơ avatar dùng lại): đọc skill `avatar-create` TRƯỚC, kể cả khi chỉ cần một lệnh `video-studio avatar`. Skill sở hữu cổng đồng ý, lối đi optimize → render → qa và hồ sơ trong trạm.
- **Có footage quay thật**: `edit` → đọc skill `video-edit` trước khi cắt; quy trình là hỏi →
  chốt → dựng, không phải một nút bấm.
- **Cảnh minh hoạ sinh bằng AI từ chữ hoặc ảnh** (b-roll, cảnh mở, cảnh chuyển, ảnh tĩnh → chuyển động): đọc skill `video-scene-generation` TRƯỚC (sở hữu tiền kiểm, prompt, nháp → bản thật, QA, giấy phép và khối genvideo), rồi `video-studio genvideo` — `doctor` → `plan` → `generate --preset draft --out <project>/genvideo/draft` xem thử → `generate --preset final --out <project>/genvideo` cùng prompt và seed; chi tiết, số đo và giấy phép ở `docs/MINIMAX-H3.md`. Giới hạn: clip 4–8 s, khoảng 8–9,5 phút mỗi clip `final` (prompt mới cộng ~75 s), chỉ Windows + GPU NVIDIA, đầu ra đăng được, kể cả nền tảng toàn cầu không chặn vùng (chủ máy quyết, chấp nhận rủi ro V.4), ghi rõ do máy tạo, không mạo danh người hay thương hiệu; cho bên thứ ba dùng tính năng sinh (V.2/V.5) chưa làm. Mặt người thật (mọi trường hợp, kể cả từ tên trong prompt hay đã đồng ý) đi `avatar-create`, không đi `genvideo`.
- **Cần xử lý một vùng hoặc logo nhìn thấy trong video đã có**: đọc skill `video-cleanup`; chọn
  ROI, thời gian và method rõ ràng, xem preview, rồi apply ra file mới và verify manifest.
- **"Làm video giống video này" (link hoặc tệp mẫu)**: đọc `video-reference-analysis` → [`storyboard-remix.md`](references/storyboard-remix.md) → `render`/`edit`; quy trình ở `docs/reference-to-remix.md`. Chỉ tải khi người dùng nói đúng URL; ý tưởng, hook, lịch đăng thì sang `agent-marketing-team`; nhân bản người trong mẫu thì từ chối.
- **Video giới thiệu lô đất / BĐS dọc 9:16 trên ảnh vệ tinh** (ghim, ranh xã–tỉnh, A×B, khoảng cách, bán kính 5 phút): đọc skill `land-plot-map-video` — template `index.html` + `CFG`, dựng bằng `render --project-dir`; cổng quyền ảnh nền trước.
- **Video giới thiệu MỘT dự án BĐS cụ thể từ dữ liệu bản đồ thật** (research có nguồn, storyboard, quay Google Earth/MapLibre bằng script, tô viền ranh, ghim + khoảng cách, hiệu ứng nhà 3D, cổng duyệt Fable/Opus): đọc skill `real-estate-location-video` (bao trùm `land-plot-map-video`).
- **Mổ xẻ video mẫu từng cảnh bằng máy** (cảnh, nhịp, khung đổi, chữ phủ, camera, màu; so bản dựng với mẫu): đọc skill `video-reverse-engineer` (rea-video offline, VLM tắt) rồi `video-reference-analysis`/[`storyboard-remix.md`](references/storyboard-remix.md).
- **Sắp chế một layout mới**: đọc skill `video-theme-library` + `docs/THEME-LIBRARY.md` TRƯỚC —
  chọn từ thư viện rồi mới sáng tác.
- **Người dùng hỏi "đồ của tôi nằm đâu / xoá được không"**: `docs/WORKSPACE.md`.
- **Infographic tĩnh hoặc lớp infographic dùng trong video**: đọc [infographic-production](../infographic-production/SKILL.md) để thiết kế quan hệ thông tin, tạo ảnh thành phần và ghép chữ chỉnh sửa được. Với infographic tĩnh thì không chạy engine video.
- **Deck HTML bài giảng/trình chiếu cần QA bố cục**: ngoài phạm vi video — plugin `agent-design-studio`, skill `design-routing`, mode `static-artifact`.

## Bước 4 — lời đọc (narration) bằng giọng clone

Mọi video có giọng đọc cần lời viết cho **tai**, không chép văn viết. Trước khi soạn `narration`, `say`,
`lead`, `intro`, `outro`, `narration_short` hay file `--text`, đọc skill `voice-routing` của repo
`agent-voice-studio` (nguồn chuẩn duy nhất, đừng chép lại ở đây):

- **Chuẩn hoá từ nước ngoài, số phiên bản, ngày giờ, tên miền** ngay trong lời đọc (`vietnamese-tts-script.md`).
- **Sắc thái = marker trong lời, không phải đổi giọng.** Đa dạng đến từ `[ten-marker]` đặt ở đầu câu; giọng
  giữ nguyên. Tên marker lấy từ profile (`voice-studio profiles list --json` cho số marker;
  tên nằm trong `<profile>.profile.json` của thư mục giọng), **không tự đặt tên**. Phân bổ theo bố cục
  video, kiểm danh sách ở mục "Phân bổ sắc thái theo bố cục video" của `vietnamese-tts-script.md`.
- Marker chỉ đặt ở **trường chỉ để đọc** (`narration`, `say`, `intro`, `outro`, `narration_short`, nội dung
  `narrate --text/--file`). Trường vừa đọc vừa hiện lên màn hình hay web (`summary`/`tldr` của bản tin
  ngày) thì KHÔNG đặt marker. Engine dựng bản tin gỡ marker khỏi phụ đề và gạch đầu dòng, nhưng đó là
  lưới an toàn, không phải lý do để viết marker vào chữ hiển thị.
- Profile không có marker thì viết lời không marker; marker lạ bị gỡ, không bao giờ được đọc to.

## Biến môi trường

`VIDEO_STATION` (gốc trạm; tên cũ `VIDEO_ROOT`) · `HYPERFRAMES_VERSION` (bản cụ thể x.y.z) ·
`HYPERFRAMES_WORKDIR` · `NODE_DIR` · `FFMPEG_DIR` · `VIDEO_FONT` · `CHROME_BIN` ·
`VOICE_STATION` (trạm giọng cho lồng tiếng).
