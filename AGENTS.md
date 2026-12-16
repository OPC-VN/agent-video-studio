# AGENTS.md — Agent Video Studio

> File hướng dẫn CHUẨN cho mọi AI agent (Claude Code · Codex · Google Antigravity · bất kỳ công cụ nào
> đọc AGENTS.md). `.claude/CLAUDE.md` (một dòng `@../AGENTS.md`) và `GEMINI.md` chỉ là con trỏ về file
> này — sửa Ở ĐÂY.

## 0. Ranh giới mã nguồn và dữ liệu

**Engine, template, skill và script chạy từ repo này. Dữ liệu riêng nằm ở trạm.** Mọi lệnh tìm trạm
theo cùng một thứ tự (chi tiết `docs/WORKSPACE.md`, mục «Thứ tự tìm trạm»): `--station` → biến
`WS_AGENT_VIDEO_STUDIO` → pháp nhân được chọn → tên cũ `VIDEO_STATION`, `VIDEO_ROOT` (đang bỏ dần;
trỏ tới thư mục đã mất thì `video-studio` dừng `WS_STALE_LEGACY_ENV`) → `studio.local.json` do `video-studio init`
ghi → trạm OpcOS (bộ phân giải dùng chung) → `workspaces/` ngay trong checkout Git (Git bỏ qua cả
thư mục). Không có trạm nào được đoán. Chưa biết trạm ở đâu thì chạy `video-studio doctor` hoặc
`python scripts/station_resolve.py root`.

`workspaces/` là dữ liệu riêng dù nằm trong checkout: không commit, không đóng gói, không chia sẻ.
`.gitignore` không ngăn được `git add -f`; chế độ trạm trong repo còn có hook `pre-commit` chặn lần
nữa. Không đưa tên thương hiệu hay khách hàng thật, profile giọng thật, đường dẫn máy hoặc token
vào phần mã được Git theo dõi — `tests/test_no_identity_leak.py` bắt những thứ đó.

**Agent chỉ ghi vào phần mã được Git theo dõi khi sửa code / tài liệu / test của chính repo.**
Mọi thứ khác đi vào trạm: project đang dựng, spec và `brand.json` thật, footage, nháp, file render.

Skill: nguồn DUY NHẤT là `skills/` trong repo, và skill **không** được chép vào trạm. Host thấy
skill qua manifest plugin (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` khai
`"skills": "./skills/"`); Antigravity qua bộ cài OpcOS. Skill phẳng một cấp `skills/<tên>/SKILL.md`;
không tạo `.claude/skills/`, `.agents/skills/` hay bản chép skill nào khác. Trạm đời cũ còn bản chép
thì `video-studio init --station DIR --migrate` gỡ chúng (có nhật ký, `--undo` trả về).

Skill chính: `video-routing` là cửa vào của mọi việc làm video — giữ quy trình đầu-cuối và bảng
tình huống chỉ việc nào đi skill nào; `video-mimic` học theo video mẫu của người khác (học cấu trúc,
nhịp, hiệu ứng để dựng lại bằng nội dung của mình, không sao chép tư liệu); `video-library` là thư viện
thành phần nhỏ (layout, thẻ motion, hiệu ứng, preset chữ, nét mực, lớp phủ ảnh) để tìm trước khi tự
sáng tác; `video-kit` làm tập mới của một chuỗi theo bộ mẫu (kit `vlog`, `real-estate`, `lyric`, `news`:
đọc kit, lấy tài sản tập cũ ở trạm, dựng bằng engine kit chỉ định). Skill tự viết mới đặt tên bắt đầu bằng `video-`; bộ video theo
nhóm nội dung hay theo chuỗi là kit (một reference), không phải skill riêng; skill engine giữ tên
upstream. Thêm skill mới thì thêm dòng vào bảng tình huống của `video-routing` — quên là
`tests/test_routing_table.py` đỏ.

## 1. Repo này là gì

**Agent Video Studio** = engine dựng video quanh [HyperFrames](https://github.com/heygen-com/hyperframes)
(HTML/CSS/GSAP → MP4) đóng gói thành một package Python với một lệnh, `video-studio`, cộng các skill chưng cất
cho agent. Bản tin 16:9 + short 9:16 từ một spec JSON, lồng tiếng qua repo giọng
`agent-voice-studio` (tuỳ chọn, cùng venv).

```
agent-video-studio/
├─ video_studio/          package: CLI, trạm, doctor, render, edit, narrate, uninstall
│  └─ templates/news/        họ template bản tin (news, news-weekly, topstory, repo-today)
├─ skills/                32 skill (11 của repo + 21 chưng cất từ HyperFrames, ghi nguồn ở `upstream.json`) (số đếm: `python scripts/skill_counts.py --check`)
├─ templates/             seed project HyperFrames + cây mẫu của một trạm mới
├─ samples/news-mini/     bài mẫu + kết quả kỳ vọng (EXPECTED.md)
├─ scripts/               vỏ tiện ích (.ps1 cho Windows, .sh cho macOS)
├─ tests/ · .github/      pytest, CI Windows + macOS
├─ docs/                  tài liệu + trang giới thiệu (GitHub Pages)
├─ .claude-plugin/ · .codex-plugin/   manifest plugin
└─ workspaces/            trạm mặc định — Git bỏ qua toàn bộ
```

## 2. Cài đặt và việc đầu tiên

**Cài đặt do AI agent thực hiện:** làm đúng và đủ theo [`INSTALL.md`](INSTALL.md) — hỏi người dùng
trước khi cài phần mềm hoặc cần quyền admin, không đổi chính sách máy, không đọc bí mật. Người tự
cài: [`GUIDE.vi.md`](GUIDE.vi.md#3-cài-tay). Việc đầu tiên sau khi cài: `video-studio doctor`, rồi bài
mẫu `samples/news-mini/` nếu máy có đủ công cụ render.

## 3. Luật khi dựng video (luật CỨNG)

1. **Chọn skill trước khi làm:** đọc `skills/video-routing/SKILL.md` — nó chỉ việc nào dùng skill
   nào (template bản tin, chỉnh footage, bố cục HyperFrames).
2. **Thương hiệu bắt buộc khai trong spec** (`brand.a`, `brand.b`, `brand.site`). Engine không có
   thương hiệu mặc định; thiếu là mã 2. Đừng bịa brand — hỏi người dùng.
3. **HyperFrames luôn là bản cụ thể** (`x.y.z`), không bao giờ `latest`/`^`/`~`. Nâng bản là việc
   có chủ đích sau render hồi quy; `doctor --check-updates` chỉ báo.
4. **Render qua `video-studio render`**, không gọi `npx hyperframes` tự chế: lệnh đó ghim bản, thử
   lại, và in stderr của engine khi hỏng.
5. **Đọc mã thoát, không đọc chữ:** `0` ok · `1` render/engine hỏng (thử lại được) · `2` gọi hoặc
   cấu hình sai (sửa, đừng thử lại) · `3` thiếu trạm/công cụ (cài tiếp). Với `--json`, dòng cuối
   stdout là một object JSON. Chi tiết: [`docs/CONTRACT.md`](docs/CONTRACT.md).
6. **File ra chỉ nằm trong `--out`;** tên file trong spec là tên trần, không phải đường dẫn.
7. **`NOT_CHECKED` không phải PASS.** Doctor không tự render; chỉ một lần render thật chứng minh
   được cả chuỗi.

## 4. Quy ước khi sửa mã repo này

- Python ≥ 3.10, lõi chỉ dùng thư viện chuẩn. Chạy `python -m pytest -q` trước commit; test không
  cần Node, ffmpeg, mạng hay repo giọng, và tự cô lập `HOME` khỏi trạm thật.
- **Chạy được như nhau trên Windows và macOS:** đường dẫn qua `os.path`/`pathlib`, không đường
  tuyệt đối kiểu `C:\`, không `cmd /c`, không nối `.exe` cứng; tiến trình con luôn là argv list,
  không bao giờ chạy qua shell (`tests/test_repo_gates.py` chặn).
- Mọi đường dẫn trạm / engine đi qua `video_studio/_env.py`; không đọc biến môi trường rải rác.
- `.ps1` giữ UTF-8 **có BOM** + CRLF (PowerShell 5.1 đọc tiếng Việt); mọi file khác LF.
- `README.md` là bản tiếng Anh chuẩn; sửa nó thì sửa `README.vi.md` **trong cùng commit**. Skill:
  frontmatter tiếng Anh (thứ host đọc để định tuyến), thân tiếng Việt.
- Skill chưng cất từ upstream: đổi nội dung thì cập nhật hash trong `upstream.json`; job CI
  `upstream` so với manifest upstream thật.
- Đổi phiên bản: năm chỗ cùng lúc (`pyproject.toml`, `video_studio/__init__.py`, ba manifest
  plugin) và mục tương ứng trong `CHANGELOG.md` — `tests/test_version_sync.py` kiểm.

## 5. File nào host nào đọc

| Host | File hướng dẫn | Skill | Ghi chú |
|---|---|---|---|
| Claude Code | `.claude/CLAUDE.md` (`@../AGENTS.md`) → trỏ về đây | plugin (manifest) → `skills/` | [GUIDE.vi.md › Claude Code](GUIDE.vi.md#claude-code) |
| Codex CLI / desktop | `AGENTS.md` (file này) | plugin (manifest) → `skills/` | [GUIDE.vi.md › Codex](GUIDE.vi.md#codex) |
| Antigravity | `GEMINI.md` → trỏ về đây | bộ cài OpcOS → `skills/` | [GUIDE.vi.md › Antigravity](GUIDE.vi.md#google-antigravity) |
| Claude Desktop (tab chat) | — | — | Không chạy được lệnh; [GUIDE.vi.md › Claude Desktop](GUIDE.vi.md#claude-desktop-tab-chat) |
