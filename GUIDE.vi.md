# Hướng dẫn dùng agent-video-studio

*[English](GUIDE.md)*

Repo này dựng video cho agent: từ một file spec JSON ra video bản tin 16:9 và short 9:16 bằng
HyperFrames, có lồng tiếng qua repo giọng `agent-voice-studio`. Chạy trên Windows và macOS; bộ
khung (lệnh, trạm, test) đã kiểm trên cả hai, render thật mới có số đo trên Windows.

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

| Cần | Windows | macOS |
|---|---|---|
| Git | `winget install Git.Git` | `brew install git` |
| Python ≥ 3.10 | python.org hoặc `winget install Python.Python.3.12` | `brew install python@3.12` |
| Node ≥ 22 | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| ffmpeg + ffprobe (có libfreetype + libass) | `winget install Gyan.FFmpeg` | `brew install ffmpeg-full` (keg-only, tự dò — không phải `ffmpeg` core) |
| Font Inter | tải từ rsms.me/inter rồi Install | `brew install --cask font-inter` |

Công cụ không nằm trên PATH thì đặt `NODE_DIR` / `FFMPEG_DIR` trỏ tới thư mục chứa nó. Bảng lệnh
cài chi tiết từng thứ cho từng hệ điều hành: [docs/INSTALL.md](docs/INSTALL.md#1-thứ-phải-có-trước).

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
`<biến>/video`; muốn giữ trạm trong repo trên máy đó, chạy `video-studio init --mode embedded --yes`.
Muốn đặt trạm ở chỗ khác (dùng chung giữa nhiều máy, hoặc repo là bản public của chính bạn): đặt
biến `VIDEO_STATION` trỏ thư mục đó, hoặc `video-studio init --station <thư mục>`. Hai chế độ và
cách chọn: mục 6; cây thư mục của trạm: [docs/WORKSPACE.md](docs/WORKSPACE.md).

## 4. Đọc kết quả `doctor`

Mỗi dòng là một thứ đã kiểm. Mã thoát nói việc cần làm tiếp:

| Mã | Nghĩa | Làm gì |
|---|---|---|
| `0` | Dùng được (có thể kèm cảnh báo) | Sang bài mẫu |
| `2` | Cấu hình sai | Đọc dòng lỗi, sửa cấu hình — cài thêm không chữa được |
| `3` | Còn thiếu công cụ hoặc trạm | Làm theo dòng `→` dưới mỗi lỗi |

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
thì doctor báo WARN và render bản tin dừng mã 3; file lệch hash bị từ chối.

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

`video-studio init` hỏi bạn chọn một trong hai:

- **embedded** (khuyến nghị cho người mới) — trạm nằm ở `workspaces/` trong repo, git bỏ qua. Mở
  một folder là thấy hết. Đừng xoá folder repo để cài lại: project của bạn nằm trong đó.
- **separate** — trạm ở thư mục riêng do bạn chọn (vd `<OPCOS_WORKSPACES>/video`). Hợp khi dùng nhiều máy hoặc repo là
  public của chính bạn. Đặt biến `VIDEO_STATION` trỏ vào trạm để mọi công cụ khác thấy.

Trạm **đã được chọn** từ trước — biến `VIDEO_STATION`, hoặc lựa chọn `separate` đã ghi trong
`studio.local.json` — thì `init` dùng tiếp như cũ, không hỏi. `--yes` không bao giờ hỏi. Máy đặt
`OPCOS_WORKSPACES` thì `--yes` (và mọi lần chạy không người: pipe, `--non-interactive`) ra `<biến>/video`;
chạy tương tác thì có đúng một câu (Enter nhận `<biến>/video`, hoặc gõ đường khác). Máy không đặt biến
thì `--yes` ra `<repo>/workspaces`, còn `--non-interactive` thiếu `--yes`/`--mode` thì thoát mã 2. Muốn
giữ trạm trong repo trên máy có `OPCOS_WORKSPACES`: `init --mode embedded --yes`. Trạm nhúng đã có dữ
liệu mà chưa ghi lựa chọn thì thắng biến: được giữ (có người thì hỏi một câu "giữ hay chuyển"; gõ
`chuyen` để dời vào `<biến>/video`). Trạm `<repo>/workspace` (số ít) của bản cũ vẫn được nhận, kèm một
dòng nhắc đổi tên thành `workspaces`. Trỏ vào trạm khác thì dùng `init --station DIR` (hoặc
`--migrate` với bố cục cũ).

## 7. Nhận một trạm có sẵn

Trạm bố cục cũ (thư mục `news/`, `topstory/` nằm ngay ở gốc) chuyển sang bố cục mới bằng:

1. `video-studio init --station <trạm> --migrate --dry-run` — đọc kế hoạch: dời gì, ghim gì, không
   đụng gì.
2. Đồng ý thì chạy lại, bỏ `--dry-run`. Đóng trình duyệt/preview đang mở file trong trạm trước.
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
`.venv` của repo này**, cộng một giọng mặc định — xem `INSTALL.md` mục 5b và `docs/INSTALL.md` mục
"cài vào venv nào", đó là chỗ hay sai nhất.

## 10. Cập nhật, sao lưu, giữ đồ an toàn

```
video-studio backup --out sao-luu.zip          # zip cả trạm, trừ nháp và cache
video-studio migrate --to separate             # chuyển trạm embedded ra ngoài repo; hỏi nơi dời (không có terminal thì cần --station)
video-studio update                            # git pull --ff-only, không bao giờ xoá gì
```

- `video-studio update` — `git pull --ff-only`; không bao giờ xoá thay đổi của bạn.
- `video-studio backup --out <file>.zip` — gói cả trạm (trừ nháp và cache) trước khi làm gì lớn.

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

Nguồn duy nhất của 40 skill là [`skills/`](skills/) trong repo; **không** có bản chép nào trong
trạm. Có ba đường, mức kiểm khác nhau — nói thẳng để bạn không tưởng một đường chưa ai thử là đã
chạy:

| Đường | Cách | Trạng thái |
|---|---|---|
| Adapter ở gốc repo | Mở **thư mục repo** trong host. `.claude/skills/<tên>/SKILL.md` (Claude Code) và `.agents/skills/<tên>/SKILL.md` (Codex, Antigravity) chỉ mang `name` + `description` và trỏ agent về skill gốc trong `skills/` | Cùng khuôn đang dùng ở repo dữ liệu anh em; lượt nạp trên từng host thật của repo này chưa được ghi lại |
| Đọc thẳng từ repo | Bảo agent: "đọc `skills/video-routing/SKILL.md` rồi làm theo" | Chạy với mọi host đọc được file — đường dự phòng khi host không tự thấy adapter |
| Manifest plugin | `.claude-plugin/` và `.codex-plugin/` ở gốc repo | **Chưa kiểm** trên host thật |

Adapter do `python scripts/build_host_adapters.py` sinh từ `skills/`; `--check` báo lệch và
`tests/test_host_adapters.py` đỏ khi quên sinh lại. Sau `git pull`, mở lại host để đọc nội dung
skill mới. Trạm dựng bằng bản trước 0.2.0 còn bản chép cũ: `video-studio init --station <trạm>
--migrate` gỡ chúng (có nhật ký, `--undo` trả về).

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
định tuyến chỉ sang skill còn lại. Khi mở thư mục repo, Claude Code còn thấy adapter
`.claude/skills/` ở gốc repo, trỏ về từng skill gốc ([cách hoạt động](#host-thấy-skill-bằng-cách-nào)).
Manifest `.claude-plugin/` có trong repo nhưng chưa kiểm trên Claude Code thật.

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

**Skill:** cách chắc chắn là bảo Codex "đọc `skills/video-routing/SKILL.md` rồi làm theo". Khi mở
thư mục repo, Codex còn thấy adapter `.agents/skills/` ở gốc repo, trỏ về từng skill gốc
([cách hoạt động](#host-thấy-skill-bằng-cách-nào)). Manifest `.codex-plugin/` có trong repo nhưng
chưa kiểm trên Codex thật.

**Kiểm sau khi cài:** `video-studio doctor`, chép nguyên các dòng; bài mẫu
[`samples/news-mini`](samples/news-mini/EXPECTED.md) nếu máy đủ công cụ render.

Bộ cài không sửa `~/.codex/config.toml`. Gỡ: `video-studio uninstall` (giữ trạm).

### Google Antigravity

Muốn agent cài giúp: dán prompt ở mục 1 vào Antigravity. Tự cài: [mục 3](#3-cài-tay).

Antigravity đọc [`GEMINI.md`](GEMINI.md), file này trỏ sang [`AGENTS.md`](AGENTS.md).
Mở **thư mục repo** làm workspace.

**Skill:** cách chắc chắn là bảo agent "đọc `skills/video-routing/SKILL.md` rồi làm theo". Khi mở
thư mục repo, adapter `.agents/skills/` ở gốc repo trỏ về từng skill gốc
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
