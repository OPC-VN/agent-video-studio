# Tài sản Doodle

Tải [gói dựng thử có ảnh mẫu](https://github.com/OPC-VN/agent-video-studio/releases/download/video-samples-2026-12/doodle-starter.zip) rồi làm theo hướng dẫn ImageGen bên dưới.

[Mẫu dựng từ ảnh ImageGen gốc](imagegen/README.md) là điểm vào khi làm tập mới theo phong cách khung tĩnh. Mẫu chạy từ bản kê, có bìa, nét viền, vùng tô và chuyển động theo vật.

## Biến thể vector · Tín hiệu trong sương

Một người đi lạc thấy khói. Camera đưa người xem sang bếp lửa, một mũi tên dẫn vào trạm trú và người trong trạm lên tiếng. Ở góc rộng cuối, nhân vật vẫn vẫy, lửa vẫn cháy và hạt trên đường vẫn đi về phía trạm.

## Chạy composition thử

Sao chép nội dung thư mục `demo/` vào một project của trạm. Từ thư mục chứa hướng dẫn này, tạo tệp âm trong bản sao rồi render. Cần Node.js và GSAP đã cấp cho Video Studio. Dùng thư mục xuất nằm cạnh composition.

```powershell
node foley.cjs <demo-trong-trạm>
video-studio render --project-dir <demo-trong-trạm> --lib gsap --out <thư-mục-ra> --json
```

Nếu `video-studio` chưa có trên PATH, từ checkout dùng `python -m video_studio render --project-dir <demo-trong-trạm> --lib gsap --out <thư-mục-ra> --json`. Ghim bản HyperFrames theo Video Studio của máy. Tạo lại âm sau khi đổi `art.js` hoặc `timing.js`.

## Thay chủ đề

Đổi từng hình và thời gian bắt đầu/kết thúc trong `art.js`. Một dòng đường vẽ là một nét bút liền. `timing.js` chia khoảng chạm và nhấc cho hình và âm, đồng thời giữ các mốc máy quay. `film.js` đặt nét, mảng tô, tay và hiệu ứng trên cùng tờ giấy. Các hiệu ứng mẫu gọi nhóm theo mã và dùng điểm xoay, điểm phát theo hình mẫu. Khi đổi mã nhóm hoặc vị trí hình, cập nhật phần `frameMotion` và chỗ lấy nhóm trong `film.js`. Khi đổi tổng thời lượng, cập nhật cả `timing.js` và hai thuộc tính thời lượng ở `index.html`. Bản dọc hoặc dụng cụ khác cần dựng lại sơ đồ và thay tay, nét, âm theo [hướng dẫn vật liệu](../../../video-doodle/references/materials.md).

| Tài sản | Nguồn và quyền | Xử lý |
|---|---|---|
| `assets/marker-hand.png` | Ảnh mới tạo bằng ImageGen ngày 2026-12-03 | Tay phải nhìn từ trên, cổ tay hướng xuống, bút dạ thân xám và nền trong suốt. Điểm đầu ngòi trong hệ ảnh 1024 × 1536 là (312, 127). |
| `assets/foley.wav` | Sinh tại project bằng `foley.cjs` | Tiếng cọ tổng hợp theo các khoảng chạm, thêm tiếng lửa sau khi vẽ. Âm mẫu dùng để thử đồng bộ và không có lời đọc. |
| Hình và chữ vẽ theo nét | Hình mới trong `art.js` | Thay bằng hình và từ của dự án mới. |

## Tham khảo minh họa

| Hình | Mẫu SVG đã xem | Chi tiết dùng để vẽ lại |
|---|---|---|
| Người đi rừng | [Hiker của Firkin](https://openclipart.org/detail/260454/hiker) | Dáng người nhìn ngang và vật dụng đi đường. Bản mẫu thêm nếp áo, khóa túi, nét mặt và màu đất. |
| Bếp lửa | [Lutz – campfire outline của pitr](https://openclipart.org/detail/267478/lutz-campfire-outline) | Tách lửa, vật liệu dưới lửa và mặt đất. Bản mẫu có thớ và vòng gỗ, đá rời và ba sắc độ lửa. |
| Trạm trú | [Cabin in the woods của Firkin](https://openclipart.org/detail/295805/cabin-in-the-woods) | Góc nhìn hai mặt của nhà gỗ và cây rừng làm nền. Bản mẫu có ván mái, đường ghép gỗ và ánh ấm ở cửa sổ. |

Openclipart công bố nguồn theo [CC0](https://openclipart.org/share). Các hình nguồn dùng để tham khảo. Các nét trong bản mẫu được vẽ lại. `scenery` giữ mảng cảnh nhẹ ở sau nhân vật. `shading` thêm sắc độ và vân khi nét liên quan đã xong. Hai lớp này dùng chung nhịp vẽ và âm đã đặt. Dùng nền thoáng, dành mảng đậm cho người và vật đang kể.

Ảnh kiểm dùng chung một tay cầm bút dạ, với các độ rộng nét và âm mô phỏng. Khi đổi dụng cụ, chọn ảnh tay đúng loại bút và tiếng thật hoặc bản thu đã duyệt. Màu mẫu xuất hiện theo từng vùng vừa khép viền. Cảnh quay gần cần vệt tô có tay bám theo, xem [hướng dẫn nét và hoạt họa](../../../video-doodle/references/drawing-and-motion.md).
