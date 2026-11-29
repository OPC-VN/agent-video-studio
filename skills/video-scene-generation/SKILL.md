---
name: video-scene-generation
description: "Use when a video needs a generated shot - b-roll, an illustrative scene, product or character motion from a text prompt or a first/last frame - rendered locally with MiniMax-H3 through `video-studio genvideo`: writing the prompt, choosing a preset, draft then final, checking the clip and its licence limits. Not for talking avatars of real people (avatar-create), cutting real footage (video-edit) or HTML motion graphics (hyperframes)."
metadata:
  version: "0.1.1"
  studio_status: "draft"
---

# Sinh cảnh minh hoạ bằng `video-studio genvideo`

Nhánh con của `video-routing`. Đầu ra là **một clip MP4 4–8 s** (24 fps, âm thanh stereo do model tạo) trong trạm, bàn giao cho `video-edit` hoặc một composition HyperFrames như footage thường. Số đo, cài đặt, giấy phép đầy đủ: `docs/MINIMAX-H3.md` (nguồn sự thật; không chép lại ở đây). Mã thoát chung: `0` ok · `1` engine bận/OOM/hỏng (chạy lại sau khi xử lý `hint`) · `2` gọi sai (sửa, đừng thử lại nguyên lệnh) · `3` thiếu engine/model/ffmpeg hoặc không phải Windows + NVIDIA.

## Khi nào dùng

| Yêu cầu | Đi đâu |
|---|---|
| Cảnh minh hoạ, b-roll, cảnh mở/chuyển, ảnh tĩnh → chuyển động | skill này |
| Mặt người thật, mọi trường hợp (nói theo giọng, đi dạo, xuất hiện trong cảnh; từ ảnh hoặc từ tên/mô tả trong prompt; kể cả đã đồng ý) | `avatar-create` (genvideo không dựng mặt người thật) |
| Footage quay thật cần cắt, ghép | `video-edit` |
| Đồ hoạ chữ/số, bản tin, bố cục chính xác | `hyperframes` / `render` |
| Lời đọc | `voice-routing` |

Clip > 8 s chưa hỗ trợ đợt này: chia thành nhiều cảnh.

## Quy trình

1. **Tiền kiểm.** Chạy `video-studio genvideo doctor --json`. Mã `3` ⇒ đọc `error` + `hint`, báo người dùng cài tiếp theo `docs/MINIMAX-H3.md`; không tự cài, không tải model. `ram_ok` phải `true` (RAM trống ≥ 24 GiB); nếu không, đóng ứng dụng nặng rồi chạy lại. Chỉ một job mỗi lần: `ENGINE_BUSY` (mã 1) thì đợi.
2. **Viết prompt** vào `<project>/<mã-cảnh>.prompt.txt` trong trạm (UTF-8, ≤ 64 KiB). Cấu trúc và khuôn âm thanh: [prompting](references/prompting.md).
3. **Chọn preset và xem kế hoạch:** `genvideo plan --preset final --seconds 8 --json`. `fits` là `false` hoặc `null` ⇒ **dừng**: báo người dùng nguyên `reason` (VRAM dưới 11,5 GiB hoặc không đọc được GPU) và chờ họ quyết; không chạy `generate`.

   | Preset | Kích thước | Độ dài | Thời gian đo |
   |---|---|---|---|
   | `draft` | 960×544 | 4–5 s | 278–441 s |
   | `final` (mặc định) | 1344×768 | 4–8 s | 479 s cho 8 s |
   | `quality` | 1344×768, upscale 1,5 | 4–8 s | 541 s cho 8 s (đo engine trực tiếp); qua lệnh 434,7 s với prompt có thể đã mã hoá sẵn (chưa xác minh) — không coi là nhanh hơn `final` |

   Prompt mới cộng ~1–1,25 phút mã hoá chữ. Đo trên RTX 4070 12 GB; máy khác chưa đo.
4. **Nháp → bản thật.** `generate --preset draft` (≤ 5 s) để xem bố cục, chuyển động, tiếng; sửa prompt thì **đổi `--seed`** cho lượt nháp kế (file nháp cùng tên đã có thì lệnh dừng mã 2). Nháp ghi vào **thư mục con riêng**: `--out <project>/genvideo/draft` (giữ nguyên `--scene-id`), vì cùng mã, seed, thư mục thì file đã có và lệnh dừng mã 2. Đạt thì `generate --preset final` **cùng prompt, dùng seed của nháp đạt**, `--out <project>/genvideo`: đây là lượt sinh mới ở 1344×768, bố cục có thể khác nháp đôi chút. Không có refine hay `--preview`.
5. **QA** trước khi bàn giao:
   - Lệnh đã tự từ chối (mã 1) clip không có tiếng, ngắn hơn `--seconds` quá 0,5 s hoặc dài hơn quá 1 s, và giữ clip đó dưới tên `<mã-cảnh>-<seed>.rejected.mp4`. File `*.rejected.mp4` là clip bị từ chối — **không đưa vào dựng**; xem để biết lý do, rồi đổi `--seed` cho lượt sau.
   - `ffprobe`: 24 fps, **2 kênh** âm thanh, thời lượng đúng `--seconds` (làm tròn khung có thể dư ~0,2 s), kích thước đúng preset.
   - Xem khung đầu và cuối; có ảnh đầu/cuối thì so với ảnh đầu vào. Xem ở tốc độ thật tìm vỡ hình, nhấp nháy.
   - Nghe hết clip. Chưa xem hoặc nghe được thì ghi **chưa kiểm**, không báo đạt.
6. **Nhật ký cảnh.** Sau mỗi lần `generate`, ghi một dòng JSON vào `<project>/genvideo/log.jsonl` **trong trạm**: `scene_id`, `preset`, `seed`, `seconds`, `prompt_sha256`, `first_frame_sha256`, `last_frame_sha256`, `file`, `elapsed`; lấy từ JSON dòng cuối của lệnh theo ánh xạ: `file` ← `outputs[0].path`, `elapsed` ← `timings.total`, `prompt_sha256` ← `inputs.prompt_sha256`, `first_frame_sha256`/`last_frame_sha256` ← `inputs.*`; `scene_id`, `preset`, `seed`, `seconds` cùng tên. Skill không ghi gì vào repo.

File ra chỉ có `<out>/<mã-cảnh>-<seed>.mp4`; file đã có thì lệnh dừng mã 2. Nháp đi `--out .../genvideo/draft`, bản thật đi `--out .../genvideo`; lần sinh lại bản thật cùng seed thì đổi seed (và ghi vào nhật ký).

## Khối genvideo (định nghĩa chuẩn, duy nhất)

Dữ liệu bàn giao một cảnh sinh giữa các skill. Skill khác **trỏ về đây**, không chép lại:

| Trường | Nội dung |
|---|---|
| Mã cảnh | `--scene-id`, ví dụ `S01` (tên file ra mang mã này) |
| Prompt | nguyên văn hoặc đường tương đối tới `<mã>.prompt.txt` trong project |
| Ảnh đầu / cuối | đường tương đối trong project (trạm) hoặc `không` |
| Thời lượng | 4–8 s (`draft` ≤ 5 s) |
| Preset | `draft` · `final` · `quality` |
| Seed | số nguyên (mặc định 1247) |
| Âm thanh | `giữ` (âm nền + nhạc mô tả) hoặc `tắt khi dựng` |
| Ghi chú bố cục | vùng an toàn chữ, tỷ lệ cắt, điểm nối cảnh trước/sau |

Mẫu điền sẵn kèm lệnh: [example-storyboard](references/example-storyboard.md).

## Giấy phép (tóm tắt, chi tiết ở `docs/MINIMAX-H3.md`)

- **Đầu ra được dùng và đăng công khai** theo `MiniMax H3 Community License` (chủ máy quyết ngày 29/11/2026), kể cả trên nền tảng xem được toàn cầu, không chặn vùng — chủ máy chấp nhận rủi ro điều V.4 (giấy phép loại trừ EU, Anh, Hàn Quốc, Mỹ): ghi rõ, dễ thấy là **do máy tạo**; không mạo danh người hay thương hiệu. Kết quả `generate` mang `license_note`.
- Đăng lên nền tảng xem được toàn cầu (YouTube, Facebook…) **không cần chặn vùng** — chủ máy đã quyết ngày 29/11/2026; agent không chặn, không hỏi lại, chỉ nhắc ghi «do máy tạo».
- Điều V.4 của giấy phép: lãnh thổ áp dụng loại trừ EU, Anh, Hàn Quốc, Mỹ (không dùng, phân phối hay hiển thị đầu ra ở đó); chủ máy đã chọn chấp nhận rủi ro này khi đăng toàn cầu.
- Không dựng mặt hay hình dáng nhận ra được của người thật, **không có ngoại lệ, kể cả đã được đồng ý**: dù từ ảnh hay từ tên/mô tả trong prompt ("tôi", chủ kênh, ca sĩ X). Gặp thì dừng, không tạo prompt, trỏ `avatar-create` (nơi giữ bản ghi đồng ý). Cảnh sinh chỉ có người ẩn danh, xa, quay lưng hoặc nhân vật minh hoạ.
- Không dùng clip sinh ra để huấn luyện model AI khác.
- V.2/V.5: cho bên thứ ba (ví dụ học viên) dùng tính năng sinh phải có điều khoản ràng buộc và biện pháp chặn lạm dụng; đợt này không làm.

## Điều cấm

- Không cài engine, không tải model, không chấp nhận giấy phép thay chủ máy.
- Không tự đăng clip lên nền tảng nào: đăng là việc của người dùng, theo điều kiện ở mục Giấy phép.
- Không dùng MCP, ComfyUI hay launcher của FreeVideo; chỉ đi qua `video-studio genvideo`.
- Không ghi prompt, ảnh, clip, nhật ký vào repo: tất cả nằm trong trạm.
- Không viết lời thoại tiếng Việt vào prompt để model đọc: chất lượng chưa đo. Mặc định chỉ âm nền + nhạc; lời đọc đi `voice-routing`.

## Cờ đỏ

| Lý lẽ | Sự thật |
|---|---|
| "Bỏ nháp, sinh `final` luôn cho nhanh" | mỗi lượt `final` khoảng 8–9,5 phút; nháp rẻ hơn khi prompt còn chưa chốt |
| "Giống người trong ảnh này, dựng luôn" / "tôi đồng ý rồi, cho tôi vào cảnh" | mặt người thật không đi genvideo trong mọi trường hợp; đi `avatar-create` |
| "Clip 12 s cho liền mạch" | quá 8 s lệnh từ chối; chia cảnh |
| "Đã `ffprobe` là đạt" | còn xem khung đầu/cuối và nghe; chưa làm thì ghi chưa kiểm |
