# Danh mục phong cách kể chuyện

Dùng khi brief có lựa chọn phong cách hoặc cần đề xuất. Mỗi phong cách thay đổi cách đọc hành động qua hình thể, chất liệu, góc máy và nhịp. Chọn theo việc khán giả cần hiểu. Nếu brief đã ghi `style.id`, dùng mã đó và thiết kế cảnh theo [hồ sơ mẫu](../../../video-kit/assets/video-story-telling/production-profile.example.json).

Mở [27 hướng tham khảo theo loại câu chuyện](style-shortlist.md) để bổ sung ứng viên. Dùng [quy trình đề xuất và dựng mẫu](../../../video-kit/references/video-story-telling/style-pitch.md) khi cần so hình trên đề bài mới trước phim dài.

## Phong cách có cảnh mẫu

Mười hai mẫu 20 giây dùng cùng đạo cụ, lời kể và mốc quét, tra đúng hàng rồi trao sách. Ảnh đại diện, dải khung và clip ở gallery của trạm. Khi tái dựng, lưu `style.id` cùng phiên bản, khung mẫu, nguồn tài sản và điểm chưa kiểm. Có thể phối đồ họa 2D vào style 3D khi phải đọc câu giải thích.

| Mã | Chọn cho | Chất liệu và camera | Chuyển động và âm |
|---|---|---|---|
| `sitcom-toon` · Sit-com | Đối thoại, tình huống đời thường, giải thích qua phản ứng | Nét viền đậm, màu phẳng, trung cảnh hai người để thấy ánh mắt và biểu cảm | Giữ một nhịp sau tiếng quét để thấy phản ứng, rồi mới cắt sang bảng. Canvas + GSAP. |
| `pixel-art-2-5d` · Pixel art 2.5D | Khám phá không gian, vật dẫn và hành động có chiều sâu | Nhân vật điểm ảnh trên mặt phẳng trong cảnh 3D, ánh đèn ấm, góc máy ba phần tư | Giữ lưới điểm ảnh ổn định khi máy quay dịch chuyển. Hiển thị bảng dữ liệu ở lớp 2D rõ chữ. Three.js + GSAP. |
| `isometric-diorama` · Sa bàn đẳng trục | Địa điểm, vận hành, nhiều vật thể liên hệ nhau | Sa bàn trực giao, thấy đế và kệ, mái tách khỏi vùng thao tác | Mở mái rồi dẫn mắt theo sách. Kiểm thứ tự che khuất và tỷ lệ nhân vật. Three.js + GSAP. |
| `cel-shaded-3d` · 3D tô bóng hoạt hình | Diễn xuất, đối thoại, hình phẳng có chiều sâu | Mảng màu theo bậc sáng, đường viền tối, hai góc máy giữ diện mạo | Chuyển vùng sáng theo góc, giữ nét mặt và mốc chạm. Three.js toon material + GSAP. |
| `archival-parallax` · Tư liệu đa lớp | Lịch sử, báo chí, giải thích vật chứng | Khung ảnh, phiếu hồ sơ tiền cảnh, hạt giấy và lệch lớp nhỏ | Chuyển lớp tiết chế và ghi nguồn cho từng tài sản. Mẫu dùng hình minh họa tự tạo có nhãn **TÁI HIỆN**. Canvas + GSAP. |
| `cinematic-miniature` · Mô hình thu nhỏ điện ảnh | Môi trường thật, thao tác vật lý, cận chất liệu | Gỗ, giấy, ánh vàng, cận máy quét và độ sâu trường ảnh từ cảnh 3D | Chuyển điểm nét sang mã sách, lùi ra cho thấy trao tay. Kiểm người xem vẫn đọc được mã. Three.js + GSAP. |
| `toy-block-3d` · 3D hình khối | Dạy thao tác, sản phẩm, không gian có nhiều vật | Hình khối rõ, bề mặt mờ, trung cảnh ba phần tư rồi cận tay và vật | Dịch chuyển có trọng lượng, một điểm nét vào thao tác, tiếng nhựa/gỗ nhẹ nếu phù hợp. Three.js + GSAP. |
| `paper-shadow-theatre` · Kịch bóng giấy | Ngụ ngôn, lịch sử, cảnh ít lời | Bóng cắt, ánh sáng ngược ấm, tiền/trung/hậu cảnh có độ sâu | Chuyển động khớp ít, nhìn qua viền sáng, tiếng giấy. [Cách dựng](../../../video-kit/assets/video-story-telling/paper-shadow-theatre/README.md). |
| `clay-stop-motion` · Đất nặn mô phỏng | Nhân vật gần gũi, trẻ em, cuộc trao đổi | Thể tích tròn hơi méo, đèn mềm, trung cảnh ngang vai | Đổi dáng theo bước ở 12 dáng/giây, giữ điểm chạm và mốc bảng ở 30 fps; âm chạm mềm. Three.js + GSAP. |
| `ink-wash-story` · Mực và màu loang | Ký ức, văn hóa, thiên nhiên | Giấy thô, mảng loang, nét mực chọn lọc, khoảng âm cho vật hoặc người | Nét hiện theo động từ, cử chỉ hẹp, giữ khung dài; room tone tiết chế. Canvas hoặc SVG + GSAP. |
| `editorial-collage` · Collage biên tập | Bài báo phân tích, nội dung cần chuyển ý nhanh | Giấy tách mảng, hạt in và các đường chéo dẫn nhìn | Cắt theo mảng, hình theo nhịp câu, âm giấy/cú gõ ở điểm nhấn. Canvas hoặc SVG + GSAP. |
| `technical-blueprint` · Bản vẽ kỹ thuật | Dữ liệu, quy trình, kiến trúc hệ thống | Lưới mảnh, chính diện hoặc nhìn từ trên, chữ dễ đọc | Vẽ tuyến theo sự kiện, một điểm chạy, đích chỉ nhấn khi đến. Canvas hoặc SVG + GSAP. |

## Chọn và kiểm phong cách

1. Nếu brief ghi rõ mã phong cách, kiểm một ảnh đại diện và điều kiện kỹ thuật của mã đó. Nếu brief mở, đề xuất hai style theo câu chuyện. Một style ưu tiên hành động hoặc độ đọc, style kia ưu tiên cảm xúc hoặc không gian.
2. Ghi trong hồ sơ style các bất biến của tập. Giữ viền/khối của nhân vật, chất liệu, nguồn sáng, màu vật dẫn, cỡ cảnh và quy tắc chuyển động. Xem thử một cảnh hành động và một khung minh chứng trước khi dựng dài.
3. Khi làm mẫu 20 giây, ghi mốc vào, giữa, kết, cue tiếp xúc và cue đổi trạng thái. Giữ clip, ảnh đại diện và một dải khung. Với mẫu so sánh, dùng chung tình huống và âm để khác biệt quan sát được đến từ hình.
4. Trả trạng thái theo mẫu: đề xuất, có ảnh, đã render hoặc đã nghiệm thu. Khi viện dẫn một mẫu, trỏ đến đúng bản đã kiểm. Dùng tiếp [thư viện phong cách phim](../film-styles.md) nếu đề bài cần tìm rộng.

## Nguồn nghiên cứu

- Phối cảnh nhiều lớp và cách tạo độ sâu với mặt phẳng. [The Walt Disney Family Museum](https://www.waltdisney.org/multiplane-classroom-kit)
- Chuyển từng dáng và kiểm khẩu hình trong hoạt hình đất nặn. [Aardman Academy](https://academy.aardman.com/stop-motion-clay)
- Mảng sắc độ mực, lớp không gian và giấy. [The Metropolitan Museum of Art](https://resources.metmuseum.org/resources/metpublications/pdf/Landscapes_Clear_and_Radiant_The_Art_of_Wang_Hui_1632_1717.pdf#page=125)
- Chồng vật liệu và cạnh cắt có chủ ý trong collage. [MoMA](https://www.moma.org/interactives/objectphoto/materials/glossary.html)
- Khả năng kỹ thuật cho cel 3D và sa bàn. [MeshToonMaterial](https://threejs.org/docs/pages/MeshToonMaterial.html) · [OrthographicCamera](https://threejs.org/docs/pages/OrthographicCamera.html)
- Kiểm quyền và ghi nguồn tư liệu theo từng tài sản. [NARA](https://www.archives.gov/research/motion-pictures/permissions)
