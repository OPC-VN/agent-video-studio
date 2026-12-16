# Hướng dẫn dùng agent-video-studio

*[English](GUIDE.md)*

Repo này dựng video cho agent: từ một file spec JSON ra video bản tin 16:9 và short 9:16 bằng
HyperFrames, có lồng tiếng qua repo giọng `agent-voice-studio`. Chạy trên Windows và macOS; bộ
khung (lệnh, trạm, test) đã kiểm trên cả hai; render thật có số đo bài mẫu trên Windows và trên Mac,
đều trước thay đổi GSAP cục bộ — chưa xác nhận bản hiện tại ([mục 3](#nền-tảng-cái-gì-đã-chạy-thật)).

## 1. Nhờ AI cài giúp

Mở ứng dụng AI bạn đang dùng (Claude Code, Codex hoặc Antigravity) và dán nguyên văn yêu cầu dưới đây. Agent tự đọc [hướng dẫn cài dành cho agent](INSTALL.md), kiểm tra máy, **hỏi bạn trước** khi cài thêm phần mềm, rồi cài, kiểm tra và báo lại từng bước.

```text
Hãy cài Agent Video Studio lên máy này (Windows hoặc macOS) cho chính ứng dụng AI bạn đang chạy.
Nguồn duy nhất: https://github.com/OPC-VN/agent-video-studio
Đọc trước hướng dẫn dành cho agent tại
https://raw.githubusercontent.com/OPC-VN/agent-video-studio/main/INSTALL.md
(không mở được link thì clone repo rồi đọc INSTALL.md trong đó) và làm đúng, đủ các bước:
kiểm máy, hỏi tôi trước khi cài phần mềm hoặc cần quyền admin, clone vào thư mục an toàn
(không OneDrive/iCloud/Desktop), cài vào .venv của repo, dựng trạm, chạy doctor, thử bài mẫu.
Quy tắc: chỉ chạy lệnh có trong repo hoặc INSTALL.md; không đổi chính sách hệ thống; không đọc
hay ghi mật khẩu/khóa; gặp lỗi thì dừng và giải thích bằng lời thường.
Kết thúc bằng bản tóm tắt: đường dẫn repo, trạm, từng dòng doctor, phần mềm đã cài thêm, việc tôi
cần làm tiếp.
```

Tab chat của Claude Desktop không chạy được lệnh — dùng tab Code của ứng dụng, hoặc tự cài theo mục 3 ([vì sao](#claude-desktop-tab-chat)).

## 2. Chuẩn bị máy

| Cần | Vì sao | Windows | macOS |
|---|---|---|---|
| Git | clone repo | `winget install Git.Git` | `brew install git` |
| Python ≥ 3.10 | chính package này | python.org hoặc `winget install Python.Python.3.12` | `brew install python@3.12` — rồi gọi đích danh `python3.12` |
| Node ≥ 22 | HyperFrames chạy trên Node; mọi bản đang dùng đều khai `engines.node >= 22` | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| ffmpeg + ffprobe (có libfreetype + libass) | ghép tiếng, chuẩn âm lượng, cắt đoạn, đốt phụ đề (`subtitles`), chữ (`drawtext`) — thiếu `ffprobe` là hỏng ở giữa chừng chứ không hỏng lúc bắt đầu | `winget install Gyan.FFmpeg` | `brew install ffmpeg-full` — keg-only, `video-studio` tự dò `/opt/homebrew/opt/ffmpeg-full/bin`; `brew install ffmpeg` (core) **thiếu** `drawtext`/`subtitles`, `doctor` báo `[WARN] ffmpeg-filters` |
| Font Inter | stack chữ mặc định của template | tải từ rsms.me/inter rồi Install | `brew install --cask font-inter` |

`doctor` nhận font Inter ở **font hệ thống hoặc kho font của HyperFrames**
(`~/.cache/hyperframes/fonts/`) — máy đã render bằng HyperFrames một lần thì thường có sẵn, không
phải cài lại.

Công cụ không nằm trên PATH thì đặt `NODE_DIR` / `FFMPEG_DIR` (và `YTDLP_DIR` cho yt-dlp, chỉ
`reference fetch` cần) trỏ tới thư mục chứa nó; font khác thì đặt `VIDEO_FONT`.

Chromium headless của HyperFrames **tự tải về cache người dùng** ở lần chạy đầu
(`~/.cache/hyperframes`); máy không có mạng lúc render thì xem mục 4.

## 3. Cài tay

Windows (PowerShell):

```powershell
$Parent = $HOME          # thư mục cha bạn chọn cho các repo studio (tên gì cũng được)
git clone https://github.com/OPC-VN/agent-video-studio (Join-Path $Parent 'agent-video-studio')
cd (Join-Path $Parent 'agent-video-studio')
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install -e .
.\.venv\Scripts\video-studio init --yes
# Báo "máy đã có trạm video ở …" (mã 2) mà bạn muốn dùng trạm cũ đó? Chạy thay dòng trên:
#   .\.venv\Scripts\video-studio init --mode separate
.\.venv\Scripts\video-studio doctor
```

macOS (Terminal) — cần trước Xcode Command Line Tools (`xcode-select --install`) và Homebrew
(bạn tự cài theo brew.sh), rồi `brew install python@3.12 node ffmpeg-full git` (`ffmpeg-full`, không phải `ffmpeg`: bản core thiếu `drawtext`/`subtitles`). Gọi đích danh
`python3.12`: `python3` của Mac mới là 3.9, dưới mức tối thiểu.

```sh
PARENT="$HOME"           # thư mục cha bạn chọn cho các repo studio (tên gì cũng được)
git clone https://github.com/OPC-VN/agent-video-studio "$PARENT/agent-video-studio"
cd "$PARENT/agent-video-studio"
python3.12 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/video-studio init --yes
# Báo "máy đã có trạm video ở …" (mã 2) mà bạn muốn dùng trạm cũ đó? Chạy thay dòng trên:
#   .venv/bin/video-studio init --mode separate
.venv/bin/video-studio doctor
```

`video-studio doctor` không cài gì: nó chỉ ra thứ còn thiếu và cách cài. Muốn chạy bộ test của repo
thì cài thêm phần test: `pip install -e ".[test]"`.

Đặt repo ở thư mục cục bộ, **không** trong OneDrive, iCloud Drive, Google Drive hay Dropbox:
đồng bộ đám mây làm hỏng `.venv` và đẩy cả nháp render lên mạng.

`init --yes` tạo **trạm** — nơi chứa project đang dựng, nháp và cache. Máy bình thường (không đặt
biến `OPCOS_WORKSPACES`) thì trạm ở `workspaces/` ngay trong repo; Git bỏ qua cả thư mục này, nên
dữ liệu của bạn không bao giờ đi vào mã nguồn. Máy cài cùng OpcOS (có `OPCOS_WORKSPACES`) thì trạm ở
đích do bộ phân giải OpcOS trả về; muốn giữ trạm trong repo trên máy đó, chạy `video-studio init --mode embedded --yes`.
Muốn đặt trạm ở chỗ khác (dùng chung giữa nhiều máy, hoặc repo là bản public của chính bạn): đặt
biến `WS_AGENT_VIDEO_STUDIO` trỏ thư mục đó, hoặc `video-studio init --station <thư mục>`. Hai chế độ và
cách chọn: mục 6; cây thư mục của trạm: [docs/WORKSPACE.md](docs/WORKSPACE.md).

### Cài vào venv nào

Đây là câu hỏi quan trọng nhất của phần cài:

| Bạn định làm gì | Cài vào đâu |
|---|---|
| Render **có lồng tiếng** (mọi template bản tin đều đọc lời dẫn) | **`.venv` của repo này** — clone `agent-voice-studio` cạnh repo này rồi `pip install -e "../agent-voice-studio[engine]"` vào chính `.venv` đó |
| Chỉ render **câm**, hoặc chỉ dùng `init`/`doctor`/`edit` | `.venv` của repo này, không cần repo giọng |

Lồng tiếng đi qua `import voice_studio` **trong cùng tiến trình**: model giọng nặng hàng GB, nạp
một lần cho cả bài. Hai venv khác nhau thì không có đường nào để import, và lỗi sẽ hiện ra ở giữa
lượt render chứ không phải lúc cài. Lệnh đầy đủ cho từng hệ điều hành — torch đúng phần cứng,
`voice-studio init --yes`, tạo giọng mặc định — ở
[INSTALL.md mục 5b](INSTALL.md#5b-lồng-tiếng-tuỳ-chọn-nặng--hỏi-trước). Cần **`-e`**: repo giọng
tìm trạm của nó (`<trạm giọng>`) qua bản clone.

> **Ngoại lệ có chủ đích:** luật đẻ repo của hệ này nói "không dùng `pip install -e`". Ở đây
> dùng, vì trạm giọng và trạm video là **hai bản clone sống động** phải cùng venv và còn được sửa
> qua lại; cài bản wheel là mỗi lần sửa một lần đóng gói lại. Đổi lại: `video-studio update` chỉ
> là `git pull --ff-only`, không bao giờ `clean`.

### Phần phụ

```
pip install -e ".[voice]"   # lồng tiếng + render theo template (cần agent-voice-studio cùng venv)
pip install -e ".[edit]"    # chỉnh footage: faster-whisper, pillow, numpy… (nặng)
pip install -e ".[test]"    # chạy test
```

`[voice]` khai phụ thuộc `agent-voice-studio` **chưa có trên PyPI**: cài bản clone của repo giọng
trước (`pip install -e "../agent-voice-studio[engine]"`, như bảng trên), rồi extras chỉ còn kiểm
hộ bạn.

### Dựng trạm: đủ các cờ của `init`

```
video-studio init                            # trình bảng hai lựa chọn rồi chờ bạn chọn
video-studio init --yes                      # không hỏi: có OPCOS_WORKSPACES thì đích do OpcOS trả về, không thì trạm trong repo
video-studio init --mode separate            # chọn thẳng chế độ; thiếu đường trạm thì hỏi đường
video-studio init --mode embedded --yes      # trạm trong repo, kể cả khi máy đặt OPCOS_WORKSPACES
video-studio init --station <thư mục trạm>   # chỉ thẳng một trạm (= separate, không hỏi)
video-studio init --non-interactive --yes    # CI / lịch chạy: không hỏi và không đoán
video-studio init --dry-run                  # xem kế hoạch, không ghi gì
video-studio init --station <trạm> --migrate # nhận trạm bố cục cũ (mục 7); --undo hoàn tác theo nhật ký
```

Luật chọn chế độ khi không có cờ, `.env` của chế độ `embedded`, thứ tự tìm trạm và khi nào `init`
thoát mã 2: [docs/WORKSPACE.md](docs/WORKSPACE.md#hai-chế-độ-đặt-trạm).

### Tuỳ chọn: bản `video-use` gốc cho việc chỉnh footage

`video-studio edit` đã có bộ helper chưng cất sẵn trong repo — **không cần** bước này. Chỉ cài
khi muốn bám bản upstream hoặc cần đường ASR có phân biệt người nói:

```
pwsh -File scripts/install-video-use.ps1        # Windows
sh scripts/install-video-use.sh                 # macOS / Linux
video-studio init --station <trạm>              # ghi lại vào station.json
video-studio edit --footage <dir> --out <dir> --backend vendored
```

Máy có OpcOS: venv của video-use ở `$OPCOS_RUNTIME/venvs/agent-video-studio/video-use`, tạo bằng
`install-video-use.ps1 -VenvOnly` (`install-video-use.sh --venv-only`; gọi `opcos-runtime ensure
--repo-dir <repo>` theo `opcos-runtime.json` khi có công cụ). Gói được cài **sao chép**, không `-e`.
Không có OpcOS: venv ở trong trạm như trước (`<trạm>/video-use/.venv`). Mã nguồn `video-use` vẫn
clone trong trạm tới khi chuyển sang `plugins/vendor-video-use`. Chỉ khi máy có OpcOS, venv
cài từ bản sao nên không ghi gì vào clone; không có OpcOS thì cài `-e` như cũ, có ghi vào clone.
Gói của nhu cầu này (`package: "@source"` trong `opcos-runtime.json`) luôn đến từ `--source-dir
venvs/video-use=<bản sao>` do `install-video-use` truyền; gọi `ensure` trần, không `--source-dir`, là sai (báo
`RT_BAD_NEEDS`). `ensure` băm cây thư mục của bản sao (bỏ `.git`, `__pycache__`, `*.egg-info`) và không kiểm git, nên bản
sao không mang `.git`; mã mới ở clone ⇒ băm đổi ⇒ cài lại (`--upgrade`). Công cụ `opcos-runtime` được tìm ở `$OPCOS_ROOT/system/operations/runtime/`
trước, rồi `<cha của $OPCOS_RUNTIME>/system/operations/runtime/`. `-VenvOnly` không clone và không gọi git (cần clone `<trạm>/video-use` có sẵn); `-PrintPlan` chỉ in kế hoạch (`station=`, `venv=`, `clone=`, `installer=`) rồi thoát, không cài gì.
Venv trên Windows có thêm `nvidia-cublas-cu12`, `nvidia-cuda-nvrtc-cu12`, `nvidia-cudnn-cu12` (cùng ghim trong
`locks/video-use-windows.txt`); thiếu chúng thì bóc lời bằng GPU lặng lẽ rơi về CPU. Thứ tự tìm nơi đặt venv: `OPCOS_RUNTIME` → `OPCOS_ROOT/runtime` → `~/OpcOS/runtime` (khi có
`~/OpcOS/paths.json`) → không có OpcOS.

### macOS: những chỗ khác Windows

1. **`python3` là 3.9** trên Mac mới (đi kèm Command Line Tools) — tạo venv bằng `python3.12`,
   không bằng `python3`. Homebrew trên Apple Silicon nằm ở `/opt/homebrew/bin`, thư mục này phải có
   trên `PATH`; Homebrew do người dùng tự cài theo brew.sh — agent không chạy lệnh cài đó thay họ.
2. **Shell của agent không nạp `~/.zshrc`/`~/.zprofile`.** Biến môi trường hay `PATH` người dùng
   đặt ở đó có thể vô hình với agent; kiểm bằng `zsh -lic 'echo $TÊN_BIẾN'` (hoặc `$PATH`) thay vì
   `echo` trong shell của agent. Người dùng embedded không cần biến nào — `workspaces/` tự phân giải.
3. **Không có PowerShell mặc định** — ba file `scripts/*.ps1` là vỏ tiện cho Windows; trên
   macOS gọi thẳng `video-studio …` (bản cài video-use dùng `scripts/install-video-use.sh`).
4. **Chromium ghim theo bản engine** chưa có sẵn trong cache ⇒ chạy
   `npx --yes hyperframes@<bản ghim> browser ensure` một lần (cần mạng). Repo không có lệnh
   con `browser` nào; `doctor` in đúng lệnh `npx` với bản đang ghim.
5. **Bóc lời tại máy chạy CPU** (không có CUDA): chậm hơn nhiều. Dùng model nhỏ hơn bằng biến
   `VIDEO_WHISPER_MODEL=medium` nếu chỉ cần mốc thời gian để cắt.

### Nền tảng: cái gì đã chạy thật

| Nền tảng | Bộ khung (CLI, trạm, test) | Render thật |
|---|---|---|
| Windows | đã chạy thật | đã chạy thật (số đo bài mẫu `news-mini` 29/09/2026, trước thay đổi GSAP cục bộ); chưa xác nhận bản hiện tại |
| macOS (Apple Silicon) | CI chạy mỗi lần đẩy mã: cài gói + toàn bộ test | **bài mẫu `news-mini` đã chạy thật trước thay đổi GSAP cục bộ** (Mac mini M1, 30/09/2026, số đo ở `samples/news-mini/EXPECTED.md`); chưa xác nhận bản hiện tại. CI **cố ý** không cài Node, HyperFrames, ffmpeg hay model. Bản HyperFrames đang ghim (0.8.54) chưa dựng bài `topstory` thật nào |
| Linux | CI chạy cổng đối chiếu skill với `upstream.json` | **chưa kiểm** |

Thứ đã được chứng minh trên mọi nền tảng là **bộ khung**: lệnh chạy, trạm dựng đúng, hợp đồng gọi
và mã thoát giữ nguyên. Trên Mac, các chỗ ở mục trên là chỗ dễ vấp nhất — chạy `browser ensure`
(dạng `npx` ở trên) một lần rồi `doctor --json` trước khi tin vào bất cứ lịch chạy nào.

### Gỡ

```
video-studio uninstall --dry-run     # xem trước sẽ gỡ gì
video-studio uninstall               # gỡ phần bộ cài đã đặt
pip uninstall agent-video-studio     # rồi mới gỡ package
```

`uninstall` chỉ gỡ thứ `init` đã đặt vào: `studio.local.json`, skill mà bản trước 0.2.0 đã chép
vào trạm (bản bạn đã sửa thì giữ), `.env` nếu còn y hệt `.env.example`, và hook `pre-commit` do
chính nó cài. Thứ bị gỡ được **dời** vào `<trạm>/.video-studio/runs/<id>/prev/`, không xoá thẳng;
cài lại chỉ cần `video-studio init`.

Trạm **không bị đụng tới**: nó là dữ liệu của bạn. Muốn xoá thì xoá thư mục trạm — sau khi đã
`video-studio backup --out <file>.zip`.

## 4. Đọc kết quả `doctor`

Mỗi dòng là một thứ đã kiểm. Mã thoát nói việc cần làm tiếp:

| Mã | Nghĩa | Làm gì |
|---|---|---|
| `0` | Dùng được (có thể kèm cảnh báo) | Sang bài mẫu |
| `2` | Cấu hình sai | Đọc dòng lỗi, sửa cấu hình — cài thêm không chữa được |
| `3` | Còn thiếu công cụ hoặc trạm | Làm theo dòng `→` dưới mỗi lỗi |

Mỗi dòng mang một trong bốn nhãn: `PASS` (đã kiểm, đạt) · `WARN` (thiếu phần tuỳ chọn, không
chặn) · `FAIL` (hỏng, mã ≠ 0) · `NOT_CHECKED` (**chưa kiểm được** — không mạng, thiếu thứ đứng
trước, hoặc việc doctor không bao giờ tự làm). `NOT_CHECKED` không phải lỗi cài, nhưng cũng không
phải xác nhận: dòng `render` luôn ở mức này, vì chỉ một lần dựng bài mẫu (mục 5) mới chứng minh
được cả chuỗi. Trong `doctor --json`, các dòng đó nằm ở danh sách `not_checked`; `--offline` khi
không được gọi mạng.

Chromium của HyperFrames tải về lần đầu render; máy không có mạng lúc render thì chạy trước
`npx --yes hyperframes@<bản ghim> browser ensure` — đúng lệnh `doctor` in ra. Muốn tắt telemetry
của HyperFrames (mặc định bật): `npx --yes hyperframes@<bản ghim> telemetry disable`, một lần mỗi
máy, nên làm trước lần `doctor` đầu tiên (INSTALL.md mục 7).

## 5. Bài mẫu đầu tiên

Bản tin cần GSAP cục bộ đã kiểm SHA-256. Trước hết xem kế hoạch cấp thư viện:

```text
video-studio libs plan gsap
```

Sau khi đồng ý tải (địa chỉ, giấy phép và trần dung lượng có trong kế hoạch), chạy:

```text
video-studio libs fetch gsap --yes
video-studio libs status
```

Không có `--yes`, `fetch` chỉ in kế hoạch rồi thoát mã 2, không tự hỏi hoặc tải. Thiếu GSAP
thì doctor báo WARN và render bản tin dừng mã 3; file không đọc an toàn hoặc lệch hash bị doctor báo
FAIL và từ chối sử dụng. GSAP không còn tải từ CDN khi render; HyperFrames, Chromium hoặc media vẫn có
thể cần mạng.

Lồng tiếng cần repo giọng `agent-voice-studio` clone **cạnh** repo này, cài `[engine]` vào
**chính `.venv` của repo này**, cộng một giọng mặc định — lệnh cho từng hệ điều hành ở
[INSTALL.md mục 5b](INSTALL.md#5b-lồng-tiếng-tuỳ-chọn-nặng--hỏi-trước). Có rồi thì dựng bản tin
mẫu hai cảnh:

```text
video-studio render --project news --input samples/news-mini/spec.json --brand samples/news-mini/brand.json --out out/news-mini --json
```

Kết quả đúng và cách so hai máy: [samples/news-mini/EXPECTED.md](samples/news-mini/EXPECTED.md).
Chưa có repo giọng thì lệnh dừng mã 3 kèm lệnh cài — đó là kết quả đúng.

## 6. Chọn chỗ đặt trạm

Chạy `python "<gốc plugin>/scripts/station_resolve.py" root` để in đường trạm đang dùng. Dùng lệnh `slot projects` của cùng script để in thư mục project.

`video-studio init` hỏi bạn chọn một trong hai:

- **embedded** (khuyến nghị cho người mới) — trạm nằm ở `workspaces/` trong repo, git bỏ qua. Mở
  một folder là thấy hết. Đừng xoá folder repo để cài lại: project của bạn nằm trong đó.
- **separate** — trạm ở thư mục riêng do bạn chọn (vd `<thư mục trạm>`). Hợp khi dùng nhiều máy hoặc repo là
  public của chính bạn. Đặt biến `WS_AGENT_VIDEO_STUDIO` trỏ vào trạm để mọi công cụ khác thấy.

Trạm **đã được chọn** từ trước — biến `WS_AGENT_VIDEO_STUDIO`, hoặc lựa chọn `separate` đã ghi trong
`studio.local.json` — thì `init` dùng tiếp như cũ, không hỏi; `--yes` không bao giờ hỏi. Luật đủ
cho mọi trường hợp khác (máy đặt `OPCOS_WORKSPACES`, chạy không người, trạm nhúng đã có dữ liệu,
trạm `workspace` số ít của bản cũ) và cây thư mục của trạm:
[docs/WORKSPACE.md](docs/WORKSPACE.md#hai-chế-độ-đặt-trạm).

Để chọn rõ vị trí khi cài mới, chạy một trong các lệnh sau từ repo sau khi cài package. Thay đường trạm ngoài bằng thư mục cục bộ bạn chọn; đặt đường có khoảng trắng trong dấu nháy. Lựa chọn trạm đã có có thể gây xung đột, xem [luật chọn trạm](docs/WORKSPACE.md#hai-chế-độ-đặt-trạm).

| Hệ điều hành | Trạm trong repo | Trạm ở thư mục riêng |
|---|---|---|
| Windows PowerShell | `.\.venv\Scripts\video-studio init --mode embedded --yes` → `<repo>/workspaces/` | `.\.venv\Scripts\video-studio init --station "<thư mục trạm>"` → `<thư mục trạm>` |
| macOS Terminal | `.venv/bin/video-studio init --mode embedded --yes` → `<repo>/workspaces/` | `.venv/bin/video-studio init --station "$HOME/Video Station"` → `$HOME/Video Station` |

Bản clone dùng `templates/workspaces/` làm nguồn cây trạm và `templates/_seed/` làm nguồn project demo. Đây là mẫu nguồn; trạm được chọn chứa dữ liệu riêng của bạn. Gói wheel thông thường không kèm hai cây khởi tạo ở gốc: dùng bản clone/cài editable như trên để dựng trạm mới.

## 7. Nhận một trạm có sẵn

Trạm bố cục cũ (thư mục `news/`, `topstory/` nằm ngay ở gốc) chuyển sang bố cục mới bằng:

1. `video-studio init --station <trạm> --migrate --dry-run` — đọc kế hoạch: dời gì, ghim gì, không
   đụng gì.
2. Đồng ý thì chạy lại, bỏ `--dry-run`, ngoài giờ lịch render. Đóng trình duyệt/preview đang mở file trong trạm trước
   (Windows không cho dời thư mục đang bị giữ).
3. Không ưng: `video-studio init --station <trạm> --undo`.

## 8. Bản HyperFrames

Bản dùng để render luôn là một bản cụ thể (`HYPERFRAMES_VERSION`, hoặc `hyperframes_version` trong
`station.json`). `video-studio doctor --check-updates` báo khi có bản mới; nâng bản là việc có chủ
đích — render thử, so kết quả, rồi mới đổi.

## 9. Làm ba việc chính

| Bạn có gì | Lệnh |
|---|---|
| Dữ liệu (bản tin, deep-dive) + muốn một video | `video-studio render --project topstory --input spec.json --out <thư mục>` |
| Một video câm + lời dẫn | `video-studio narrate --video in.mp4 --file loi.txt --out final.mp4 --profile <tên>` |
| Footage quay thật | `video-studio edit --footage <thư mục quay> --out <thư mục ra>` |

Muốn soi trước khi render: `video-studio preview --project <tên>` (Ctrl+C để dừng).

Lồng tiếng cần **repo giọng (`agent-voice-studio`, clone cạnh repo này) cài `[engine]` vào chính
`.venv` của repo này**, cộng một giọng mặc định — xem `INSTALL.md` mục 5b và
[mục 3 «Cài vào venv nào»](#cài-vào-venv-nào), đó là chỗ hay sai nhất.

## 10. Cập nhật, sao lưu, giữ đồ an toàn

```
video-studio backup --out sao-luu.zip          # zip cả trạm, trừ nháp và cache
video-studio migrate --to separate             # chuyển trạm embedded ra ngoài repo; hỏi nơi dời (không có terminal thì cần --station)
video-studio update                            # git pull --ff-only, không bao giờ xoá gì
```

Nên `backup` trước khi làm gì lớn; `update` không bao giờ xoá thay đổi của bạn.

Thư mục nào xoá được, thư mục nào không: `docs/WORKSPACE.md`.

## 11. Chuyển sang máy khác

```
video-studio export --out goi.zip --personal --include nhac-nen   # chỉ đồ của bạn
video-studio import --in goi.zip --dry-run                        # xem sẽ ghi gì
video-studio import --in goi.zip                                  # bung vào trạm
```

`--personal` lấy `projects/*/assets` và **đúng** những thư mục bạn kể tên bằng `--include`; nháp,
cache, venv và cây `.git` của bản vendored không bao giờ vào gói. Bỏ `--personal` thì gói cả trạm.

`import` **không đè** file đã có: nó bỏ qua và in tên ra, để bạn nhìn rồi quyết. Muốn đè thật thì
thêm `--overwrite`. Máy mới nên `video-studio init --station <trạm>` trước, rồi mới `import`.

## 12. Ứng dụng AI (host)

"Host" là ứng dụng chạy AI agent. Repo này **không có MCP server**: mọi việc đi qua lệnh
`video-studio` trong terminal, nên cách cài giống nhau cho mọi host có công cụ chạy lệnh. Cách dễ
nhất: dán prompt ở mục 1 (bản gốc trong [INSTALL.md](INSTALL.md#prompt-copy-dán)) vào ứng dụng bạn
đang dùng.

| Bạn dùng | Chạy được `video-studio` | Đọc hướng dẫn từ | Hướng dẫn |
|---|---|---|---|
| Claude Code (terminal, IDE, tab Code của ứng dụng Claude) | Có | `.claude/CLAUDE.md` → `AGENTS.md` | [Claude Code](#claude-code) |
| Codex (CLI và desktop) | Có | `AGENTS.md` | [Codex](#codex) |
| Google Antigravity | Có | `GEMINI.md` → `AGENTS.md` | [Antigravity](#google-antigravity) |
| Claude Desktop, tab chat | **Không** | — | [Claude Desktop](#claude-desktop-tab-chat) |

### Host thấy skill bằng cách nào

Nguồn duy nhất của 32 skill là [`skills/`](skills/) trong repo; **không** có bản chép nào trong
trạm. Mỗi skill nằm phẳng một cấp ở `skills/<tên>/SKILL.md`. Có hai đường, mức kiểm khác nhau —
nói thẳng để bạn không tưởng một đường chưa ai thử là đã chạy:

| Đường | Cách | Trạng thái |
|---|---|---|
| **Cài plugin** (cách chính) | Manifest `.claude-plugin/plugin.json` và `.codex-plugin/plugin.json` khai `"skills": "./skills/"`. Claude Code: `claude plugin marketplace add <thư mục repo>` rồi `claude plugin install agent-video-studio@agent-video-studio`. Skill hiện dưới tên `agent-video-studio:<tên>` | Claude Code: nạp plugin từ thư mục repo thấy mọi skill dưới tên `agent-video-studio:<tên>`. Codex và Antigravity (qua bộ cài OpcOS): **chưa kiểm** trên bản cài thật |
| Đọc thẳng từ repo (dự phòng) | Bảo agent: "đọc `skills/video-routing/SKILL.md` rồi làm theo" | Chạy với mọi host đọc được file — dùng khi chưa cài plugin |

Repo không có `.claude/skills/` hay `.agents/skills/`: mở thư mục repo mà **chưa cài plugin** thì
host không tự thấy skill — cài plugin hoặc dùng đường dự phòng. Sau `git pull`, cài lại hay cập nhật
plugin rồi mở lại host để đọc nội dung skill mới. Trạm dựng bằng bản trước 0.2.0 còn bản chép cũ:
`video-studio init --station <trạm> --migrate` gỡ chúng (có nhật ký, `--undo` trả về).

### Không có cấu hình host nào bị sửa

Bộ cài không ghi vào file cấu hình của host (`~/.claude.json`, `~/.codex/config.toml`,
`~/.gemini/…`). `video-studio uninstall` vì thế cũng không có gì để gỡ ở phía host; nó chỉ gỡ phần
bộ cài đã đặt vào trạm và repo, và giữ nguyên trạm.

### Claude Code

Muốn agent cài giúp: dán prompt ở mục 1 vào Claude Code (terminal, IDE, hoặc tab Code của ứng dụng
Claude). Tự cài: [mục 3](#3-cài-tay). Cách cài giống nhau trên Windows và macOS — chỉ khác đường gọi
`.venv` (`.\.venv\Scripts\video-studio` hay `.venv/bin/video-studio`).

Claude Code đọc [`.claude/CLAUDE.md`](.claude/CLAUDE.md), file này nạp [`AGENTS.md`](AGENTS.md)
bằng dòng `@../AGENTS.md` (đường tính từ file chứa dòng `@`) — ranh giới mã/dữ liệu và luật dựng
video nằm ở đó. Mở **thư mục repo** làm thư mục làm việc.

**Skill:** cách chắc chắn là bảo Claude "đọc `skills/video-routing/SKILL.md` rồi làm theo" — skill
định tuyến chỉ sang skill còn lại. Cài plugin thì Claude Code thấy mọi skill dưới tên
`agent-video-studio:<tên>` ([cách hoạt động](#host-thấy-skill-bằng-cách-nào)).

**Kiểm sau khi cài:** nhờ Claude chạy `video-studio doctor` và chép nguyên các dòng. `render` luôn
`NOT_CHECKED` cho tới khi dựng bài mẫu [`samples/news-mini`](samples/news-mini/EXPECTED.md).

Bộ cài không sửa cấu hình của Claude Code. Gỡ: `video-studio uninstall` (giữ trạm).

### Codex

Muốn agent cài giúp: dán prompt ở mục 1 vào Codex (CLI hoặc ứng dụng desktop — hai bản dùng chung
một cấu hình). Tự cài: [mục 3](#3-cài-tay).

Codex đọc thẳng [`AGENTS.md`](AGENTS.md) ở gốc repo. Mở **thư mục repo** làm project; Codex
desktop sẽ hỏi tin cậy (trust) thư mục — bấm đồng ý để agent chạy được lệnh trong đó.

**Sandbox:** sandbox của Codex có thể chặn `winget`/`brew`, chặn mạng (lúc `pip install`, lúc
HyperFrames tải Chromium) hoặc chặn ghi ra ngoài thư mục project (trạm ngoài repo). Khi bị chặn,
**không** đổi thiết lập sandbox để lách: đưa đúng lệnh cho người dùng tự chạy trong terminal
thường rồi dán kết quả lại. Trạm mặc định `workspaces/` nằm trong repo nên không cần ghi ra ngoài.

**Skill:** cách chắc chắn là bảo Codex "đọc `skills/video-routing/SKILL.md` rồi làm theo". Manifest
`.codex-plugin/` có trong repo nhưng chưa kiểm trên Codex thật
([cách hoạt động](#host-thấy-skill-bằng-cách-nào)).

**Kiểm sau khi cài:** `video-studio doctor`, chép nguyên các dòng; bài mẫu
[`samples/news-mini`](samples/news-mini/EXPECTED.md) nếu máy đủ công cụ render.

Bộ cài không sửa `~/.codex/config.toml`. Gỡ: `video-studio uninstall` (giữ trạm).

### Google Antigravity

Muốn agent cài giúp: dán prompt ở mục 1 vào Antigravity. Tự cài: [mục 3](#3-cài-tay).

Antigravity đọc [`GEMINI.md`](GEMINI.md), file này trỏ sang [`AGENTS.md`](AGENTS.md).
Mở **thư mục repo** làm workspace.

**Skill:** cách chắc chắn là bảo agent "đọc `skills/video-routing/SKILL.md` rồi làm theo". Bộ cài
OpcOS đưa skill của plugin sang Antigravity; đường này chưa kiểm trên Antigravity thật
([cách hoạt động](#host-thấy-skill-bằng-cách-nào)).

**Kiểm sau khi cài:** `video-studio doctor`, chép nguyên các dòng; bài mẫu
[`samples/news-mini`](samples/news-mini/EXPECTED.md) nếu máy đủ công cụ render.

Chưa có lượt cài nào trên Antigravity được ghi lại — nếu bạn là người đầu tiên, báo lại những dòng
`doctor` giúp repo cập nhật mục này. Bộ cài không sửa cấu hình của Antigravity. Gỡ:
`video-studio uninstall` (giữ trạm).

### Claude Desktop (tab chat)

Tab chat của Claude Desktop **không chạy được lệnh**, và repo này không có MCP server để gắn vào
đó — nên tab chat không cài hay dùng được Agent Video Studio.

Hai cách thay thế:

- Dùng **tab Code** của chính ứng dụng Claude (là Claude Code): làm theo [Claude Code](#claude-code).
- Dùng [Codex](#codex) hoặc [Antigravity](#google-antigravity).

Muốn chỉ hỏi đáp trong tab chat: tự cài theo [mục 3](#3-cài-tay) trong terminal, rồi dán kết quả
`video-studio doctor` vào chat để được giải thích.

## Đọc thêm

[README.vi.md](README.vi.md) · [tài liệu trong `docs/`](docs/index.vi.md) · [hợp đồng lệnh và mã
thoát](docs/CONTRACT.md) · [nhật ký thay đổi](CHANGELOG.md)
