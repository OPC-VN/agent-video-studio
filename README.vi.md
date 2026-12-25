# Agent Video Studio

[English](README.md) · [**Tiếng Việt**](README.vi.md)

Từ một ý tưởng, vài đoạn quay hoặc một video tham khảo, bạn có thể cùng AI lên kịch bản
từng cảnh, chọn phong cách và xuất MP4 để xem lại trước khi đăng.
Bạn có thể dựng một bản tin ngắn, cắt gọn một cuộc phỏng vấn hoặc làm tập tiếp theo của một
chuỗi bằng bộ mẫu có sẵn.

Studio chạy trên Windows và macOS qua lệnh `video-studio`.
[HyperFrames](https://github.com/heygen-com/hyperframes) dựng đồ họa chuyển động, còn FFmpeg xử lý
video đã quay. Bạn có thể dùng studio độc lập hoặc đưa vào quy trình OpcOS. Khi cần lời đọc, dùng
thêm Agent Voice Studio.

[Trang giới thiệu](https://ducnguyen.vn/agent-video-studio/) · [Hướng dẫn sử dụng](GUIDE.vi.md) · [v0.14.0](https://github.com/OPC-VN/agent-video-studio/releases/tag/v0.14.0)

## Bắt đầu nhanh

1. [Nhờ agent cài](GUIDE.vi.md#1-nhờ-ai-cài-giúp) hoặc [tự cài](GUIDE.vi.md#3-cài-tay) trên Windows hay macOS.
2. Chọn [trạm trong hoặc ngoài repo](GUIDE.vi.md#6-chọn-chỗ-đặt-trạm), rồi chạy `video-studio doctor`.
3. Làm theo [bài mẫu bản tin đầu tiên](GUIDE.vi.md#5-bài-mẫu-đầu-tiên), rồi mở MP4 vừa xuất.

## Quy trình

Bắt đầu bằng `video-routing` để chuyển yêu cầu thành kịch bản phân cảnh. Khi đã rõ từng cảnh,
chọn hình ảnh và chuyển động, dựng video rồi xem lại bản xuất trước khi bàn giao.

- Có video mẫu? Dùng `video-mimic` để học cách chia cảnh và giữ nhịp.
- Cần tìm phong cách hoặc hiệu ứng? Tra `video-library`. Làm tiếp một tập trong chuỗi? Bắt đầu với `video-kit`.
- Muốn cắt clip dọc từ video đã hoàn thành? Dùng `video-long-to-shorts`.

![Quy trình sáu bước từ yêu cầu đến bàn giao, có mimic, library, kit hỗ trợ và nhánh tùy chọn chuyển video dài thành short](https://github.com/OPC-VN/agent-video-studio/releases/download/v0.14.0/infographic-en-16x9.png)

## Bắt đầu trong hệ OpcOS

- **Khi cài tích hợp trong OpcOS:** Đọc và tuân thủ quy tắc OpcOS; thư mục trạm phân giải tự động qua `OPCOS_WORKSPACES` và `workspace.station.json` (`ws-resolve`), tách hẳn dữ liệu khỏi mã nguồn.
- **Khi cài riêng lẻ (không có OpcOS):** Bỏ qua phần OpcOS, chỉ đọc và làm theo [GUIDE.vi.md](GUIDE.vi.md) cùng cấu trúc trạm độc lập của chính repo này.

[Hướng dẫn chi tiết](GUIDE.vi.md) · [Vai trò hệ sinh thái](ECOSYSTEM.md) · [Tìm hiểu OpcOS](https://opc-os.one/)

[Xem video mẫu](https://opc-vn.github.io/agent-video-studio/#video-mau) · [Mã và cách dựng các mẫu](samples/README.md)


## Bản này có gì

- **Lên kịch bản và dựng video** theo từng cảnh, với bố cục dùng lại và phiên bản HyperFrames đã ghim.
- **Chỉnh video đã quay**, từ cắt gọn, thêm phụ đề đến xử lý một vùng trong khung hình.
- **Làm video theo chuỗi** với bộ mẫu cho bản tin, vlog, bất động sản, video lời nhạc hoặc phim hoạt hình.

<details>
<summary>Bảng lệnh và thư viện hiệu ứng</summary>

Reference tái dùng: [chữ lyrics A/B/C, chống cắt nét script và icon nét vẽ](skills/video-library/references/lyric-video-effects.md),
và [lớp phủ cho ảnh tĩnh, có tia nắng từ góc](skills/video-library/references/photo-ambient-effects.md).
Hai bộ bổ trợ workflow nhạc; không kèm font hay media riêng. Phạm vi đã kiểm và giới hạn nằm trong
từng skill. Bổ sung mã nguồn cục bộ chưa đồng nghĩa đã cài bản plugin mới.

Thư viện hiệu ứng local có thể tra cứu reference và, trên Windows, lưu hoặc đưa lại một file vào
project qua `python -m video_studio.effect_library` với trạm được chọn tường minh. Trên Windows,
`materialize-repo --id <VE-id> --project <project-đích> --name <tên-file-mới>` lấy một
component hoặc preset một file từ repo có quyền khai báo `owned`/`licensed`, kiểm hash và không
ghi đè file có sẵn; lệnh không tự chuyển sang trạm. Mã 3 nghĩa là file có thể đã được công bố
nhưng bước kết thúc hoặc báo kết quả thất bại: kiểm đích trước khi thử lại. Xem
[hướng dẫn nguồn hiệu ứng](skills/video-library/references/effect-sources.md) để biết
manifest, quyền và mã thoát. Bundle nhiều file đã lưu và đọc được, nhưng chưa đưa lại được thành
thư mục project.

CLI tìm kiếm trả danh sách JSON gồm các envelope: đọc thẻ qua `row["entry"]` (ví dụ
`row["entry"]["id"]`); `truncated_fields` và `omitted_fields` báo phần bị rút hoặc ẩn,
`retrieve` hướng dẫn lấy đầy đủ. Đây là thay đổi so với JSON CLI cũ đặt thẻ trực tiếp
trong row. `--full-prompt` trả nguyên `prompt_text` nhưng vẫn tóm tắt trường khác;
`--full-record` trả đầy đủ mọi trường. Khi lấy một mục, tìm theo ID với `--limit 1` và
kiểm ID trả về vì tìm kiếm dựa trên từ khóa. Bản tóm tắt giới hạn 8.192 byte mỗi envelope
theo phép tính JSON escape bảo thủ. ID dài hơn 240 ký tự làm tìm tóm tắt trả mã 2; dùng
`--full-record`. Hai cờ lấy đủ có thể tạo output lớn. API Python `search()` vẫn trả record gốc.
Trên Windows, CLI còn tìm từng tên tham khảo FFmpeg và kỹ thuật lấy ý tưởng từ Hypit ngay từ tài
liệu gốc; không suy các công cụ đó đã cài. Hệ khác cảnh báo hai nguồn này bị bỏ khỏi kết quả cho
đến khi đường đọc an toàn được kiểm chứng.

Thư viện theme còn kèm thư viện tham chiếu **Prompt Motion**: 240 mẫu chuyển động có vai trò cảnh,
độ hợp theo tỉ lệ khung và brief chuyển thể HyperFrames nguyên gốc. Bắt đầu từ
[chỉ mục gọn](skills/video-library/assets/prompt-motion/INDEX.md) (trục ẩn dụ hình) hoặc lọc theo
vai trò và tỉ lệ bằng `python scripts/motion_find.py --role explain --ratio 16:9`.
Các mẫu là tham chiếu để chuyển thể, không phải template đã kiểm bằng render.

| Lệnh | Làm gì |
|---|---|
| `video-studio libs` | Kiểm và cấp thư viện runtime đã ghim: `status`, `plan`, `fetch`, `path`. Tải cần `--yes`; giữ tệp đã có sau khi kiểm. |
| `video-studio styles` | Phong cách phim của thư viện lemo-opuscar: `fetch` (cần `--yes`; commit ghim, nội dung vào runtime của bạn, không vào repo này), `list`, `show`. |
| `video-studio doctor` | Kiểm Node ≥ 22, npx, bản HyperFrames đang ghim, Chromium headless của nó, ffmpeg/ffprobe, font Inter, trạm và `station.json`. `--check-updates` chỉ *báo* bản HyperFrames mới. |
| `video-studio init` | Dựng trạm (`embedded` trong repo, hoặc `separate` ngoài repo), ghi `station.json`. `--migrate` nhận một trạm bố cục cũ (và gỡ bản skill bản cũ đã chép vào đó), `--dry-run` in kế hoạch không ghi gì, `--undo` đảo lần chạy gần nhất theo nhật ký. |
| `video-studio render` | spec JSON (`schema_version: 1`) → MP4 theo template: `news`, `news-weekly`, `topstory`, `repo-today`, hoặc `effect-preview`. Template tin cần `[voice]` và GSAP ghim trong trạm (hoặc file thay thế đã kiểm); thiếu GSAP trả mã 3. `effect-preview` cũng dùng GSAP ghim và dựng lớp hiệu ứng tổng hợp 16:9 không âm thanh. Kiểm HTML giới hạn không phải sandbox mạng. |
| `video-studio probe` | Render thử một trang 320×180 dài 0,5 s, không tài nguyên ngoài (vài giây trên máy khoẻ). Môi trường render kẹt (quá giờ hoặc `Navigation timeout`) ⇒ mã 1, lỗi mở đầu `RENDER_STUCK:` — khởi động lại máy. `--heal` chụp gói chẩn đoán, giết Chrome/HyperFrames mồ côi, xoá profile tạm cũ rồi thử lại (60 s, rồi 600 s) trước khi chịu thua. Pipeline chạy lệnh này trước các bước tốn kém. |
| `video-studio avatar` | Avatar nói từ footage của chính bạn + WAV, chạy cục bộ trên Windows: `doctor`, `render --engine latentsync\|musetalk`, `optimize --task normalize\|mouth`, `qa` (SyncNet), `profile` (hồ sơ dùng lại, có bản ghi đồng ý, nằm trong trạm). [LatentSync + GFPGAN](docs/LATENTSYNC.md) · [MuseTalk bản nháp](docs/MUSETALK.md) · skill `avatar-create`. |
| `video-studio genvideo` | Sinh clip từ chữ/ảnh bằng MiniMax-H3 (FreeVideo) trên GPU NVIDIA của bạn, chỉ Windows: `doctor`, `plan`, `generate --preset draft\|final\|quality`. Cần engine cài sẵn trong runtime OpcOS. Clip sinh ra được dùng và đăng công khai theo MiniMax H3 Community License (chủ máy quyết ngày 29/11/2026), kể cả nền tảng toàn cầu không chặn vùng — chủ máy chấp nhận rủi ro điều V.4 (loại trừ EU, Anh, Hàn Quốc, Mỹ): ghi rõ là do máy tạo, không mạo danh người hay thương hiệu; cho bên thứ ba dùng tính năng sinh (V.2/V.5) chưa thiết lập. [Hướng dẫn MiniMax-H3](docs/MINIMAX-H3.md) |
| `video-studio narrate` | video câm (hoặc cả một project, render trước) + lời dẫn → một MP4 hoàn chỉnh có giọng và nhạc nền tuỳ chọn, qua trạm giọng. |
| `video-studio preview` | Mở studio xem trước của HyperFrames cho một project — bằng **đúng bản đã ghim**, nên thứ bạn soi chính là thứ sẽ render. |
| `video-studio edit` | Cắt footage quay thật: bóc lời tại máy, gom cụm thành markdown đọc được, rồi dựng theo EDL kèm chỉnh màu, overlay, phụ đề và chuẩn âm lượng. Cache kiểm tra snapshot tạm của bytes nguồn và cài đặt ASR; mỗi lượt đều chép source vào ổ tạm, kể cả cache hit, nên vẫn tốn I/O. Nếu source lớn hơn một nửa dung lượng trống của ổ tạm, lệnh dừng với lỗi rõ ràng. Model/đường dẫn weights tùy biến được xem là chưa rõ và không dùng cache; batch có tên transcript bị trùng sẽ bị từ chối trước khi đổi output. Transcript cũ chưa có metadata cache sẽ được bóc lại. Helper chưng cất từ `video-use` (MIT); cũng gọi được bản upstream đã cài ở trạm. |
| `video-studio cleanup` | Đọc metadata video local, xem trước và áp dụng chỉnh sửa ROI theo thời gian (`delogo`, blur, che màu đặc hoặc crop cả khung); sau đó kiểm hash, timing, audio và geometry qua manifest. Dùng FFmpeg độc lập, không cần HyperFrames hay trạm. |
| `video-studio reference` | video mẫu → khung có PTS thật, lưới khung, transcript từ phụ đề gốc hoặc bóc lời tại máy, hồ sơ quyền `provenance.json`, kiểm tài sản; tải có cổng (mặc định chỉ in kế hoạch). Cổng là thủ tục chứ không chỉ một cờ: chỉ tải khi đã nêu đích danh URL, có hồ sơ nguồn hợp lệ với quyền đã duyệt kèm căn cứ ghi rõ, và file đích chưa tồn tại. |
| `video-studio export` / `import` | Đóng gói trạm thành zip và bung vào máy khác. `--personal` chỉ lấy tài sản của project (`projects/*/assets`) cộng đúng những thư mục bạn kể tên bằng `--include`; nháp, cache, venv và cây git không bao giờ vào gói. `import` mặc định **không đè**, có `--dry-run` và `--overwrite`. |
| `video-studio backup` / `migrate` / `update` | Zip cả trạm; chuyển trạm `embedded` ra ngoài repo; cập nhật bản clone (không bao giờ xoá gì). |
| `video-studio uninstall` | Chỉ gỡ thứ bộ cài đã đặt — liên kết repo → trạm, skill bản cũ đã chép (nếu chưa sửa), `.env` chưa điền, hook pre-commit của chính nó — và dời chúng vào nhật ký của trạm thay vì xoá. Trạm và mọi project giữ nguyên. `--dry-run` in kế hoạch. |

Với project tự dựng, `render --project-dir DIR --lib NAME --out OUT` khai thư viện chỉ xuất hiện
trong import JavaScript; `--lib-file NAME=PATH` chọn nguồn đã kiểm, không tự khai nhu cầu. Project
đã tự có đủ file module không cần khai. Cổng HTML kiểm URL script từ xa trực tiếp, base đổi hoặc
chưa rõ gốc, tập SVG bảo thủ và cấu trúc HTML chưa hỗ trợ. Literal `<!--` trong raw script (kể cả
chuỗi JavaScript), comment không chuẩn và marked section ngoài raw/RCDATA đều chưa hỗ trợ.
Template repo bị từ chối; project người dùng nhận cảnh báo và tắt tự dò, vẫn dùng được `--lib`
tường minh. Đây không phải parser HTML5 đầy đủ, bộ lọc làm sạch nội dung, công cụ quét JavaScript
hay sandbox mạng; font, ảnh và tài nguyên khác vẫn có thể dùng mạng. Xem
[hợp đồng runtime](docs/CONTRACT.md#thư-viện-runtime-libs) để biết tập SVG, comment được nhận và đầy đủ quy tắc.

Mọi lệnh theo một hợp đồng: mã `0` ok · `1` lỗi render/engine (chạy lại được) · `2` gọi hoặc
cấu hình sai · `3` thiếu trạm/công cụ; có `--json` thì dòng cuối stdout là một object JSON, log
người đọc ra stderr. Hợp đồng đầy đủ cho bên gọi: [docs/CONTRACT.md](docs/CONTRACT.md).

**Engine không có thương hiệu mặc định.** Spec phải khai `brand.a`, `brand.b`, `brand.site`;
thiếu là mã 2. Một mặc định im lặng ở chỗ này nghĩa là video của bạn mang tên người khác.

</details>

## Cài

**Nhờ agent cài giúp.** Dán nguyên văn yêu cầu dưới đây vào Claude Code, Codex hoặc Antigravity trên Windows hay macOS; agent làm theo [INSTALL.md](INSTALL.md) (hướng dẫn dành cho agent), hỏi bạn trước khi cài thêm gì, và báo lại từng dòng `doctor`:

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

**Hoặc tự cài:** [GUIDE.vi.md mục 3](GUIDE.vi.md#3-cài-tay) có lệnh đúng cho Windows và macOS, cài
vào venv nào, phần phụ và cách gỡ. `video-studio init` đặt trạm trong repo (`embedded`, khuyến
nghị) trừ khi máy đặt `OPCOS_WORKSPACES`, biến `WS_AGENT_VIDEO_STUDIO` hay lựa chọn đã ghi, hoặc bạn truyền
`--station`; luật đủ ở
[docs/WORKSPACE.md](docs/WORKSPACE.md).

## Tài liệu

- [Trang giới thiệu](https://ducnguyen.vn/agent-video-studio/) — nó làm gì, cài thế nào, quy tắc.
- [GUIDE.vi.md](GUIDE.vi.md) — cài tay trên Windows hoặc macOS (Node, ffmpeg, font, **cài vào venv nào**), bài mẫu nên dựng trước, và cách dùng hằng ngày.
- [docs/WORKSPACE.md](docs/WORKSPACE.md) — trạm, hai chế độ cài, thứ gì xoá được.
- [skills/video-routing/references/cli-guide.md](skills/video-routing/references/cli-guide.md) — agent lái trọn quy trình thế nào (thuộc skill `video-routing`).
- [docs/CONTRACT.md](docs/CONTRACT.md) — khuôn spec và hợp đồng gọi.
- [docs/THEME-LIBRARY.md](docs/THEME-LIBRARY.md) — thư viện layout + luật cứng khi render.
- [CHANGELOG.md](CHANGELOG.md) — mỗi bản phát hành đổi gì.

## Skill cho agent

[`video-routing`](skills/video-routing/SKILL.md) là cửa vào: một bảng tình huống dẫn mỗi yêu cầu tới đúng skill,
và reference [`storyboard-general.md`](skills/video-routing/references/storyboard-general.md) biến brief thành storyboard
theo từng cảnh, có lựa chọn hình, cue chuyển động, nguồn và chỉ dẫn bàn giao. Reference tra
`video-library`; storyboard là thiết kế, chưa phải bằng chứng video đã render.

[`video-kit`](skills/video-kit/SKILL.md) làm tập mới của một chuỗi video theo bộ mẫu (kit `vlog`, `real-estate`, `lyric`, `news`, `animated-film`, `tech-3d`), hoặc cho video làm một lần mượn đồ nghề. Kit `vlog` đưa lời thoại, clip thô và ý tưởng
của video giảng dạy hoặc kể chuyện (người dẫn hay avatar + quay màn hình + hoạt họa) thành storyboard
có mã mẫu, manifest tài nguyên và khung hình chính đã duyệt, dựa trên thư viện bố cục, hình, chữ động
và chuyển chế độ học từ video mẫu. Kit
[`animated-film`](skills/video-kit/references/animated-film.md) dựng phim hoạt hình 20–60 s
tỉ lệ 16:9 bằng HyperFrames theo một phong cách phim (`style: <slug>` từ `video-studio styles`),
kèm ba phim mẫu cùng nội dung `samples/news-mini` ở `skills/video-kit/assets/animated-film/examples/`:
`papercut-red` (Traditional Crafts — giấy cắt 2D SVG có lỗ `mask`, `gsap`), `dataviz` (Data & Maps —
đồ họa dữ liệu SVG và chữ HTML, `gsap`), và `lowpoly-island` (3D & Miniature — đảo 3D isometric
trực giao dùng `three` + `gsap`). Kit [`tech-3d`](skills/video-kit/references/tech-3d.md) là bộ đồ nghề three.js
cho phim 3D giải thích 20–360 s có lời kể: ánh sáng, chất liệu, máy quay, hình khớp từng từ, phụ đề, nhạc tổng hợp.
Câu chuyện, bối cảnh, nhân vật viết mới cho từng phim.

Mọi video mới bắt đầu bằng việc chọn một trong [ba mức tự do](skills/video-routing/references/creative-modes.md):
theo khuôn (chuỗi, kênh có thương hiệu), dựa khuôn (mặc định cho video làm một lần: mượn đồ nghề, tự nghĩ chuyện
và hình), hoặc tự do.

[Hướng dẫn nguồn hiệu ứng](skills/video-library/references/effect-sources.md#tiếp-nhận-nguồn-hiệu-ứng-mới)
chỉ nơi đặt reference, mã dùng lại và template mới, cùng cách ghi quyền và bằng chứng kiểm.
[Recipe GSAP core draw](skills/video-library/references/gsap-core-draw.md) hiện là một
preset candidate, chưa phải thư viện template GSAP hoàn chỉnh.

`skills/` có **32 skill**: mười một skill của chính repo này (`video-routing`, `video-edit`, `avatar-create`,
`video-cleanup`, `video-library`,
`video-kit`, `video-mimic`, `video-long-to-shorts`, `video-scene-generation`, `video-doodle`, [`infographic-production`](skills/infographic-production/SKILL.md)) và **21 skill chưng cất từ bộ skill hiện hành của HyperFrames**
(phẳng ở `skills/<tên>/`, nguồn ghi ở `upstream.json`). Bộ 21 này là bản **đã dịch sang tiếng Việt, rút gọn và biên tập lại** từ
`skills/<tên>/SKILL.md` của upstream tại một tag cụ thể — frontmatter giữ tiếng Anh vì đó là thứ
harness đọc để định tuyến. Không file nhị phân nào của upstream (font, nhạc, ảnh) được chép vào
đây, và thư mục `references/` của upstream cũng không. Bản nguồn đã ghim của từng skill nằm ở
[`upstream.json`](upstream.json); `video-studio doctor` đối chiếu sổ đó với cây trên đĩa.

Skill **không** được chép vào trạm. Mỗi skill nằm phẳng một cấp ở `skills/<tên>/SKILL.md`, và host
đọc qua manifest plugin (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` khai
`"skills": "./skills/"`). Cài plugin trong Claude Code là thấy đủ 32 skill dưới tên
`agent-video-studio:<tên>` (Codex, Antigravity: chưa kiểm); chưa cài thì bảo agent đọc `skills/video-routing/SKILL.md`. Repo không giữ bản chép skill thứ hai —
không `.claude/skills/`, không `.agents/skills/`. Trạm dựng bằng bản cũ còn bản chép cùng
`skills-lock.json`: `init --station DIR --migrate` **gỡ** chúng — bản cũ được lưu vào nhật ký của
lần init nên `init --undo` trả lại được.

## Quy tắc

Đây không phải lời khuyên. Chúng là lý do repo này dựng theo cách hiện tại, và là điều kiện để
dùng nó mà không gây rắc rối cho ai.

1. **Ghi công đúng nguồn, đúng giấy phép.** Bộ skill chưng cất từ HyperFrames mang giấy phép
   **Apache-2.0** kèm nghĩa vụ ghi chú "đã sửa" (§4(b)); bộ helper của `edit` chưng cất từ
   `video-use` mang giấy phép **MIT**; một skill của upstream còn kéo theo ghi công **MIT** cho
   `vtake-skills`. Cả ba ghi đầy đủ trong `NOTICE` kèm tag nguồn. **Gỡ ghi công là vi phạm giấy
   phép**, không phải một lựa chọn biên tập.
2. **Không phát hành lại tài sản của người khác.** Không font, không nhạc, không ảnh, không
   video của upstream được chép vào repo này — giấy phép từng file đó chưa kiểm được. Cái gì cần
   thì **gọi lúc chạy** và do người dùng tự cài.
3. **Thương hiệu phải khai, không có mặc định.** Spec thiếu `brand.a` / `brand.b` / `brand.site`
   là **mã thoát 2**. Một mặc định im lặng ở chỗ này nghĩa là video của bạn mang tên người khác,
   và bạn chỉ phát hiện ra sau khi đã đăng.
4. **Ghim bản, và chỉ báo chứ không tự nâng.** Engine luôn gọi qua
   `npx hyperframes@$HYPERFRAMES_VERSION`, không bao giờ `latest`. `doctor --check-updates` chỉ
   **báo** có bản mới; nâng hay không là quyết định của bạn, vì nâng engine là đổi thứ sẽ ra file.

Bộ test có cổng chặn tên khách hàng, tên thương hiệu riêng, tên profile giọng, đường dẫn máy và
biến môi trường trỏ thư mục người dùng — quét cả tài liệu lẫn trang giới thiệu, **miễn trừ theo số
đếm** chứ không miễn cả file.

## Tác giả

**Nguyễn Quang Đức** (Tobi) — nhà sáng lập, CEO KPIM và đồng sáng lập COMPA Class; chuyên gia Data/AI và giảng viên công nghệ tại Việt Nam.

Website: https://ducnguyen.vn · GitHub: [@ducnguyen221](https://github.com/ducnguyen221) · Liên hệ: ducnguyen.ams@gmail.com

## Giấy phép

MIT cho mã của repo này (xem `LICENSE`). Thành phần bên thứ ba được gọi lúc chạy giữ giấy phép
của chính chúng — xem `NOTICE`.

## Ghi công

Snapshot nguồn và trạng thái áp dụng nằm trong [`upstream.json`](upstream.json). Các nguồn ý
tưởng FlowKit/Hypit có [quy trình cập nhật](docs/UPSTREAM-UPDATES.md): so baseline đã ghim với
candidate, map về skill hiện có, review và kiểm trước khi nhận thay đổi. Đây là bảo trì thủ
công; `doctor --check-updates` không theo dõi hai repo này.

- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) — engine render.
- [video-use](https://github.com/browser-use/video-use) (MIT) — phương pháp cắt footage mà bộ
  helper của `edit` chưng cất từ đó.
