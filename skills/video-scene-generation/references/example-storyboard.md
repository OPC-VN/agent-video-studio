# Storyboard mẫu: hai cảnh sinh

Ví dụ trung tính, mỗi cảnh một **khối genvideo** (định nghĩa ở [SKILL.md](../SKILL.md)). Mọi đường dẫn tương đối trong project của trạm; `<project>` là thư mục project đó.

## S01 — Chợ nổi buổi sáng (chữ → video)

| Trường | Nội dung |
|---|---|
| Mã cảnh | `S01` |
| Prompt | `S01.prompt.txt` (nguyên văn bên dưới) |
| Ảnh đầu / cuối | không |
| Thời lượng | 8 s |
| Preset | `final` |
| Seed | 1247 |
| Âm thanh | giữ (âm nền + nhạc mô tả) |
| Ghi chú bố cục | cảnh mở; chừa nửa dưới khung cho tiêu đề |

```
A slow aerial drone shot glides over a floating market on a wide river in the Mekong Delta at sunrise. Wooden boats loaded with pineapples, watermelons and dragon fruit drift past each other, vendors in conical hats pass fruit between boats. Golden light reflects on the brown water, light mist over palm trees on the banks. Realistic documentary style, warm colors, gentle camera movement.

overall_soundscape: Lapping water, distant boat engines, soft chatter of vendors, birds in the trees.

non_diegetic_music: A calm traditional zither melody.
```

Nháp trước (ra `<project>/genvideo/draft/S01-1247.mp4`), đạt rồi chạy bản thật:

```
video-studio genvideo generate --scene-id S01 --seed 1247 --preset draft --seconds 5 --prompt-file <project>/S01.prompt.txt --out <project>/genvideo/draft --json
```

Bản thật:

```
video-studio genvideo generate --scene-id S01 --seed 1247 --preset final --seconds 8 --prompt-file <project>/S01.prompt.txt --out <project>/genvideo --json
```

File ra: `<project>/genvideo/S01-1247.mp4`.

## S02 — Ruộng bậc thang (ảnh → video)

| Trường | Nội dung |
|---|---|
| Mã cảnh | `S02` |
| Prompt | `S02.prompt.txt`: tiếp nối ảnh đầu, ruộng bậc thang buổi sớm, máy quay tiến chậm (bản đầy đủ nằm trong trạm) |
| Ảnh đầu / cuối | đầu `S02-first.png`; cuối không |
| Thời lượng | 5 s |
| Preset | `final` |
| Seed | 1247 |
| Âm thanh | giữ |
| Ghi chú bố cục | nối từ S01 bằng cắt thẳng; khung đầu giữ đúng ảnh |

Lệnh:

```
video-studio genvideo generate --scene-id S02 --seed 1247 --preset final --seconds 5 --prompt-file <project>/S02.prompt.txt --first-frame <project>/S02-first.png --out <project>/genvideo --json
```

File ra: `<project>/genvideo/S02-1247.mp4`.

## Nhật ký

Mỗi lần chạy, một dòng vào `<project>/genvideo/log.jsonl` (trong trạm), lấy từ JSON dòng cuối của lệnh: `scene_id`, `preset`, `seed`, `seconds`, `prompt_sha256`, `first_frame_sha256`, `last_frame_sha256`, `file`, `elapsed`.
