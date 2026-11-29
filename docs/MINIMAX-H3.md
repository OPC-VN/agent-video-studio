# MiniMax-H3 (FreeVideo) sinh clip cục bộ trên Windows (thử nghiệm)

Sinh cảnh minh hoạ 4–8 giây từ chữ, hoặc từ chữ + ảnh khung đầu/cuối, bằng model MiniMax-H3 chạy qua engine FreeVideo ngay trên GPU NVIDIA của máy. Clip ra có hình 24 fps và âm thanh stereo do model tạo.

> **Trạng thái:** chạy qua `video-studio genvideo` (`doctor`, `plan`, `generate`). Engine và model nằm ngoài Git, ở runtime OpcOS; chưa có receipt `opcos-runtime`, cài theo các bước dưới. **Đầu ra được dùng và đăng công khai, kể cả nền tảng toàn cầu không chặn vùng, ghi rõ do máy tạo** (chủ máy quyết 29/11/2026, chấp nhận rủi ro điều V.4; xem mục "Nguồn và quyền sử dụng"). Ngày 29/11/2026, mã tại `95b58ea`, hai lượt thật qua chính lệnh `genvideo generate`, preset `final`: chữ → video 8 s (mã 0, 554,6 s gồm ~75 s mã hoá prompt mới; 1344×768, 24 fps, 2 kênh, 8,000 s) và ảnh → video 5 s với `--first-frame` (mã 0, 311,3 s; 1344×768, 24 fps, 2 kênh, 5,175 s); không kết nối mạng ra ngoài (chu kỳ lấy mẫu đặt 5 s, thực đạt ~12–13 s/mẫu), không ghi ngoài thư mục engine. Lượt thứ ba, cũng ngày 29/11/2026: `--preset draft --seconds 5 --first-frame --last-frame` (task fl2va; JSON `ok: true` — mã 0 suy ra, vì vỏ chạy không thu được mã thoát; 252 s, engine 245,8 s; 960×544, 24 fps, 2 kênh, 5,175 s; khung đầu và cuối khớp ảnh vào; không kết nối mạng ra ngoài; thư mục tạm đã dọn). Lượt thứ tư, 29/11/2026, mã tại `4dff183`: `--preset quality --seconds 8` (mã 0, 434,7 s; 1344×768, 24 fps, 2 kênh, 8,000 s; không kết nối mạng ra ngoài, 73 mẫu, thực đạt ~6 s/mẫu; prompt trùng ví dụ trong skill nên có thể đã có sẵn kết quả mã hoá chữ — chưa xác minh). Cả ba preset đã chạy thật qua lệnh.

## Khi nào dùng engine nào

| Việc | Dùng | Ghi chú |
|---|---|---|
| Cảnh minh hoạ sinh bằng AI từ chữ/ảnh: b-roll, cảnh mở, cảnh chuyển, ảnh tĩnh → chuyển động | `video-studio genvideo` (tài liệu này) | 4–8 s mỗi clip, khoảng 8–9,5 phút mỗi clip `final` (prompt mới cộng ~75 s) trên máy 12 GB VRAM |
| Mặt người thật nói theo WAV | `video-studio avatar` ([LatentSync](LATENTSYNC.md), [MuseTalk](MUSETALK.md)), skill `avatar-create` | `genvideo` **không** dựng mặt người thật; model cấm mạo danh khi chưa có đồng ý |
| Bản tin, đồ hoạ chữ/số, bố cục chính xác | `render` (HyperFrames) | tất định, nhanh, không cần GPU lớn |
| Cắt, ghép, chỉnh footage quay thật | `edit` (skill `video-edit`) | |

`genvideo` sinh footage; bàn giao file cho `edit` hoặc một composition HyperFrames như footage thường.

## Bố trí

Gọi `<E>` = `<OPCOS_RUNTIME>/engines/agent-video-studio/freevideo-h3`.

| Nơi | Thành phần |
|---|---|
| Repo Agent Video Studio | Tài liệu này, `video_studio/genvideo/` (lệnh), `video_studio/locks/freevideo-h3.json` (lock: SHA, cờ cài, biến môi trường, revision 5 repo model) |
| `<E>/src` | Mã FreeVideo ghim commit `a26e1ecf003702e6b098a9cc21b1cdd3d428ef9b` (tag v0.6.15), bỏ `docs/` và `.github/` |
| `<E>/home` | Phần FreeVideo tự quản: uv + CPython, môi trường Python (torch 2.13.0+cu130, SageAttention), `models/`, `prepared/`, cache nhân GPU |
| `<E>/profile`, `<E>/tmp` | Hồ sơ người dùng giả và thư mục tạm của engine (chặn ghi lạc ra ngoài engine) |
| Trạm video đã chọn | Prompt, ảnh đầu/cuối, clip ra |

Không có file FreeVideo nào nằm ngoài `<E>` (đã so ảnh chụp trước/sau khi cài).

## Cài engine

Cần Windows x86-64, GPU NVIDIA ≥ 12 GB VRAM (đo trên 12 GB), driver hỗ trợ CUDA 13.0, RAM trống ≥ 24 GiB lúc chạy, FFmpeg/ffprobe, Git. Chạy PowerShell bằng tài khoản thường, từ gốc checkout. **Cần người gật trước:** bước 1 và 3 (lấy và chạy mã upstream), bước 4 (tải model kèm chấp nhận giấy phép).

Dung lượng đo: tải **~50,5 GB** model (50 473 546 395 byte, 401 file, đối chiếu sha256) cộng gói Python; `setup --plan` báo đỉnh đĩa cần **~93,4 GB** (gồm 40 GiB dự phòng cache môi trường); sau cài thư mục engine chiếm **~60,6 GB**. Lần cài đã chạy mất 25 phút 13 giây.

1. **Lấy mã đúng SHA** theo luồng `adopt-repo` (quét bảo mật trước, chưa chạy mã upstream), rồi đưa vào `<E>/src`. `$E` là thư mục engine, `$SRC` là mã nguồn trong đó:

   ```powershell
   $RT = if ($env:OPCOS_RUNTIME) { $env:OPCOS_RUNTIME } elseif ($env:OPCOS_ROOT) { Join-Path $env:OPCOS_ROOT 'runtime' }
   if ($RT) {
     $E   = Join-Path $RT 'engines/agent-video-studio/freevideo-h3'
     $SRC = Join-Path $E 'src'
     $SHA = 'a26e1ecf003702e6b098a9cc21b1cdd3d428ef9b'
     New-Item -ItemType Directory -Force $E, (Join-Path $E 'home'), (Join-Path $E 'tmp'), `
       (Join-Path $E 'profile/AppData/Local'), (Join-Path $E 'profile/AppData/Roaming') | Out-Null
     git -c core.hooksPath=NUL clone --no-checkout --filter=blob:none https://github.com/FlashML-org/FreeVideo.git $SRC
     git -C $SRC config core.hooksPath NUL
     git -C $SRC sparse-checkout set --no-cone '/*' '!/docs/' '!/.github/'
     git -C $SRC checkout --detach $SHA
   } else { Write-Warning 'Đặt OPCOS_RUNTIME hoặc OPCOS_ROOT rồi chạy lại.' }
   ```

   Gốc runtime theo hai bước đầu của luật mà lệnh `genvideo` dùng: `OPCOS_RUNTIME`, nếu trống thì `OPCOS_ROOT/runtime` (lệnh còn một bước lùi nữa, `~/OpcOS/runtime` khi có `~/OpcOS/paths.json`; khối này không dùng bước đó); cả hai trống thì khối không clone gì. Khối `if` không mở phạm vi mới nên `$E`, `$SRC` còn dùng được ở các bước sau.

   Kiểm `git -C $SRC rev-parse HEAD` đúng `$SHA` và `git -C $SRC status --porcelain` rỗng.

2. **Tạo môi trường lọc** `<E>/env.ps1`. Mọi cache và hồ sơ trỏ vào `<E>`, token bị bỏ, `FREEVIDEO_CURL` tránh bẫy hai `curl.exe` (PATH của máy có thể có cả bản của Git lẫn bản của Windows; bộ cài PowerShell của FreeVideo nhận về một mảng và vỡ). Danh sách biến khớp `locks/freevideo-h3.json`, khoá `setup.env_required`/`env_removed`:

   ```powershell
   @'
   $E = $PSScriptRoot
   $FVH = Join-Path $E 'home'; $PRF = Join-Path $E 'profile'; $TMPD = Join-Path $E 'tmp'
   foreach ($n in 'GH_TOKEN','GITHUB_TOKEN','HF_TOKEN','HUGGING_FACE_HUB_TOKEN','HF_TOKEN_PATH','HF_ENDPOINT') {
       Remove-Item "Env:$n" -ErrorAction SilentlyContinue
   }
   $env:FREEVIDEO_HOME = $FVH
   $env:FREEVIDEO_AGENT = '0'
   $env:FREEVIDEO_RUNTIME_ALIAS = '0'
   $env:FREEVIDEO_FORCE_BOOTSTRAP = '1'
   $env:FREEVIDEO_CURL = Join-Path $env:SystemRoot 'System32/curl.exe'
   $env:HOME = $PRF; $env:USERPROFILE = $PRF
   $env:LOCALAPPDATA = Join-Path $PRF 'AppData/Local'; $env:APPDATA = Join-Path $PRF 'AppData/Roaming'
   $env:TEMP = $TMPD; $env:TMP = $TMPD
   $env:UV_CACHE_DIR = Join-Path $FVH 'downloads/uv-cache'
   $env:UV_PYTHON_CACHE_DIR = Join-Path $FVH 'downloads/uv-python-cache'
   $env:PIP_CACHE_DIR = Join-Path $FVH 'downloads/pip-cache'
   $env:TORCH_HOME = Join-Path $FVH 'torch-home'
   $env:XDG_CACHE_HOME = Join-Path $FVH 'xdg-cache'
   $env:HF_HOME = Join-Path $FVH 'downloads/huggingface'
   $env:TRITON_CACHE_DIR = Join-Path $FVH 'kernel-cache/triton'
   $env:TORCHINDUCTOR_CACHE_DIR = Join-Path $FVH 'kernel-cache/inductor'
   $env:CUDA_CACHE_PATH = Join-Path $FVH 'kernel-cache/cuda'
   '@ | Set-Content (Join-Path $E 'env.ps1') -Encoding utf8
   ```

   `TEMP`/`TMP` phải ngắn (≤ 80 ký tự), nếu không bước git của FreeVideo dời nháp ra ngoài engine. **Phải nạp file này (`. (Join-Path $E 'env.ps1')`) trong cùng phiên PowerShell trước bước 3 và bước 4**; chạy bộ cài mà chưa nạp thì nó dùng hồ sơ và token thật của người dùng. Lúc render, lệnh `genvideo` tự đặt môi trường của nó (thêm `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`).

3. **Xem kế hoạch trước khi tải** (tải và chạy uv + Python có ghim SHA, chưa tải model):

   ```powershell
   try { $ErrorActionPreference = 'Stop'; . (Join-Path $E 'env.ps1') }
   catch { Write-Warning "Nạp env.ps1 lỗi: $_" }
   finally { $ErrorActionPreference = 'Continue' }
   if ($env:USERPROFILE -eq (Join-Path $E 'profile') -and
       $env:CUDA_CACHE_PATH -eq (Join-Path (Join-Path $E 'home') 'kernel-cache/cuda')) {
     $common = @('setup','--network','official','--prepared-format','int8','--storage','compact','--no-sampling-caches','--no-launch','--plan')
     $null | & (Join-Path $SRC 'freevideo.cmd') @common --json
   } else { Write-Warning 'env.ps1 chưa nạp đúng — không chạy bộ cài.' }
   ```

   Mở phiên PowerShell mới cho bước 3–4 thì đặt lại biến trước, không chạy lại cả khối bước 1 (nó clone lại): chạy riêng dòng `$RT = …` của bước 1, rồi `$E = Join-Path $RT 'engines/agent-video-studio/freevideo-h3'` và `$SRC = Join-Path $E 'src'`. Dán vào console thì PowerShell chạy từng câu lệnh, nên lời gọi bộ cài nằm trong `if`: chỉ chạy khi `env.ps1` đã đặt tới biến cuối (`CUDA_CACHE_PATH`) và hồ sơ đã trỏ vào `<E>`. `Stop` chỉ bật quanh lúc nạp: trên PowerShell 5.1, dòng stderr của lệnh native thành lỗi khi `Stop` đang bật.

   Phải thấy: `network.mode` = `official`, `sampling_caches` = false, `model_download_bytes` = 50 473 546 395, 401/401 file có sha256. `--no-sampling-caches` là bắt buộc: mặc định bật thì tải thêm ~54 GB.

4. **Cài thật** (tải model, kéo dài ~25 phút; chạy tách nền). Chấp nhận giấy phép là việc của chủ máy, không phải của agent. Tạo `<E>/install.ps1` nạp `env.ps1` rồi chạy đủ cờ, sau đó khởi động tách nền:

   ```powershell
   @'
   $E = $PSScriptRoot
   $status = Join-Path $E 'install.status'
   try { $ErrorActionPreference = 'Stop'; . (Join-Path $E 'env.ps1') }
   catch { 'exit: env' | Set-Content $status -Encoding utf8; exit 1 }
   $ErrorActionPreference = 'Continue'
   if ($env:USERPROFILE -ne (Join-Path $E 'profile') -or
       $env:CUDA_CACHE_PATH -ne (Join-Path (Join-Path $E 'home') 'kernel-cache/cuda')) {
     'exit: env' | Set-Content $status -Encoding utf8; exit 1
   }
   $SRC = Join-Path $E 'src'
   $args5 = @('setup','--network','official','--prepared-format','int8','--storage','compact',
              '--no-sampling-caches','--no-launch','--accept-model-license','--yes','--plain')
   $null | & (Join-Path $SRC 'freevideo.cmd') @args5 *> (Join-Path $E 'install.log')
   "exit: $LASTEXITCODE" | Set-Content $status -Encoding utf8
   '@ | Set-Content (Join-Path $E 'install.ps1') -Encoding utf8
   Start-Process powershell.exe -WindowStyle Hidden -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File',('"{0}"' -f (Join-Path $E 'install.ps1'))
   ```

   Xong khi `install.status` ghi `exit: 0`; log ở `install.log`. `exit: env` nghĩa là nạp `env.ps1` lỗi hoặc thiếu biến: bộ cài chưa chạy, sửa `env.ps1` (bước 2) rồi chạy lại. Đường `install.ps1` được bọc ngoặc kép để thư mục có dấu cách vẫn chạy đúng. `tests/test_minimax_install_dryrun.py` chạy giả đúng hai script này (bộ cài giả, thư mục có dấu cách).

5. **Kiểm** trong một phiên PowerShell mới (phiên của bước 3 đã mang `HOME`/`USERPROFILE` của engine): `video-studio genvideo doctor` (xem mục dưới) và chạy `doctor --probe --require-paths` của engine nếu cần; torch phải báo CUDA khả dụng.

Engine không tự cập nhật: lối `managed` mà studio gọi không nạp mã cập nhật của launcher; `genvideo doctor` so SHA đang có với lock (`lock_match`). Khi render, engine chạy ngoại tuyến (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`).

## Chạy

Đầu vào: prompt là file văn bản UTF-8 ≤ 64 KiB; ảnh khung đầu/cuối png/jpg/jpeg/webp. Mọi đường dẫn (`--prompt-file`, ảnh, `--out`) phải nằm trong trạm video. Lệnh chép vào thư mục tạm của engine rồi dọn khi xong.

```powershell
$P = '<thư mục project trong trạm>'
python -m video_studio genvideo doctor --json
python -m video_studio genvideo plan --preset final --seconds 8 --json
python -m video_studio genvideo generate --preset draft --prompt-file "$P/S03.prompt.txt" `
  --first-frame "$P/S03-first.png" --seconds 5 --seed 1247 --scene-id S03 --out "$P/genvideo/draft" --json
python -m video_studio genvideo generate --preset final --prompt-file "$P/S03.prompt.txt" `
  --first-frame "$P/S03-first.png" --seconds 8 --seed 1247 --scene-id S03 --out "$P/genvideo" --json
```

- `--preset draft|final|quality` (mặc định `final`), `--seconds` nguyên trong khoảng của preset (mặc định là mức tối đa), `--seed` (mặc định 1247), `--scene-id` (mặc định `clip`), `--timeout` giây 60–14400 (mặc định 2400), `--first-frame`, `--last-frame`. Cả ba preset đã chạy thật qua lệnh (`quality`: 434,7 s cho 8 s, ngày 29/11/2026).
- File ra chỉ có một: `<out>/<scene-id>-<seed>.mp4` (clip bị lệnh từ chối nằm dưới tên `<scene-id>-<seed>.rejected.mp4`, xem bảng mã thoát). File đích đã có thì lệnh dừng mã 2; đổi `--scene-id` hoặc `--seed`.

### Ba preset

Đo ngày 28–29/11/2026 trên RTX 4070 12 GB, RAM 64 GB; ứng dụng khác chiếm sẵn 2,9–5,5 GB VRAM. Mọi preset chạy hai lượt (8 bước + tinh chỉnh 3 bước), `--attention auto`.

| Preset | Kích thước | Độ dài | Thời gian đo | Ghi chú |
|---|---|---|---|---|
| `draft` | 960×544 | 4–5 s | 441 s lần đầu (nguội); ấm: 353 s prompt mới, 278 s cùng prompt | xem bố cục, chuyển động, tiếng |
| `final` (mặc định) | 1344×768 | 4–8 s | **479 s** cho 8 s | bản dùng thật |
| `quality` | 1344×768, `--upscale-factor 1.5` | 4–8 s | 541 s cho 8 s (engine trực tiếp); qua lệnh 434,7 s (29/11, prompt có thể đã mã hoá sẵn) | chậm hơn `final` 13 % khi đo cùng điều kiện; chênh lệch hình chưa so kỹ bằng mắt |

- Ảnh đầu → video 1344×768 5 s đo 453 s; giữ đúng khung đầu.
- Prompt mới cộng khoảng 1–1,25 phút mã hoá chữ (bộ mã hoá 32B); cùng prompt chạy lại thì dùng lại kết quả mã hoá. `plan` trả số này ở `new_prompt_extra_seconds`.
- VRAM đỉnh 11,0–11,8 GB: máy 12 GB chạy sát trần, nên đóng ứng dụng dùng GPU.
- **Chưa đo, lệnh từ chối:** clip 9–15 s, mức High/Max (không cài bảng lấy mẫu), quy trình preview → refine của engine.

### Quy trình nháp → bản thật

1. `genvideo doctor` (`ram_ok` phải `true`), rồi `genvideo plan --preset final`.
2. `generate --preset draft --out <project>/genvideo/draft`: xem bố cục, chuyển động, tiếng; sửa prompt thì **đổi `--seed`** cho lượt nháp kế (file nháp cùng tên đã có thì lệnh dừng mã 2).
3. Đạt thì `generate --preset final --out <project>/genvideo` cùng prompt, dùng seed của nháp đạt. Đây là lượt sinh mới ở 1344×768, bố cục có thể khác bản nháp đôi chút.
4. Nghiệm thu (mục dưới), rồi bàn giao cho `video-edit` hoặc HyperFrames.

### Tránh hết bộ nhớ (OOM)

- **Một job mỗi lần.** Không chạy song song LatentSync, MuseTalk hay HyperFrames render. Engine có khoá riêng; gặp `ENGINE_BUSY` (mã 1) thì đợi job kia xong rồi chạy lại.
- **Ngưỡng RAM:** lệnh từ chối chạy (mã 2) khi RAM trống dưới **24 GiB**. Đổi ngưỡng bằng biến `VIDEO_STUDIO_GENVIDEO_MIN_FREE_RAM_GIB` (số GiB dương). Lần đo đầu đẩy RAM trống xuống 58 MiB (Windows dùng tệp hoán đổi), không lỗi nhưng sát giới hạn; đóng trình duyệt, Docker, máy ảo trước job.
- Đóng ứng dụng chiếm GPU (trình duyệt tăng tốc phần cứng, OBS, game). GPU dùng chung làm chậm rõ rệt.
- Hết bộ nhớ vẫn xảy ra thì lệnh trả mã 1 kèm `hint`: thử `--preset draft` hoặc đóng ứng dụng nặng.
- Giữ model trên SSD; không đổi cấu hình bộ nhớ ảo của máy.

## Mã thoát và JSON

| Mã | Khi nào | Làm gì |
|---|---|---|
| `0` | xong | đọc dòng JSON cuối |
| `1` | engine bận (`ENGINE_BUSY`), hết bộ nhớ (OOM), quá hạn tổng `--timeout` hoặc engine im lặng quá lâu, engine hỏng khác; clip ra thiếu tiếng, ngắn hơn `--seconds` quá 0,5 s hoặc dài hơn quá 1 s (clip giữ lại dưới tên `<scene-id>-<seed>.rejected.mp4`); lỗi đọc/ghi file (thông điệp không kèm tên file) | chạy lại được, sau khi xử lý nguyên nhân trong `hint`; clip bị từ chối thì xem file `.rejected.mp4` và đổi `--seed` |
| `2` | gọi sai: ngoài trạm, preset hoặc `--seconds` sai, `--timeout`/`--seed`/`--scene-id` sai, RAM trống dưới ngưỡng, file đích đã có | sửa rồi chạy lại, đừng thử lại nguyên lệnh |
| `3` | không phải Windows hoặc không có NVIDIA, thiếu engine, model, ffmpeg/ffprobe; `prepared_format` của engine khác bản ghim | cài tiếp theo tài liệu này; lệch định dạng xem mục dưới |

### Lệch prepared_format

`genvideo doctor` và `generate` dừng mã 3 khi `<E>/home/machine.json` ghi `prepared_format` khác `int8_convrot` (giá trị ghim trong lock; bộ cài ghi giá trị này khi chạy với `--prepared-format int8`). Engine đó được chuẩn bị bằng cờ khác: chạy lại bước 3–4 với đúng cờ ở trên. Không sửa tay `machine.json`.

Với `--json`, dòng cuối stdout là một object. Lỗi lúc chạy có dạng `{"ok": false, "code": N, "error": "…", "hint": "…"}`; lỗi cú pháp tham số (argparse) chỉ có `ok`, `code`, `error`; `hint` mặc định là `docs/MINIMAX-H3.md` (thiếu cài), `video-studio genvideo --help` (gọi sai) hoặc `video-studio genvideo doctor` (engine hỏng). Chi tiết khoá JSON: [`CONTRACT.md`](CONTRACT.md), mục `genvideo`.

## Nghiệm thu

1. `ffprobe` trên file ra: 24 fps, **2 kênh** âm thanh, thời lượng đúng `--seconds` (clip 5 s đo ra 5,175 s do làm tròn khung), kích thước đúng preset. Lệnh đã tự đo, ghi vào `outputs[0]` và từ chối clip không có tiếng hoặc lệch độ dài (giữ dưới tên `.rejected.mp4`), nhưng người nghiệm thu vẫn nên tự chạy lại một lần.
2. Xem khung đầu và khung cuối; có ảnh đầu/cuối thì so với ảnh đầu vào. Xem ở tốc độ thật tìm vỡ hình, nhấp nháy.
3. Nghe hết clip. Âm thanh là âm nền do model tạo; thoại tiếng Việt do model sinh **chưa đo chất lượng**, lời đọc thật đi qua `voice-routing`.
4. Ghi lại mã cảnh, SHA prompt, seed, preset, file (JSON kết quả đã có `inputs.prompt_sha256`).

## Nguồn và quyền sử dụng

Đây là tóm tắt kỹ thuật, không phải tư vấn pháp lý. Đọc nguyên văn giấy phép trước khi đăng hay giao cho người khác.

- **FreeVideo:** mã [FlashML-org/FreeVideo](https://github.com/FlashML-org/FreeVideo) theo Apache-2.0, ghim commit `a26e1ecf`. Lock: `video_studio/locks/freevideo-h3.json`.
- **Model MiniMax H3** (5 repo Hugging Face, revision ghim trong lock) theo **MiniMax H3 Community License**:
  - Lãnh thổ áp dụng: toàn cầu **trừ EU, Anh, Hàn Quốc, Mỹ**. V.4: không dùng, phân phối hay **hiển thị** đầu ra ngoài lãnh thổ áp dụng; đăng lên nền tảng xem được toàn cầu có thể chạm điều này.
  - Phụ lục A mục 12: nội dung đăng công khai phải ghi rõ, dễ thấy là **do máy tạo**. Mục 13: không mạo danh người khác khi chưa có đồng ý (mặt người thật vẫn đi `avatar-create`).
  - V.3: không dùng clip sinh ra để huấn luyện model AI khác.
  - IV.2: sản phẩm hoặc dịch vụ thương mại dùng H3 phải hiển thị "MiniMax H3" trên giao diện. IV.1: doanh thu năm trên 20 triệu USD cần xin phép riêng.
- Bộ mã hoá chữ và upscaler là bản cộng đồng, license của từng repo kiểm riêng.
- **Đầu ra được dùng và đăng công khai** theo `MiniMax H3 Community License` (chủ máy quyết ngày 29/11/2026), kể cả trên nền tảng xem được toàn cầu, không chặn vùng — chủ máy chấp nhận rủi ro điều V.4 (giấy phép loại trừ EU, Anh, Hàn Quốc, Mỹ): ghi rõ, dễ thấy là **do máy tạo**; không mạo danh người hay thương hiệu. Cho bên thứ ba dùng tính năng sinh (V.2/V.5) chưa thiết lập. Kết quả `generate` mang dòng `license_note` nhắc điều này.
  - V.2/V.5: cho bên thứ ba (ví dụ học viên) dùng tính năng sinh phải có điều khoản ràng buộc và biện pháp chặn lạm dụng; đợt này không làm.
- Model, prompt, ảnh và clip giữ ngoài Git.

## Gỡ

Xoá thư mục `<E>` (`<OPCOS_RUNTIME>/engines/agent-video-studio/freevideo-h3`), khoảng 60,6 GB. Đây là xoá đệ quy nên cần chủ máy gật; không có file nào của FreeVideo nằm ngoài thư mục đó và không ảnh hưởng LatentSync hay MuseTalk. Clip đã sinh nằm trong trạm, xoá riêng nếu muốn.
