# Hướng dẫn cho agent — dựng video bằng `video-studio`

Lấy đường `<ô scratch>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot scratch`.

Hai mảnh ghép:

- **HyperFrames** (gọi qua `npx hyperframes@<bản ghim>`) — viết HTML/CSS/GSAP → render **MP4 câm**.
- **Trạm giọng** (`agent-voice-studio`, cài trong cùng venv) — đọc lời dẫn tiếng Việt rồi ghép
  vào video.

Repo này là lớp ở giữa: nó biết trạm nằm đâu, bản engine nào, template nào, và biến mọi thứ hỏng
thành **mã thoát có nghĩa** thay vì traceback.

## A. Hợp đồng chung của mọi lệnh

| Mã thoát | Nghĩa | Việc phải làm |
|---|---|---|
| 0 | xong | — |
| 1 | engine/render hỏng giữa chừng | chạy lại có thể qua; đọc log stderr |
| 2 | gọi sai / cấu hình sai | **sửa rồi mới chạy lại** — chạy lại y nguyên là vô ích |
| 3 | thiếu trạm hoặc công cụ | cài tiếp; dùng `doctor` cho HyperFrames/trạm, còn `cleanup` báo riêng ffmpeg/ffprobe |

Có `--json` thì **dòng cuối stdout** là một dòng JSON; mọi log người đọc nằm ở stderr. Gọi từ
PowerShell thì đọc `$LASTEXITCODE`, **đừng** `2>&1` (PS 5.1 biến mỗi dòng stderr thành lỗi và
`$?` thành `False` dù mã thoát là 0).

## B. Chọn đúng tiền kiểm

```
# Chỉ sửa một vùng trong video local: không cần HyperFrames, Node, Chromium hay trạm
video-studio cleanup inspect --input input.mp4 --json

# Các lệnh dựng cần engine/station:
video-studio doctor --json          # node ≥ 22, ffmpeg, Chromium, font, trạm
video-studio init --station <trạm>  # dựng trạm (xem docs/WORKSPACE.md cho hai chế độ)
video-studio render …               # spec JSON → video theo template
video-studio render --project-dir <thư mục> --out <thư mục ra>   # project HyperFrames tự dựng: check --strict + render engine ghim
video-studio narrate …              # video câm + lời dẫn → video có giọng
video-studio preview --project …    # soi trên trình duyệt (chạy tới khi Ctrl+C)
video-studio edit …                 # cắt footage quay thật
video-studio reference …            # video mẫu → khung, lưới, transcript, hồ sơ quyền (docs/reference-to-remix.md)
```

## C. Dựng video từ dữ liệu: `render`

```
video-studio render --project topstory --input spec.json --out <thư mục> --json
```

`--project` chọn **template** (`news` · `news-weekly` · `topstory` · `repo-today`), `--input` là
**spec** `schema_version: 1` — xem `docs/CONTRACT.md`. Bốn khối hợp đồng của spec: `brand`,
`voice`, `bgm`, `outputs`; phần còn lại là nội dung.

**`brand` là bắt buộc.** Thiếu nó là mã 2 chứ không phải một mặc định âm thầm: engine không mang
sẵn tên hay tên miền của ai, nên "quên khai brand" không bao giờ ra một video mang danh tính của
người khác.

**Project tự dựng:** `render --project-dir DIR --out OUT` kiểm `check --strict` rồi render bằng engine
ghim. Project chỉ gồm `index.html`, tệp tĩnh ở gốc và `assets/`; được chép sang thư mục tạm, không đi
theo symlink/junction, và bị từ chối (mã 2) nếu có `.npmrc`, `package.json` hay `node_modules/`. Tệp đổi
(thành liên kết, kích thước, giờ sửa) giữa lúc quét và lúc chép ⇒ mã 2. File ra là `OUT/<tên thư mục>.mp4` (tên
thư mục phải là một tên tệp trần): liên kết hoặc thư mục tại đích ⇒ mã 2; tệp thường đã có bị thay kèm cảnh báo
`[warn] ghi đè`. Lỗi `check --strict` hiện tối đa 60 dòng cuối.

Ảnh và clip khai bằng đường **tương đối so với file spec**. `--brand brand.json` để tách phần
thương hiệu ra dùng lại cho nhiều số báo.

## D. Lồng tiếng: `narrate`

```
video-studio narrate --video silent.mp4 --file loi-dan.txt --out final.mp4 --profile <tên> --json
video-studio narrate --project demo --text "Xin chào…" --out final.mp4        # render rồi lồng tiếng
```

- `--mode fit` (mặc định): giọng dài hơn thì **giữ khung hình cuối**; video dài hơn thì **đệm im
  lặng**. `--mode shortest` cắt theo cái ngắn hơn.
- `--profile` ghim một giọng cho cả video. Đừng dùng `--instruct` cho bản giao: nó thiết kế lại
  giọng theo từ khoá và cho ra **một giọng khác cho mỗi câu**.
- `--bgm <style|none>` trộn nhạc nền dưới giọng; thư viện nhạc nằm ở trạm giọng.
- Với `--project`, bản render câm trung gian nằm trong `<ô scratch>/` và bị dọn sau khi xong
  (giữ lại bằng `--keep-silent`) — không bao giờ rơi vào thư mục bạn giao cho người khác.

## E. Xem trước: `preview`

```
video-studio preview --project demo [--port 5173]
```

Chạy tới khi Ctrl+C; **đừng gọi trong lịch chạy tự động**. Nó dùng **đúng bản engine đã ghim** —
soi bằng một bản khác là soi một video khác.

## F. Chỉnh một vùng trong video đã có: `cleanup`

Bốn bước `inspect` → `preview` → `apply` → `verify`, chỉ cần ffmpeg/ffprobe (không HyperFrames,
Node, Chromium hay trạm). Lệnh mẫu đủ cờ, quy ước ROI, điều kiện Phase 1 và mã thoát:
`docs/CONTRACT.md` mục «Cleanup video local». Che hoặc crop
không khôi phục nền; `visual_review` và `overall` vẫn `NOT_CHECKED` cho tới khi người xem kiểm
video và tiếng. Quy trình đầy đủ: skill `video-cleanup`.

## G. Cắt footage quay thật: `edit`

```
video-studio edit --footage <thư mục quay> --out <thư mục ra>            # bóc lời + gom cụm
video-studio edit --footage … --out … --edl edl.json --build-subtitles   # dựng bản cắt
```

Không có `edl.json` thì lệnh **dừng ở bước gom cụm** và in bước tiếp theo: đọc `takes_packed.md`,
chọn đoạn, viết EDL. Quy trình đầy đủ + luật cứng: skill `video-edit`.

## G2. Đọc video mẫu: `reference`

```
video-studio reference init --name demo [--url U | --file F]    # dựng project + provenance.json
video-studio reference frames --input V --at 1,5.5 --out DIR    # khung có PTS thật
video-studio reference tiles --input V --every 2 --out DIR      # lưới khung (số ô khớp số khung ghi ra)
video-studio reference transcribe --input V --project P         # phụ đề gốc, rồi ASR tại máy
video-studio reference fetch --url U --allow-url U --project P  # mặc định chỉ in kế hoạch; thêm --go để tải
video-studio reference audit --project P                        # tài sản với hồ sơ quyền
video-studio reference audit --spec FILE                        # spec/EDL chỉ được trỏ tệp trong assets/
```

- `--name` là tên trần: không dấu ngăn, không ổ đĩa, không kết thúc bằng dấu chấm hoặc khoảng trắng
  (Windows cắt chúng đi nên tên ghi ra lệch tên đã khai) — sai là mã 2.
- `transcribe` ưu tiên phụ đề đưa tay, rồi phụ đề cạnh video, rồi luồng chữ nhúng. Khi lấy luồng nhúng,
  transcript ghi `_source_language` (thẻ thật của luồng; `language_code` vẫn là điều đã xin). Không luồng nào
  khớp `--language` thì lệnh vẫn dùng luồng chữ đầu tiên và **cảnh báo trên stderr**: đưa `--subs` nếu cần
  đúng ngôn ngữ.
- `audit --spec` đọc mọi chuỗi trong spec của `render` hay EDL của `edit`; chuỗi nào là tệp có thật mà nằm
  ngoài `assets/` của project (hoặc template của repo) là một phát hiện, mã 2. Lệnh chỉ đọc, không mở tệp
  đích; `..`, đường tuyệt đối và liên kết mềm đều bị bắt. Không có `--project` thì project là thư mục chứa spec.
- Đuôi `.unknown_video` (yt-dlp đặt khi không biết đuôi) được `frames`, `tiles`, `transcribe` nhận như `fetch`;
  ffprobe vẫn kiểm nội dung container.
- Video mẫu có cổng quyền: chưa có phép tải thì giữ `rights_pending` và chỉ phân tích tệp của người dùng.
  Chi tiết: `docs/reference-to-remix.md`.

## H. Biến môi trường

Bảng đủ (`WS_AGENT_VIDEO_STUDIO`, `HYPERFRAMES_VERSION`, `HYPERFRAMES_WORKDIR`, `NODE_DIR`, `FFMPEG_DIR`,
`VIDEO_FONT`, `CHROME_BIN`, `VOICE_STATION`) ở
`docs/CONTRACT.md` mục 3 «Biến môi trường». Thêm một biến chỉ
dùng khi không cài `-e`: `VIDEO_STUDIO_REPO` chỉ thẳng bản clone repo.

## I. Bốn chỗ hay hỏng

1. **Bản engine trôi.** `latest` làm lượt render đêm nay khác lượt tuần sau mà không ai đổi gì.
   Ở đây bản trôi bị từ chối ngay ở tầng cấu hình; nâng bản là việc có chủ đích: render hồi quy
   rồi mới đổi `HYPERFRAMES_VERSION`. `doctor --check-updates` chỉ **báo**.
2. **Hai nguồn sự thật.** Vừa có `workspaces/` trong repo vừa có trạm ngoài ⇒ `doctor` trả mã 3.
   Giữ MỘT trạm.
3. **Đường tuyệt đối trong composition.** Không chạy được trên máy khác, và dấu `:` của ổ đĩa
   Windows còn làm vỡ filtergraph của ffmpeg.
4. **Quên `brand` trong spec.** Mã 2 — đúng như thiết kế.

## J. Nâng bản engine

```
video-studio doctor --check-updates --json     # chỉ báo, không bao giờ tự nâng
video-studio doctor --hf <bản mới>             # thử máy với bản mới
HYPERFRAMES_VERSION=<bản mới> video-studio render …   # render hồi quy rồi so
```

Chỉ khi bản mới ra video tương đương (so khung hình + thời lượng ± 1 s) mới đổi bản ghim trong
`station.json`. Hoàn tác: đổi `HYPERFRAMES_VERSION` về bản cũ.
