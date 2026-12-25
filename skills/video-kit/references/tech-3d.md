# Kit `tech-3d` — phim 3D giải thích có lời kể

Lấy đường `<ô library>` bằng `python "<gốc plugin>/scripts/station_resolve.py" slot library`.

**Khi nào dùng:** phim 3D 20–360 s giải thích một khái niệm (công nghệ, khoa học, kinh tế, xã hội) bằng vật thể và không gian, có lời kể. **Kit là đồ nghề, không phải khuôn phim:** cho sẵn ánh sáng, chất liệu, máy quay, hậu kỳ, khớp hình với từng từ, phụ đề, âm thanh. Câu chuyện, bối cảnh, nhân vật, số cảnh, nhịp do bạn nghĩ mới cho từng đề bài. **Engine:** `hyperframes` + `three` + `gsap`.

## Mục lục

- [Ba tầng của một phim](#ba-tầng-của-một-phim)
- [Đường đi](#đường-đi)
- [Đồ nghề](#đồ-nghề)
- [Bẫy đã gặp](#bẫy-đã-gặp)
- [1. Nguồn gốc và quyền](#1-nguồn-gốc-và-quyền)
- [2. Bất biến sáng tạo](#2-bất-biến-sáng-tạo)
- [3. Hợp đồng câu chuyện và thay thế](#3-hợp-đồng-câu-chuyện-và-thay-thế)
- [4. Thời gian và khung hình](#4-thời-gian-và-khung-hình)
- [5. Yêu cầu vật liệu](#5-yêu-cầu-vật-liệu)
- [6. Kiểm duyệt](#6-kiểm-duyệt)
- [7. Tập cũ và tài sản kế thừa](#7-tập-cũ-và-tài-sản-kế-thừa)

## Ba tầng của một phim

| Tầng | Gồm | Tệp |
|---|---|---|
| 1. Giữ cố định | bộ vẽ, hậu kỳ, khớp từ, phụ đề, cách đăng ký timeline | `engine.js`, `film.js`, `index.html` |
| 2. Để tự do | ẩn dụ, bối cảnh, nhân vật, màu, máy quay, số cảnh, chuyển cảnh | `scenes.js` viết mới cho từng phim; `cast.js` tuỳ chọn |
| 3. Thủ tục tối thiểu | kịch bản → bảng ảnh tĩnh → render một bản | `storyboard.md`, `script.json`, các lệnh dưới |

Phim cần thứ `engine.js` chưa có (nước, vải, khói, bản đồ, nét vẽ tay): viết ngay trong `scenes.js` bằng `T` (three.js). Sửa tầng 1 của bản chép trong project cũng được khi hình cần; chỉ giữ hai điều: khung hình là hàm thuần của `t`, và timeline được trả về ngay.

## Đường đi

`KIT` là `<gốc plugin>/skills/video-kit`, `P` là thư mục project trong ô `projects` của trạm. `mix.py` cần `numpy`; `timeline.py --voice` cần `faster-whisper`.

1. **Nghĩ** theo [creative-modes.md](../../video-routing/references/creative-modes.md) (mức mặc định: Dựa khuôn), điền [storyboard.md](../assets/tech-3d/storyboard.md). Làm trước khi mở `scenes.js` mẫu: xem mẫu trước dễ kéo ý tưởng về cái bàn và kệ hàng của nó.
2. **Tạo project:** `python KIT/scripts/tech-3d/new_project.py P` (tải font 125 KB bản ghim từ Google Fonts, báo người dùng trước; `--font <tệp .ttf>` nếu không có mạng). Viết `script.json` (câu, cảnh, cụm giữ liền ở phụ đề).
3. **Mốc nháp:** `python KIT/scripts/tech-3d/timeline.py P`. Chưa cần giọng. Ước tính nghiêng về dài: một phim đo được 67,7 s nháp so với 58,9 s giọng thật, nên đừng cắt lời chỉ vì bản nháp dài. Lời đã chốt thì làm bước 5 ngay để khỏi chỉnh nhịp hai lần.
4. **Viết `scenes.js`**, rồi chụp **bảng ảnh tĩnh:** `python KIT/scripts/tech-3d/stills.py P --out <thư mục> --every 3`. Tám ảnh mất chừng 10–20 giây. Tự xem, sửa, chụp lại tới khi mỗi ảnh tự kể được ý của nó. **Gửi bảng ảnh cho người dùng duyệt** trước bước đắt.
5. **Giọng:** qua `voice-routing` của `agent-voice-studio`, mỗi câu một tệp `<mã câu>.wav`. Chạy `timeline.py P --voice <thư mục giọng>`: mốc từ thật thay mốc nháp, mọi hình gắn vào từ tự dời theo. Câu bị cảnh báo thì nghe lại. Lệnh giọng chạy từ gốc `agent-voice-studio`, bằng Python của engine giọng (`voice-studio doctor` chỉ chỗ); mỗi lần gọi nạp lại mô hình, 9 câu mất khoảng 3 phút rưỡi.
6. **Âm:** viết `sound.json` (mẫu ở đầu tệp `mix.py`), chạy `python KIT/scripts/tech-3d/mix.py P --voice <thư mục giọng>`. Lệnh tự gắn thẻ âm thanh vào `index.html`; đổi mốc thời gian thì chạy lại.
7. **Render một bản hoàn chỉnh:** `video-studio render --project-dir P --lib gsap --lib three --out <thư mục>`. Tệp ra mang tên thư mục `P`. Đọc mã thoát. Xem trọn, sửa, render lại nếu cần; không làm ba bản nháp khi người dùng không yêu cầu.

## Đồ nghề

Tất cả nhập từ `./engine.js`, riêng `film` từ `./film.js`.

| Nhóm | Hàm |
|---|---|
| Nhịp | `seg(t, bắt đầu, dài)` 0→1 êm · `pop` có nảy · `smooth`, `mix`, `clamp` · `along(điểm, k)` · `rnd(i)` thay cho số ngẫu nhiên |
| Khớp lời | `word("l3", "kệ")` giây đọc từ đó · `lineStart`, `lineEnd` · `loudness(mã câu, t)` để nhép miệng |
| Chất liệu | `mat(màu, {…})` nhựa bóng nhẹ · `glow(màu, độ sáng)` · `glass()` |
| Hình khối | `box` bo cạnh · `cylinder` · `sphere` · `capsule` · `torus` · `lathe` · `add`, `group`, `scale` · `many(cha, hình, chất liệu, n, hàm)` cho đám đông |
| Mặt chữ | `drawing(w, h, vẽ)` → `panel(…)` · `text` |
| Phim trường | `stage({horizon, zenith, floor, halo, haloPower, key, keyPower, fogNear, fogFar, env, …})` → `.aim(x)` dời bóng đổ, `.lamp(…)`, `.sky`, `.floor`, `.dust` |
| Máy quay | `fly(t, [[giây, x,y,z, nhìn x,y,z, góc], …])` · `FX.dof`, `FX.bloom`, `FX.exposure`, `FX.focus` |
| Chữ phủ | `title` · `label(điểm 3D, chữ, k)` · `chip` · `source` dòng nguồn · `ctx` để tự vẽ 2D |

Mỗi cảnh là hàm trả `{ scene, act(t), overlay(t) }`. `film(cảnh, {transition, accent, speakers})` nối cảnh; `transition` nhận `iris`, `fade`, `cut` hoặc hàm tự viết, dùng chung cho mọi chỗ nối. Mặc định hợp phim nền tối: nền sáng thì dùng `chip` thay `title`; cảnh vũ trụ thì ẩn `floor`, đặt `haloPower: 0`, tự vẽ sao. `cast.js` có `person` và `orb`, chỉ dùng khi chuyện thật sự cần.

## Bẫy đã gặp

| Thấy | Vì sao, làm gì |
|---|---|
| Mọi khung giống hệt nhau hoặc đen | timeline đăng ký muộn (`await` trước khi gán `window.__timelines`): đăng ký ngay, nạp font sau |
| Phim không tiếng dù có `<audio>` | thẻ thiếu `id`, hoặc thiếu `data-start`, `data-duration`: để `mix.py` gắn, đừng gõ tay. Thẻ nằm trong chú thích HTML vẫn bị bộ kiểm đọc |
| Chữ có dấu trông lệch nét | thiếu tệp font: font engine tự tải không có bộ chữ Việt. Tạo project bằng `new_project.py` |
| `render` trả mã 2 vì cảnh báo của three | `PCFSoftShadowMap` đã bị bỏ: giữ `PCFShadowMap` |
| Ảnh tĩnh đẹp mà `render` trả mã 2 vì shader tự viết | bộ dịch shader của Windows cảnh báo (X4000) khi lấy `vec4` theo chỉ số trong vòng lặp: dùng `uniform float a[4]`. `stills.py` không bắt lỗi này |
| Nhãn đè lên vật hoặc nhãn khác | `label` chỉ tự tránh mép khung và phụ đề: chỉnh `dx`, `dy` theo bảng ảnh |
| Màu vàng cháy thành trắng | hậu kỳ đẩy sáng: dùng cam đậm `#ff8f12` để ra hổ phách |
| Khối lạ ở khung đầu | vật chưa tới giờ vẫn hiện: đặt `scale(vật, 0)` trước mốc của nó |
| Vật chính bị nhoè | `fly` lấy nét ở điểm nhìn: nhìn vào vật, hoặc giảm `FX.dof` |
| Cảnh rộng mất bóng đổ | bóng chỉ phủ quanh `aim`: gọi `s.aim(x)` theo máy quay |
| Máy quay nhảy cóc | hai khoá `fly` cách nhau hơn 20 đơn vị theo x thành lia nhoè có chủ ý: thêm khoá giữa nếu muốn đi liền |

## 1. Nguồn gốc và quyền

- Mã của kit tự viết cho repo này. Nhạc và tiếng động do `mix.py` tổng hợp, không có mẫu âm thanh của ai.
- Font Quicksand theo SIL Open Font License 1.1; repo không phân phối font, `new_project.py` tải tệp font kèm `OFL.txt` vào project. Đổi font: `--font`, tên họ font giữ nguyên trong mã, ghi giấy phép font mới vào storyboard.
- Số liệu, sự kiện, phát ngôn: có nguồn trong storyboard và dòng `source(…)` trên hình; dự báo phải nói là dự báo. Người thật, giọng thật: chỉ khi có lời đồng ý ghi trong hồ sơ.

## 2. Bất biến sáng tạo

Với phim làm một lần, kit chỉ giữ chất lượng kỹ thuật ở tầng 1. Ẩn dụ, bối cảnh, bảng màu, nhân vật **phải khác** phim mẫu và các phim gần đây trong `episodes.jsonl`. Với một chuỗi, người dùng chọn thứ giữ qua các tập (bảng màu, nhân vật, kiểu chuyển cảnh, giọng) và ghi ở `kit.local.json`.

## 3. Hợp đồng câu chuyện và thay thế

Một phim = một câu người xem phải hiểu. Mỗi cảnh thêm đúng một bước hiểu; hình đổi đúng lúc lời nói tới nó.

| Chỗ thay | Tệp | Giới hạn |
|---|---|---|
| cảnh, vật thể, máy quay | `assets/scenes.js` | viết mới; hàm thuần của `t` |
| lời, thứ tự cảnh | `script.json` → `timeline.py` | câu của một cảnh liền nhau; không sửa tay `timeline.js` |
| nhạc, tiếng động | `sound.json` | cảnh hoặc từ có thật trong `timeline.js` |
| màu, ánh sáng | tham số `stage(…)`, hằng số đầu `scenes.js` | một màu một nghĩa, giữ suốt phim |

## 4. Thời gian và khung hình

16:9, 1920 × 1080, 30 fps, 20–360 s. Bản 9:16 chưa làm: cỡ khung nằm cứng trong `engine.js`. Độ dài phim do `timeline.py` ghi vào `data-duration`.

Thời gian render theo đường chuẩn, đo trên GPU tích hợp Intel UHD 770: phim mẫu 25,7 s mất khoảng 100 s (hai lượt chạy cùng lúc); 3 s của một phim nhiều vật thể hơn mất 42–46 s, gồm cả khởi động; phim 59 s có sương và shader tự viết mất 258–287 s. `video-studio render` có trần 3.600 s: phim dài hoặc nặng thì render thử một đoạn 5–10 s để ước lượng trước, sát trần thì chia hai phần rồi ghép. Báo người dùng thời gian máy trước khi render phim dài.

## 5. Yêu cầu vật liệu

Bắt buộc: đề bài. Cần thêm tuỳ phim: nguồn dữ kiện, giọng đã được phép dùng, theme thương hiệu. Không cần ảnh, clip hay mô hình 3D. Cấp thư viện một lần: `video-studio libs fetch gsap three --yes`. Project và kết quả nằm ở trạm, không vào Git.

## 6. Kiểm duyệt

- **Bảng ảnh tĩnh:** người chưa đọc lời nhìn ảnh có đoán được ý không; chữ có bị cắt, vật có chồng nhau, vùng phụ đề có thoáng không.
- **Bản render:** xem trọn và nghe; lời khớp hình, nhạc không át lời, dấu tiếng Việt đúng, dòng nguồn đọc được. Không nghe được thì ghi «chưa nghe».
- **Tất định:** khi đã sửa `engine.js`, `film.js` hoặc tự viết shader, render hai lần và so `ffmpeg -f framemd5`.
- **Không dập khuôn:** đặt bảng ảnh cạnh phim mẫu và phim gần nhất; giống bối cảnh hay ẩn dụ thì quay lại bước 1.

## 7. Tập cũ và tài sản kế thừa

- **Sổ:** `<ô library>/kits/tech-3d/episodes.jsonl`, mỗi phim một dòng; `note` ghi **ẩn dụ, bối cảnh, nhân vật** để phim sau tránh lặp.
- **Tham số riêng:** `<ô library>/kits/tech-3d/kit.local.json` (giọng, thương hiệu, thứ giữ cho chuỗi). **Dùng chung:** `shared/` (nhân vật, logo tự dựng), ghi nguồn và quyền.
- Vật thể hay nhân vật tốt của một phim: cất vào `shared/` để chuỗi đó dùng lại; không thêm vào `engine.js` của repo.
