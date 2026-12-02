# Kịch bóng giấy · tái dựng đoạn 18 giây

Mẫu gốc dùng silhouette hai nhân vật, một quyển sách, ánh sáng ngược và lớp giấy đặt theo độ sâu trong Three.js. GSAP sở hữu thời gian. Canvas 2D dùng để đọc mã và bảng. Engine thử là HyperFrames 0.8.54, GSAP 3.15.0 và Three.js 0.187.0.

## Hình

Sao chép `index.html`, `art.mjs`, `film.mjs` sang một thư mục composition trong project của trạm. Chạy `video-studio doctor --json` trước. Ghim `HYPERFRAMES_VERSION=0.8.54` và chạy:

```text
video-studio render --project-dir <composition> --lib gsap --lib three --out <picture> --json
```

Cảnh scan từ 0 đến 6 giây, bảng từ 6 đến 12 giây, trao sách từ 12 đến 18 giây. Điểm hạt tới là 10,80 giây. `window.storyInspection.draw(time)` cho kiểm frame ở ba mode và tua ngược.

## Tiếng

Chuẩn bị lời đọc của tập dài tối đa 18 giây, PCM16 mono 48 kHz. Đặt riêng tại trạm. `sound-profile.json` có bed ba cụm nốt, âm nền phòng và bốn cue. Script sinh waveform bằng sóng và nhiễu theo seed. Có thể thay từng stem bằng cue đã chọn từ thư viện nếu phù hợp. Dùng Node 20 trở lên:

```text
node sound.mjs sound-profile.json <voice.wav> <sound-dir>
ffmpeg -i <picture.mp4> -i <sound-dir>/mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k <uat.mp4>
```

Giữ các file `music.wav`, `room.wav`, `foley.wav`, `mix.wav`. Gắn phụ đề đã căn lời nếu có. Dùng ffprobe để xem fps, codec và duration, rồi giải mã đầy đủ. Kiểm tiếng động và hình ở 2,52, 10,80, 15,68 và 16,95 giây. Không đưa audio/footage của tập vào phần mã nguồn.
