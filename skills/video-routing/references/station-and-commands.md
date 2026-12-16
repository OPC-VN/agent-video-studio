# Trạm và bảng lệnh

In đường trạm đang dùng bằng `python "<gốc plugin>/scripts/station_resolve.py" root`.

## Trạm: `video-studio init`

Trạm là nơi chứa project, seed, skill cho agent, nháp, cache — **không** nằm trong git.

1. **Máy đã chọn trạm ngoài** (biến `WS_AGENT_VIDEO_STUDIO` hoặc một biến cũ đã đặt, hoặc
   `studio.local.json` ghi `separate`): `init` dùng trạm đó, không hỏi. Vẫn nên truyền
   `--station <đường>` **tường minh** để không bao giờ dựng nhầm `workspaces/`.
   `--yes` không bao giờ hỏi: máy đặt `OPCOS_WORKSPACES` thì ra `<đích do bộ phân giải OpcOS trả về>` (chạy không người cũng
   vậy), không đặt thì ra trạm trong repo (`<repo>/workspaces`); muốn trạm trong repo trên máy có biến:
   `--mode embedded --yes`. Không có biến mà `--non-interactive` thiếu `--yes`/`--mode` ⇒ mã 2. Trạm
   trong repo đã có dữ liệu thì được giữ (có người hỏi "giữ hay chuyển").
2. **Người dùng mới**: trình bảng hai lựa chọn (`init` in sẵn khi không có người trả lời) —
   `embedded` (gọn trong repo, **khuyến nghị**) hay `separate` (trạm ngoài, cho người rành kỹ
   thuật / nhiều máy). **Chờ người dùng chọn**, rồi chạy lại với `--mode …`, `--yes` (không biến: trạm
   trong repo) hoặc `--station DIR` (= separate).
3. **Trạm đời cũ** (project `news/`, `topstory/` còn nằm ở gốc):
   - `video-studio init --station <trạm> --migrate --dry-run` → đọc kế hoạch cùng người dùng.
   - Được đồng ý mới bỏ `--dry-run`. Làm ngoài giờ lịch render; đóng preview/trình duyệt đang
     mở file trong trạm.
   - Di trú chỉ chạm: `news/`, `topstory/` → `projects/`, ghim bản HyperFrames trong
     `package.json`, filler từ trạm giọng, `demo/`, `station.json`, và gỡ bản skill đời cũ đã
     chép vào `<trạm>/.claude/skills` + `<trạm>/.agents/skills` cùng `skills-lock.json` (skill đọc từ repo, trạm
     không giữ bản chép). Mọi thư mục khác ở gốc trạm để nguyên.
   - Sai thì `video-studio init --station <trạm> --undo` (file người dùng đã sửa sau lần init
     được giữ lại và báo tên).

## Bảng lệnh

| Việc | Lệnh | Trạng thái |
|---|---|---|
| Kiểm máy + trạm | `video-studio doctor [--json] [--hf x.y.z] [--check-updates] [--offline]` | có |
| Dựng / di trú / hoàn tác trạm | `video-studio init [--station DIR] [--migrate] [--dry-run] [--undo]` | có |
| Spec JSON → video theo template | `video-studio render --project <template> --input <spec> --out <thư mục> [--images <images.json>]` | có |
| Lồng tiếng cho video câm | `video-studio narrate --video <mp4>\|--project <tên> --text\|--file … --out <mp4>` | có |
| Xem trước project | `video-studio preview [--project <tên\|thư mục>]` | có |
| Chỉnh footage quay thật | `video-studio edit --footage <dir> --out <dir> [--edl edl.json]` | có |
| Chỉnh một vùng trong video local | `video-studio cleanup inspect\|preview\|apply\|verify` | có; đọc skill `video-cleanup` |
| Đọc video mẫu, lập hồ sơ nguồn, kiểm tài sản | `video-studio reference init\|frames\|tiles\|transcribe\|fetch\|audit` | có; đọc skill `video-mimic` rồi `storyboard-remix.md`; `fetch` chỉ in kế hoạch, tải cần `--go` và phép đích danh |
| Zip cả trạm | `video-studio backup --out <file>.zip` | có |
| Chuyển trạm ra ngoài repo | `video-studio migrate --to separate [--station DIR]` (thiếu `--station` thì hỏi nơi dời; agent không có terminal phải hỏi người dùng rồi truyền `--station`) | có |
| Cập nhật bản clone | `video-studio update` | có |
| Đóng gói / nhập dữ liệu cá nhân | `video-studio export` · `import` | chưa có trong bản này |

Lệnh "chưa có" trả mã `2` kèm lời báo — đừng thử lại, báo người dùng.

## Chọn đúng tiền kiểm

- Các lệnh cần HyperFrames hoặc trạm: chạy `video-studio doctor --json` trước. Mã `3` ⇒ đọc
  `errors` + `hint`, hướng dẫn người dùng cài phần thiếu (Node ≥ 22, ffmpeg, trạm). Đừng tự cài
  thay khi chưa được giao.
- `cleanup` là luồng FFmpeg độc lập; không cần doctor, Node, HyperFrames hay trạm. Nó tự báo mã
  `3` nếu thiếu ffmpeg/ffprobe.
- `--offline` khi không được phép gọi mạng (không chạy `npx`/`npm`).
- `--check-updates` chỉ **báo** bản HyperFrames mới; nâng bản là việc có chủ đích (render hồi quy
  trước, đổi `HYPERFRAMES_VERSION` sau). Không bao giờ dùng `latest`.

## Lời đọc (narration) bằng giọng clone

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

`WS_AGENT_VIDEO_STUDIO` (gốc trạm; tên cũ `VIDEO_STATION`, `VIDEO_ROOT`) · `HYPERFRAMES_VERSION` (bản cụ thể x.y.z) ·
`HYPERFRAMES_WORKDIR` · `NODE_DIR` · `FFMPEG_DIR` · `VIDEO_FONT` · `CHROME_BIN` ·
`WS_AGENT_VOICE_STUDIO` (trạm giọng cho lồng tiếng; tên cũ `VOICE_STATION`).
