---
title: video-studio calling contract
status: stable
api_version: "1.0.0"
schema_version: 1
audience: pipelines, schedulers, agents
---

# Hợp đồng gọi `video-studio`

Tài liệu này là thứ bên gọi cần đọc — pipeline marketing, lịch chạy nền, hay một agent khác.
Hợp đồng gồm **bốn điều**: mã thoát · một dòng JSON cuối stdout · biến môi trường · spec dữ
liệu. Giữ nguyên bốn điều đó thì bên trong engine đổi thế nào cũng không làm hỏng bên gọi.

Cùng một hợp đồng với `voice-studio`, cố ý: một người viết script chỉ phải học một lần.

## 1. Mã thoát

| Mã | Nghĩa | Bên gọi nên làm gì |
|---|---|---|
| `0` | xong | đọc dòng JSON cuối, lấy danh sách file |
| `1` | lỗi engine / render | **chạy lại được** — render sập, hết bộ nhớ, worker chết |
| `2` | hợp đồng sai | **sửa cấu hình rồi mới chạy lại** — thiếu tham số, spec thiếu `brand`, bản HyperFrames không phải bản cụ thể |
| `3` | trạm / công cụ thiếu | **cài tiếp** — chưa có trạm video, thiếu Node hay ffmpeg; chạy `video-studio doctor` |

Phân biệt 1 với 2–3 là để lịch chạy biết **khi nào thử lại là vô ích**. Retry một lỗi hợp đồng
chỉ tạo ra ba lần hỏng thay vì một.

**Ngoại lệ có tên trong mã 1 — `RENDER_STUCK:`.** Lỗi mở đầu bằng chuỗi này (từ `probe`, hoặc từ
`render` khi MỌI lần thử chết ở `Navigation timeout` ở frame 0) nghĩa là **môi trường render của
máy bị kẹt**, không phải project hỏng: chạy lại ngay vẫn hỏng, **khởi động lại máy** thì hết (Mac
mini 02/10/2026). Bên gọi nên dừng và báo người, không thử lại vòng nữa.

`video-studio probe [--timeout 30] [--json]` render thử một trang 320×180 dài 0,5 s, không tài
nguyên ngoài (vài giây trên máy khoẻ): `0` dùng được · `1` hỏng — `RENDER_STUCK:` nếu phần RENDER
quá `--timeout`, hoặc render HỎNG kèm Navigation timeout; hỏng kiểu khác không mang tiền tố đó ·
`3` thiếu công cụ: không có `npx`, hoặc LÀM ẤM hỏng. Làm ấm chạy TRƯỚC và NGOÀI `--timeout`:
`npx hyperframes@<bản> --version` rồi `browser ensure` nếu chưa thấy Chromium, mỗi bước trần 600 s
(lần đầu sau nâng bản ghim có thể mất vài phút; thường vài giây). JSON khi xong:
`{"ok": true, "seconds", "hyperframes"}` (`seconds` chỉ tính phần render).
Pipeline đặt nó **trước** các bước tốn kém (agent, TTS).

`--heal [--diag-dir DIR] [--heal-waits 60,600]` (0.2.7): lần đầu ra `RENDER_STUCK` thì **chụp gói
chẩn đoán** vào `DIR/<YYYYmmdd-HHMMSS>/` (tiến trình top CPU, tiến trình Chrome/HyperFrames và số mồ
côi, thư mục tạm của Chrome, lỗi + output của lần probe; macOS thêm `pmset -g assertions`/`therm` và
10 phút `log show` của WindowServer/coreaudiod — không ghi biến môi trường, không dòng lệnh tiến trình,
secret bị che ba lớp: giá trị env có tên như secret, tên khoá nhạy cảm, hình dạng token), rồi **tự chữa**: giết Chrome headless / node `hyperframes … render` **mồ côi** (cha đã chết; Windows:
cùng phiên đăng nhập + cùng SID chủ, chống PID cấp lại bằng giờ tạo) của user cùng cây con — không đụng `preview
--background` hay tiến trình còn cha —, xoá `puppeteer_dev_chrome_profile-*` / `hyperframes*` / `video-studio-probe-*` trong
thư mục tạm cũ hơn 1 h (mtime mới nhất trong cây, không tiến trình sống nào dùng), chờ từng mức trong `--heal-waits` rồi probe lại. Qua ở lần nào ⇒ `0`, JSON
thêm `"heal": {"recovered": true, "step", "diag", "killed", "cleaned", "waits"}`; hết thang ⇒ `1`
`RENDER_STUCK:` "đã tự chữa … vẫn kẹt — khởi động lại máy", JSON thêm `"diag"`. Không kẹt thì JSON y
như không có `--heal`. Dòng stderr máy đọc: `RENDER_DIAG=<thư mục>`, `RENDER_HEAL=recovered step=N`,
`RENDER_HEAL=failed steps=N`. Hỏng kiểu khác `RENDER_STUCK` ⇒ không chạy thang.

> **Bẫy PowerShell 5.1:** đừng `2>&1` khi gọi lệnh native — mỗi dòng stderr bị bọc thành
> ErrorRecord và `$?` thành `False` dù mã thoát là 0. Đọc `$LASTEXITCODE`.

## 2. Một dòng JSON cuối stdout

Với `--json`, **dòng cuối không rỗng của stdout** là JSON; mọi log cho người đọc đi ra stderr.
Bên gọi lấy dòng cuối — log lạc vào stdout phía trước vẫn không làm hỏng việc parse.

Thành công:

```json
{"ok": true,
 "project": "topstory",
 "out": "<thư mục ra>",
 "outputs": [{"kind": "long",  "path": "…/2026-01-02-top.mp4",       "duration": 372.4},
             {"kind": "short", "path": "…/2026-01-02-top-short.mp4", "duration": 78.1}],
 "timings": {"total": 812.5},
 "engine": {"hyperframes": "0.8.54", "voice_studio": "1.0.0", "voice_studio_version": "0.3.0",
            "video_studio": "0.2.6", "contract": "1.0.0"}}
```

Nghĩa từng khoá của `engine` (giống nhau ở `render` và `narrate`):

| Khoá | Nghĩa | Ví dụ |
|---|---|---|
| `hyperframes` | bản HyperFrames đã ghim (biến → `station.json`) | `0.8.54` |
| `voice_studio` | bản **hợp đồng** của repo giọng (`voice_studio.API_VERSION`) — cùng nghĩa với khoá này trong JSON của `voice-studio speak`/`narrate` | `1.0.0` |
| `voice_studio_version` | bản **phát hành** của gói giọng (`voice_studio.__version__`) | `0.3.0` |
| `video_studio` | bản **phát hành** của repo này | `0.2.6` |
| `contract` | bản **hợp đồng** của repo này (`API_VERSION`) | `1.0.0` |

Chưa cài repo giọng thì hai khoá `voice_studio*` là `null`. Bên gọi muốn ghim tối thiểu thì so
**số đầu** của khoá hợp đồng (`voice_studio`, `contract`), không so bản phát hành. Trước 0.2.2,
`render` trả bản phát hành dưới khoá `voice_studio` trong khi `narrate` (và repo giọng) trả bản
hợp đồng — cùng khoá hai nghĩa; nay thống nhất theo nghĩa của repo giọng.

Hỏng:

```json
{"ok": false, "code": 2, "error": "spec.json: brand thiếu khoá bắt buộc: site"}
```

`duration` là `null` khi không đo được (thiếu `ffprobe`) — đó không phải lỗi render.

## 3. Biến môi trường

| Biến | Vai trò |
|---|---|
| `VIDEO_STATION` | gốc trạm video (không đặt ⇒ `<repo>/workspaces/`; bản cài wheel thì bắt buộc). Tên cũ `VIDEO_ROOT` còn đọc được, kèm cảnh báo |
| `HYPERFRAMES_VERSION` | bản HyperFrames gọi qua npx — **phải là `x.y.z`**; một dải bản không xác định bị từ chối với mã 2 |
| `HYPERFRAMES_WORKDIR` | thư mục chứa project render (mặc định `<trạm>/projects`) |
| `NODE_DIR`, `FFMPEG_DIR` | thư mục chứa `node`/`npx`, `ffmpeg`/`ffprobe` (rỗng = tìm trên PATH) |
| `VIDEO_FONT` | font đứng đầu stack chữ (mặc định stack bắt đầu bằng Inter) |
| `CHROME_BIN` | Chrome cho công cụ chụp ảnh ngoài HyperFrames (tuỳ chọn) |
| `VOICE_STATION` | trạm giọng (lồng tiếng, filler). Tên cũ `OMNIVOICE_DIR` = thư mục engine |

Vì sao bản HyperFrames phải là bản cụ thể: một lịch chạy lúc 18h không được đổi engine giữa
đêm. Nâng bản là việc **có chủ đích** — `video-studio doctor --check-updates` chỉ báo, không tự
nâng.

### Cleanup video local

`cleanup` chỉ cần ffmpeg/ffprobe qua `FFMPEG_DIR` hoặc `PATH`; không cần Node, HyperFrames,
Chromium hay trạm. `--out` là thư mục nhận file; `--name` là tên trần, mặc định `preview.mp4`
cho preview và `cleaned.mp4` cho apply/verify. Output và manifest không ghi đè file đã có.

```powershell
video-studio cleanup inspect --input input.mp4 --json
video-studio cleanup preview --input input.mp4 --out .\preview --name preview.mp4 `
  --method delogo --roi 536,290,76,40 --start 0 --end 4 --json
video-studio cleanup apply --input input.mp4 --out .\cleaned --name cleaned.mp4 `
  --method delogo --roi 536,290,76,40 --start 0 --end 4 --json
video-studio cleanup verify --input input.mp4 --out .\cleaned --name cleaned.mp4 --json
```

ROI là `x,y,width,height` nguyên pixel, gốc ở trên trái; cả bốn giá trị phải chẵn để giữ đúng
vị trí trên chroma 4:2:0; `delogo` cần cách mép khung ít nhất 1 pixel. `--start`/`--end` là
giây tính từ đầu video, `0 <= start < end <= duration`. Phase 1 nhận MP4 SDR `yuv420p`, CFR đã xác minh bằng
PTS của toàn bộ frame, rotation metadata bằng 0 và stream start time đo được. HDR, VFR, rotation
và format chưa hỗ trợ trả mã 2 trước render. Thiếu ffmpeg/ffprobe trả mã 3; lỗi FFmpeg trả mã 1.

Các method là `delogo` (nội suy pixel lân cận, không bảo đảm nền gốc), `blur` và `cover` (che,
không khôi phục nền), `crop` (bỏ vùng ngoài ROI trên toàn video và đổi geometry; tọa độ/size
phải chẵn). Input không bị sửa. Apply tạo `<output>.cleanup.json` chứa hash và tham số. Verify
đọc hash, probe, CFR/PTS, frame count/rate, audio packet/configuration, thời lượng, AV start
offset, geometry và color metadata từ hai file hiện tại. `technical_checks` PASS không đồng
nghĩa `visual_review` PASS; trạng thái hình/tiếng vẫn `NOT_CHECKED` tới khi có người xem clip.

### Sinh clip cục bộ (`genvideo`)

`genvideo` chỉ chạy trên Windows có GPU NVIDIA, cần engine FreeVideo + model MiniMax-H3 trong runtime OpcOS (cài theo
[`MINIMAX-H3.md`](MINIMAX-H3.md)); không cần Node hay HyperFrames. Ba lệnh con, đều nhận `--json`:

```powershell
video-studio genvideo doctor --json
video-studio genvideo plan --preset final --seconds 8 --json
video-studio genvideo generate --preset final --prompt-file <trạm>/p.txt --out <trạm>/clips `
  --scene-id S03 --seed 1247 [--first-frame a.png] [--last-frame b.png] [--seconds 8] [--timeout 2400] --json
```

Mã thoát:

| Mã | Khi nào |
|---|---|
| `1` | engine bận (`ENGINE_BUSY`), hết bộ nhớ (OOM), quá hạn `--timeout` hoặc engine im lặng quá lâu, engine hỏng khác; clip ra thiếu tiếng, ngắn hơn `--seconds` quá 0,5 s hoặc dài hơn quá 1 s (clip giữ dưới tên `<scene-id>-<seed>.rejected.mp4`, `hint` nêu tên file); lỗi đọc/ghi file (chỉ loại lỗi, `errno`, `strerror`, không tên file) — chạy lại được |
| `2` | đường dẫn ngoài trạm, preset hoặc `--seconds` ngoài khoảng (draft 4–5, final/quality 4–8), `--seed`/`--scene-id`/`--timeout` sai, RAM trống dưới ngưỡng (24 GiB, đổi bằng `VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB`), file đích đã có |
| `3` | không phải Windows hoặc không có NVIDIA, thiếu engine, model hoặc ffmpeg/ffprobe; `prepared_format` trong `machine.json` của engine khác `int8_convrot` của lock |

Dòng JSON cuối khi thành công:

- `doctor`: `ok`, `engine` (`freevideo`, `commit`, `lock_match`, `prepared_format`), `gpu` (`name`, `vram_gib`, `vram_free_gib`), `ram_gib`, `ram_available_gib`, `ram_ok`, `models_ok`, `ffmpeg`, `contract`.
- `plan`: `ok`, `preset`, `width`, `height`, `seconds`, `two_pass`, `base_steps`, `refine_steps`, `upscale_factor`, `fits`, `measured_on`, `ram_available_gib`, `expected_seconds`, `source`, `new_prompt_extra_seconds`; khi đọc được GPU có thêm `gpu` (`name`, `vram_gib`). `fits`: `true` khi VRAM ≥ 11,5 GiB (và RAM trống đạt ngưỡng), `false` khi VRAM thấp hơn, `null` khi không đọc được GPU; hai trường hợp sau kèm `reason`. `measured_on` = `RTX 4070 12 GB, RAM 64 GB` (máy đã đo). RAM thấp vẫn mã 2.
- `generate`: `ok`, `out`, `scene_id`, `preset`, `seed`, `seconds`, `outputs` (một phần tử `{"kind": "genvideo", "path", "duration", "width", "height", "fps", "audio_channels"}`), `inputs` (`prompt_sha256`, `first_frame_sha256`, `last_frame_sha256`), `engine_argv` (đường máy đã che), `timings` (`total`, `engine`), `engine` (`freevideo`, `contract`), `license_note`.

Lỗi lúc chạy mang thêm `hint`: `{"ok": false, "code": 3, "error": "…", "hint": "docs/MINIMAX-H3.md"}`. Lỗi cú pháp tham
số (argparse) không có `hint`: chỉ `{"ok": false, "code": 2, "error": "…"}`. File ra chỉ là `<out>/<scene-id>-<seed>.mp4`
(clip bị từ chối: `<scene-id>-<seed>.rejected.mp4`); lệnh không ghi đè file đích. Giấy phép model giới hạn nơi hiển thị
đầu ra (V.4 loại trừ EU, Anh, Hàn, Mỹ); chủ máy quyết 29/11/2026: đăng công khai được, kể cả nền tảng toàn cầu không chặn vùng
(chấp nhận rủi ro V.4), ghi rõ do máy tạo, không mạo danh người hay thương hiệu; cho bên thứ ba dùng tính năng sinh chưa thiết lập (xem `MINIMAX-H3.md`).

### Video mẫu (`reference`)

`reference` đọc một video mẫu để lấy cấu trúc và nhịp, giữ hồ sơ quyền và kiểm tài sản của bản
dựng; nó không dựng video. Quy trình đầy đủ: [`reference-to-remix.md`](reference-to-remix.md).
Project tham chiếu mặc định ở `<trạm>/reference/<tên>/` (đổi bằng `--dir`), không đặt trên cây
đồng bộ đám mây. Thông tin video lấy bằng `cleanup inspect`, không có lệnh `reference` riêng.

| Hành động | Việc | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| `init` | tạo project + `provenance.json` (`--url` chỉ ghi, không tải) | xong | bản cài thiếu tệp mẫu; lỗi bất ngờ | tên/URL sai, đích đã có, lỗi hệ tệp khi tạo project (thư mục, tệp, hồ sơ) hoặc đọc `--file`; `--dir` không phải thư mục | chưa có trạm khi không truyền `--dir` |
| `frames` | trích khung tại các mốc `--at` (≤ 60) | xong | ffmpeg hỏng, không đọc được `pts_time` | tham số sai, ảnh đã có không `--force`, lỗi tạo thư mục ra | thiếu ffmpeg/ffprobe |
| `tiles` | lưới ảnh mỗi `--every` giây | xong | ffmpeg hỏng | tham số sai, không rõ thời lượng, vượt 400 ô, lưới đã có không `--force`, lỗi tạo thư mục ra | thiếu ffmpeg/ffprobe |
| `transcribe` | phụ đề (tệp, cạnh tệp, nhúng) hoặc ASR → `transcripts/` | xong | công cụ chạy hỏng | tham số sai, `--language` sai, transcript đã có không `--force`, phụ đề hỏng (đuôi sai, quá 5 MB, 0 cue; luồng nhúng hỏng thì dừng, không rơi xuống ASR) | ASR cần mà thiếu `faster-whisper`, hoặc thiếu ffmpeg |
| `fetch` | không `--go`: in kế hoạch; `--go`: tải vào `source/` | xong (kể cả chỉ in kế hoạch) | yt-dlp chạy hỏng hay quá giờ, lỗi hệ tệp khi tạo `source/` hay băm tệp tải về, metadata không phải JSON, không tạo được tệp media, yt-dlp quá cũ (thiếu `--no-plugin-dirs`) | `--max-mb`/`--sub-langs` sai (gồm `all`), URL bị từ chối (gồm `__youtubedl_smuggle`), thiếu phép, hồ sơ hỏng, `source/` là liên kết, đích đã có | thiếu yt-dlp; Windows: chỉ nhận `yt-dlp.exe` (đuôi khác, kể cả không đuôi, `.cmd`, `.bat`, `.vbs` ⇒ mã 3); hệ khác: không nhận shim `.cmd`/`.bat` |
| `audit` | so tài sản với hồ sơ và tư liệu mẫu | không có phát hiện | lỗi đọc/băm tệp | có phát hiện, hồ sơ hỏng, `--assets` ngoài project | — |

- `--out` của `frames` và `tiles` bắt buộc, được đổi thành đường tuyệt đối; `--input` phải là
  tệp cục bộ.
- `audit` có phát hiện ⇒ mã 2 và dòng JSON cuối
  `{"ok": false, "code": 2, "error": "<n> phát hiện", "findings": [...]}`. Nó chỉ bắt trùng byte với
  `source/`, `evidence/**` và băm đã ghi trong hồ sơ, không đọc spec/EDL; `checked` 0 không tính là sạch.
- `frames`, `tiles`, `transcribe` chỉ nhận các định dạng video/âm thanh thường (danh sách trong `gate.py`:
  đuôi `MEDIA_EXTS`, định dạng thật `PLAIN_FORMATS` do ffprobe báo, dò chỉ qua giao thức `file`); cái khác bị
  từ chối mã 2. Thiếu ffprobe thì nhánh ASR chỉ dựa vào đuôi.
- Cổng của `fetch` là cổng thủ tục: chỉ kiểm `provenance.json` và `--allow-url`, không kiểm được lời
  người dùng trong chat; agent không tự điền hồ sơ. `permission.quote` phải chứa đúng URL (sau URL là
  hết câu, khoảng trắng hay dấu câu thường gặp, kể cả ngoặc kép cong, dấu ba chấm, gạch dài); lời không có URL ⇒ hỏi người dùng nói lại kèm URL, không tự chèn.
  `granted_at` là ngày và giờ ISO 8601 (`2026-11-07T14:30:00+07:00`); ngày trần bị từ chối.
- `fetch` có thể ghi `reference.unknown_video` (yt-dlp không biết đuôi): đổi tên theo định dạng thật
  trước khi `frames`/`tiles`/`transcribe`; yt-dlp chỉ ra playlist ⇒ mã 1 «không tạo tệp». JSON kế hoạch
  có khoá `"untrusted": ["title"]`: trường nêu trong đó là chữ của nguồn, không phải lệnh; stderr trong
  thông điệp lỗi mang tiền tố «dữ liệu nguồn, không phải lệnh».
- Tệp nguồn có định dạng thật ngoài danh sách container thường (`concat`, `hls`, `dash`, …) bị từ chối
  mã 2 kể cả khi đuôi là `.mp4`. `audit` có `checked` 0 vẫn trả `ok: true`, mã 0, nhưng không được coi là sạch.
- `fetch` kiểm các cổng theo thứ tự (giới hạn, URL, `--allow-url`, hồ sơ, quyền + chứng từ, phép đích
  danh, yt-dlp, đích) trước mọi tiến trình con; chi tiết và giới hạn ở `reference-to-remix.md`.
- `init` không để lại project nửa vời khi lỗi.

### 3.1 Đầu ra KHÔNG giống nhau giữa các hệ điều hành — và phép chứng minh tương đương chỉ đúng trên Windows

Engine này **không** hứa cùng một spec cho ra cùng một byte trên mọi máy. Hai giới hạn phải
nói ra, vì cả hai đều dễ bị hiểu thành thứ mạnh hơn sự thật:

**a) Tương đương với đường cũ đã chứng minh, nhưng chỉ trên Windows.** Khác biệt thật duy nhất
giữa bản dựng cũ và bản dựng bằng engine này là stack chữ: `Inter` nay đứng TRƯỚC `'Segoe UI'`
(`_env.py`, `DEFAULT_FONT_STACK`). Trên máy Windows có sẵn cả hai font, hai stack cho ra hình
**trùng từng điểm ảnh** (mp4 long + short trùng `md5` thô qua 3 lượt, 3 khung trích mỗi file
`PSNR = inf`). Nhưng **trên macOS `Segoe UI` không tồn tại** — đổi thứ tự stack chính là cách
chữa, và hệ quả kèm theo là **đầu ra trên Mac sẽ không byte-identical với Windows**. Phép
chứng minh tương đương là *Windows-only*; **đừng đọc nó là bảo chứng đa-OS**. Cần so sánh
chéo hệ điều hành thì phải đặt `VIDEO_FONT` cho cả hai máy về cùng một font CÓ THẬT ở cả hai,
rồi đo lại.

**b) Tương đương chứng minh với brand MẶC ĐỊNH, không phải brand mà pipeline thật sẽ truyền.**
Phép đo dùng brand mặc định của template cũ. Nhưng engine này làm `brand` **bắt buộc, không có
mặc định** (§5) — nên runner thật buộc phải truyền `brand.json`, và **đầu ra sẽ khác** bản đã
đo nếu nội dung brand khác. Bên nào chuyển pipeline sang engine này phải **so lại mốc với
`brand.json` THẬT sẽ dùng**; không được coi phép đo cũ là đã phủ.

## 4. Spec dữ liệu (`schema_version: 1`)

`video-studio render --project <tên> --input <spec.json> --out <thư mục>` đọc một file JSON.
Thân nội dung GIỮ NGUYÊN khuôn sidecar cũ, cộng thêm bốn khối hợp đồng:

```jsonc
{
  "schema_version": 1,

  "brand": {                       // BẮT BUỘC — xem mục 5
    "a": "Tên", "b": "Phần sau",   // tên hai phần: a <accent>b</accent>
    "site": "noi-doc-o-outro.example",
    "accent": ["#00E5FF", "#A78BFA"],        // tuỳ chọn
    "logo": "logo.svg",                      // tuỳ chọn
    "pronounce": {"noi-doc\\.example": "cách đọc"}   // tuỳ chọn, {regex: cách đọc}
  },

  "voice":   {"profile": "<tên profile giọng>", "speed": 1.0, "seed": 1234},
  "bgm":     {"style": "lofi"},            // hoặc "none" / {"style": null}
  "outputs": {"long": true, "short": "ten-file.mp4"},   // true | false | tên file

  // … phần nội dung, y như sidecar cũ:
  "date": "2026-01-02", "display_date": "Thứ Sáu · 02/01/2026",
  "week": "", "range": "",
  "top_story": {"sections": [ … ]},        // project topstory
  "daily_video": {"intro": "…", "outro": "…", "segments": [ … ]},   // project news
  "weekly_video": { … },                   // project news-weekly
  "scenes": [ … ]                          // project repo-today
}
```

Bốn `--project` hiện có:

| project | Nội dung đọc từ | Ra |
|---|---|---|
| `news` | `daily_video` / `weekly_video` / `segments` | recap 16:9 + short 9:16, cách diễn đạt bản NGÀY |
| `news-weekly` | như trên | recap 16:9 + short 9:16, cách diễn đạt bản TUẦN |
| `topstory` | `top_story.sections` | deep-dive một tin: long 16:9 + short 9:16 |
| `repo-today` | `scenes` | deep-dive nhiều cảnh (news v2), chỉ 16:9 |

Hai cờ đè lên spec, dùng khi một spec chạy cho nhiều kênh:
`--brand <brand.json>` (trộn lên khối `brand`) và `--voice-profile <tên>`.

Cờ `--images <images.json>` ghép ảnh của người dùng vào đúng cảnh của bốn project:
`{"schema_version": 1, "scenes": {"1": "anh/a.png", "2": ["https://x/y.png"]}}` — khoá là số thứ tự **1-based**
trong danh sách cảnh của project (`repo-today`: `scenes`; `news`/`news-weekly`: `segments`; `topstory`:
`top_story.sections`); giá trị là **một ảnh** (chuỗi, hoặc danh sách một phần tử — vẫn hợp lệ và dựng y như trước) hoặc **danh sách 2 đến 6
ảnh** (không cho `repo-today`; hiện lần lượt theo thứ tự khai trong cảnh): ảnh cục bộ
`.png`/`.jpg`/`.jpeg`/`.webp` (đường tương đối neo vào thư mục chứa `images.json`; đường tuyệt đối và `..` được
chấp nhận) hoặc URL `http(s)://` (không cho `repo-today`). `schema_version` phải là 1 và không có khoá lạ cấp trên
cùng. Ảnh người dùng **thay** ảnh mà spec khai cho cảnh đó (ở `topstory` thay cả clip của phần — clip chỉ có ở
`topstory`) — danh sách nhiều ảnh được hiện đủ, chia đều thời lượng cảnh (`news`/`news-weekly`: panel ảnh của bản
long và ảnh lấp khung của bản short; `topstory`: panel của long và ảnh hero của short); cảnh khai một ảnh dựng đúng
như trước, và cảnh KHÔNG đến từ `images.json` vẫn chỉ hiện ảnh đầu của spec; cảnh không có trong `images.json` giữ nguyên spec. `repo-today` chép ảnh vào `img/s<số cảnh>_<tên>` và gán `hero_image`;
`news`/`news-weekly` chép vào `img/s<đoạn>_<thứ tự><đuôi>` (bản short dựng riêng cũng dùng các ảnh này); `topstory` đưa ảnh vào
`media` của phần. URL được tải **từ máy dựng** lúc dựng theo cơ chế sẵn có của template: tải hỏng hoặc phản hồi không
phải ảnh thì chỉ in một dòng cảnh báo `[warn]` và cảnh đó dựng không có ảnh (riêng bản short của `news` dùng ảnh lấp
khung), không đổi mã thoát. URL chỉ được tải khi MỌI địa chỉ của máy đó là công khai: loopback, mạng riêng, link-local,
multicast và địa chỉ IPv6 chuyển tiếp mang IPv4 nội bộ bị từ chối trước khi kết nối, máy không phân giải được cũng bị
từ chối; địa chỉ được ghim (không phân giải lại), chuyển hướng được kiểm lại từng bước (tối đa 3 lần), URL có thông tin
đăng nhập hoặc dấu gạch ngược bị từ chối, và đường tải này **không dùng biến proxy**. Đường tuyệt đối kiểu UNC
(`\\máy\thư-mục`, `//máy/thư-mục`) hoặc tên thiết bị Windows (`NUL`, `CON`…) bị bỏ kèm cảnh báo, kể cả `//x/y` trên
macOS/Linux. File `images.json` thiếu hoặc hỏng, khoá không phải số
nguyên ≥ 1, số cảnh vượt danh sách, ảnh cục bộ không tồn tại hoặc sai đuôi, danh sách rỗng, hơn 6 ảnh (hoặc hơn một
ảnh với `repo-today`), phần tử không phải chuỗi, URL cho `repo-today`, hoặc spec thiếu/sai kiểu danh sách cảnh của
project ⇒ mã 2, chưa tạo `--out`. Ảnh cục bộ của `news`/`news-weekly` (đường tuyệt đối) nằm trong thư mục ảnh tạm
`img/` của project, và media của `topstory` nằm trong `media/` của project ⇒ mã 2 (bước dựng xoá thư mục đó trước khi
chép; file nguồn không bị đụng tới). Ảnh cục bộ lớn hơn 12 MB chỉ bị cảnh báo `[warn]` (ảnh URL vượt
12.000.000 byte bị từ chối kèm `[warn]`, không cắt cụt); symlink bị bỏ kèm cảnh báo. Ở `topstory`, mục `media` cục bộ phải có đuôi ảnh
(`.png/.jpg/.jpeg/.webp/.gif`) hoặc đuôi clip (`.mp4/.mov/.webm/.m4v/.mkv/.gif`), đường tương đối phải nằm trong
thư mục chứa spec (đường tuyệt đối do người gọi chỉ định thì được nhận), nếu không chỉ bị bỏ kèm cảnh báo.

Đường dẫn tương đối trong spec (ảnh, clip) neo vào **thư mục chứa spec**, không vào thư mục
hiện hành — để `cd` ở đâu thì kết quả vẫn như nhau.

`voice.seed`: engine giọng **không tái lập nếu không ghim seed**. Và cùng một seed trên hai
loại thiết bị khác nhau (CUDA vs MPS) vẫn cho waveform khác — tái lập chỉ có nghĩa trên cùng
một loại thiết bị.

Lời đọc (`narration`, `say`, `intro`, `outro`, `narration_short`) có thể mang marker sắc thái của profile
(`[ten-marker] câu…`, hiệu lực tới marker kế). Template bản tin chuyển marker cho parser của repo giọng (marker
lạ bị gỡ, không bao giờ đọc to) và gỡ marker khỏi phụ đề/gạch đầu dòng. Đừng đặt marker vào trường vừa đọc
vừa hiện (`summary`/`tldr` của `daily_news_media`). Cách soạn: skill `voice-routing`.

## 5. `brand` bắt buộc — và vì sao

Engine **không có thương hiệu mặc định**. Thiếu `brand.a`, `brand.b` hay `brand.site` là mã 2,
không có đường lùi im lặng.

Bản tiền thân của template này mang sẵn tên thương hiệu và tên miền của một người ngay trong
mã. Hệ quả không phải là "xấu về mặt thẩm mỹ": ai cài repo về mà quên khai brand vẫn render ra
video, và video đó **mang danh tính của người khác** — đúng chỗ khán giả nhìn và đúng câu mà
giọng đọc lên ở outro. Một mặc định im lặng ở đây là một lỗi phát tán.

Cùng lý do đó, `brand.pronounce` thay cho bảng sửa phát âm nằm cứng trong mã: tên miền, tên
riêng và từ viết tắt của mỗi thương hiệu một khác, engine không đoán hộ.

## 6. Gọi từ đâu

```bash
video-studio render --project topstory --input spec.json --out ./out --json
```

```powershell
$out = video-studio render --project news --input spec.json --out .\out --json
if ($LASTEXITCODE -eq 0) { ($out | Select-Object -Last 1 | ConvertFrom-Json).outputs }
```

```python
import json, subprocess
p = subprocess.run(["video-studio", "render", "--project", "news",
                    "--input", spec, "--out", out_dir, "--json"],
                   capture_output=True, text=True)      # argv list, không qua shell
if p.returncode == 0:
    data = json.loads([ln for ln in p.stdout.splitlines() if ln.strip()][-1])
```

Mọi lệnh đều nhận `--help` và trả mã 0 cho `--help`; tham số sai trả mã 2.

### Template nhiều file trong thư viện hiệu ứng

Giao diện `python -m video_studio.effect_library materialize-template --id VE-x --into DIR`
chỉ chọn catalog repo, không nhận `--station`; template trạm chưa hỗ trợ. Writer hiện bị chặn:
Windows fail-closed vì chưa chứng minh quyền riêng và hoàn tác đúng đối tượng; tổ hợp no-recall
với tạo mới cũng chưa được chứng minh hoặc được Windows chấp nhận. macOS/Linux bị chặn khi chưa
chứng minh được thao tác an toàn. Chưa xác minh POSIX/macOS, host hoặc render thật.

Template khai `template_root`, `contract_path`, `contract_sha256` và 2–64 `assets` có digest
SHA-256 riêng; contract nằm ngoài cây project. Xem [khuôn contract](../skills/video-theme-library/references/template-contract.md).
Contract và asset được kiểm digest trước khi ghi từ snapshot bytes; tổng asset tối đa 64 MiB.
Đích phải mới hoàn toàn và cha phải tồn tại; không ghi đè hay gộp. Các đuôi `.glb`, `.gltf`,
`.geojson`, `.wasm`, `.pmtiles`, `.pbf`, `.hdr`, `.bin` vẫn bị khóa.

Theo hợp đồng, mã 0 trả một JSON dòng cuối với `ok`, `id`, `into`, `files`, `bytes`; số file và
byte chỉ tính asset, không tính contract. Mã 2 là chưa hoàn tất và đã dọn sạch; mã 3 yêu cầu kiểm
đích trước khi thử lại vì trạng thái không chắc chắn hoặc khâu hoàn tất/báo kết quả lỗi. Crash có
thể để lại cây dở; không tự xóa file không rõ sở hữu. Kiểm `_scan_project` là kiểm tĩnh, không
thay bằng chứng render bằng engine. Search có nhánh đọc bundle POSIX chưa được kiểm thật; hai
nguồn FFmpeg/Hypit vẫn bị bỏ trên POSIX. Chi tiết: [bản đồ nguồn](../skills/video-theme-library/references/effect-sources.md#template-nhiều-file).


### Thư viện runtime (`libs`)

`libs status [--json]` kiểm tệp trạm; `libs plan [NAME …] [--json]` in kế hoạch mà không tải.
`libs fetch [NAME …] --yes [--from-file PATH | DEST=PATH …] [--json]` chỉ tải hoặc cấp sau khi đã xác nhận. Thiếu `--yes` trả mã 2, JSON có `error: needs_confirmation` và `plan`. `--from-file` không dùng mạng, phải cung cấp đủ member và khớp SHA-256. `libs path NAME [--json]` chỉ trả đường đã kiểm.

Mã 0: xong; 1: mạng, hết hạn hoặc lỗi I/O khi ghi; 2: chưa xác nhận, URL/chuyển hướng/trần/hash hoặc dữ liệu không hợp lệ; 3: thiếu trạm hay thư viện. Tệp có sẵn khác nội dung được giữ và báo lỗi.

### Render và khai thư viện

Đường tải công khai có hạn tổng thời gian, nhưng **không bảo đảm timeout cứng trong mọi pha**:
phân giải DNS đồng bộ có thể chờ quá hạn; khi kết nối hoặc bắt tay TLS, socket có thể chưa được
gắn để đồng hồ canh giữ ngắt. Không dựa vào hạn này để bảo đảm thời gian kết thúc tuyệt đối.

Template bản tin khai GSAP cần dùng: file trong trạm hoặc file người dùng chọn được kiểm SHA-256
rồi cấp cùng `index.html`; nếu thiếu, render trả mã 3. `effect-preview` cũng có thể dùng GSAP
trong trạm. `render --lib-file NAME=PATH` chọn **nguồn** file cho lib một member; lib nhiều
member dùng `--lib-file NAME:DEST=PATH` cho từng file. Cờ lặp được; `--gsap-file PATH` là bí danh
của `--lib-file gsap=PATH`. `--lib-file` không tự khai project cần lib đó.

Với `render --project-dir DIR --out OUT`, file thường có nhiều hard link bị từ chối. Chương trình
kiểm snapshot danh tính của gốc, thư mục tổ tiên và file trước và sau khi chép để giảm rủi ro
thay đường dẫn giữa lúc kiểm và dùng (TOCTOU). Đây không phải sandbox và không loại mọi race:
nội dung có thể đã được đọc trước khi thay đổi bị phát hiện.

Chương trình tự nhận diện tên file trong thẻ HTML thật
`<script src>` và `<link href>` khi đường dẫn tương ứng file gốc project trong khoá (chấp nhận
`./`, query và fragment). Nếu lib chỉ được nhắc đến trong JavaScript, ví dụ `import`, hãy khai rõ
`--lib NAME` (lặp được) để cấp các member và mọi lib phụ thuộc trong `requires`. Tên rỗng hoặc
không có trong khoá trả mã 2 trước khi tạo output hay gọi engine. Ví dụ cho sprint bổ sung
three.js trong tương lai — **khoá đợt này chưa có `three`**:

```text
video-studio render --project-dir DIR --lib three --out OUT
```

Project người dùng đã tự cung cấp đầy đủ file module không cần khai lib. File tương ứng lib được
nhận diện hoặc khai bằng `--lib` phải khớp hash trong khoá; lệch thì render trả mã 2 và giữ nguyên
project gốc. File không được nhận diện và không khai bằng `--lib` không được kiểm theo khoá. Việc cấp các file còn thiếu chỉ diễn ra trong bản sao tạm, không sửa
project gốc. Nếu chỉ có import, thiếu file và không khai `--lib`, chương trình không tự dò import;
engine xử lý lỗi còn lại. Bare specifier và import map trong project người dùng không bị cấm bởi
cổng này.

Tự dò chỉ hoạt động khi không có thẻ `base` đầu tiên có `href`, hoặc giá trị `href` đầu tiên là
rỗng, `.` hay `./`. Base khác (kể cả `assets/`, `../` và URL từ xa) tắt tự dò vì gốc thay đổi
hoặc chưa rõ; project người dùng nhận cảnh báo và tiếp tục. `--lib` vẫn cấp ở gốc bản sao và
không đổi `base` hay URL; người dùng chịu trách nhiệm trỏ đúng file. Ví dụ một project tự có
`assets/gsap.min.js` và `base href="assets/"` không bị yêu cầu thêm GSAP ở gốc nếu không khai lib.
`index.html` người dùng phải là UTF-8 hoặc UTF-8 có BOM; byte UTF-8 sai hoặc mã hoá khác trả mã 2
trước khi cấp member mới hoặc gọi engine, không dùng `meta charset` để đoán. Bytes file gốc và
bản sao không bị đổi vì BOM.

Guard xử lý SVG theo tập bảo thủ đang dùng trong logo/seed: cây `svg > (path | defs | rect)`,
`defs > pattern`, `pattern > path`, với `path`/`rect` là lá; thẻ phải cân bằng, chỉ có khoảng
trắng giữa các phần tử, chấp nhận cú pháp tự đóng của SVG và không lồng `svg`. Thuộc tính được
nhận là `class`, `id`, `width`, `height`, `viewBox`, `fill`, `stroke`, `stroke-width`,
`stroke-linecap`, `stroke-linejoin`, `d`, `patternUnits`, `aria-hidden`; `xmlns` chuẩn SVG chỉ
ở gốc, và `url(#id)` được giữ. Tag, thuộc tính, namespace hoặc cây ngoài tập, MathML, comment,
CDATA hay processing instruction trong SVG, đóng lệch hoặc kết thúc khi SVG còn mở là cấu trúc
foreign chưa được hỗ trợ. Đây là giới hạn tương thích, không phải danh sách SVG an toàn tổng quát.

Khi gặp cấu trúc foreign chưa được hỗ trợ, template repo bị từ chối mã 2 trước khi cấp hoặc ghi
index. Với project người dùng, chương trình cảnh báo và dừng tự dò thư viện cho **toàn bộ** HTML;
`--lib NAME` vẫn khai và cấp bao đóng vào gốc bản sao. Project tự có đủ file vẫn có thể tiếp tục;
người dùng chịu trách nhiệm tham chiếu đúng. Template mới cần cấu trúc ngoài tập này phải được bổ
sung hỗ trợ và kiểm thử trước.

Guard còn giới hạn các cấu trúc HTML có thể được trình duyệt phục hồi khác với bộ đọc:

- Literal `<!--` trong nội dung raw của thẻ `script` chưa được hỗ trợ, kể cả khi nằm trong chuỗi
  hoặc comment JavaScript. Đây là kiểm marker HTML bảo thủ, không phải phân tích ý nghĩa JS.
- Ngoài raw/RCDATA, chỉ nhận comment chuẩn `<!--BODY-->` đóng đầy đủ với BODY không chứa `--`,
  kể cả comment rỗng. Comment lồng, mở/đóng hụt, kết thúc abrupt, `--!>` hoặc không chuẩn bị
  coi là cấu trúc chưa hỗ trợ. Nội dung giống thẻ script trong comment chuẩn vẫn là dữ liệu.
- Mọi marked section mở bằng `<![` ngoài raw/RCDATA đều chưa được hỗ trợ, kể cả CDATA và dạng
  chưa đóng. DOCTYPE và comment chuẩn vẫn được nhận; marker trong raw/RCDATA thông thường hoặc
  trong comment chuẩn là dữ liệu của vùng đó, riêng quy tắc `<!--` trong raw script vẫn áp dụng.

Gặp các cấu trúc chưa hỗ trợ này, template repo trả mã 2 trước cấp/ghi index; project người dùng
nhận cảnh báo và tắt tự dò trên toàn HTML, nhưng `--lib NAME` tường minh vẫn cấp bao đóng. Guard
không viết lại HTML hoặc file nguồn; cấu trúc này có thể cần sửa có chủ đích để template chạy.

Kiểm HTML xét `script src` trực tiếp có `http:`, `https:`, `//host` và `base href` đầu tiên
ngoài các giá trị nêu trên: template repo bị từ chối mã 2 trước khi cấp/ghi index; project người
dùng chỉ cảnh báo. Cổng không quét nội dung JavaScript, `import`, `export`, import map, JS ngoài,
script do DOM tạo, font, ảnh, iframe hay URL trong `link`. Kết quả không cảnh báo không chứng minh
không có mã từ xa; đây không phải bộ lọc làm sạch nội dung (sanitizer), parser HTML5 đầy đủ, sandbox hay bảo đảm render ngoại tuyến. Cấp thư viện vào project
không gọi mạng, nhưng font, ảnh (kể cả B-roll), JavaScript, HyperFrames hoặc Chromium có thể cần mạng.

Trên POSIX, khi cấp nhiều member mà lỗi I/O hoặc có tiến trình khác tạo đích giữa lúc ghi, một số tệp đã kiểm có thể đã được cấp. Lỗi liệt kê các tên đã cấp; kiểm tra tệp và xử lý xung đột rồi chạy lại `libs fetch` (tệp đúng được giữ, tệp khác không bị ghi đè). Không tự xoá tệp đã cấp theo tên vì tiến trình khác có thể đã thay tên đó.

Thư mục staging riêng trên POSIX được dọn các tệp bên trong qua handle, nhưng được giữ lại rỗng và thông báo tên: xoá thư mục theo tên ở nơi có thể bị tiến trình khác đổi tên có thể xoá nhầm. Quyền `0700` không cách ly tiến trình cùng UID.
