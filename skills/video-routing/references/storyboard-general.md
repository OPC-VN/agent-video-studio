Gộp từ skill `video-storyboard-design` (RQ-081). Cửa vào: [`video-routing`](../SKILL.md).

# Thiết kế storyboard video

> Video **trộn** người dẫn/avatar + quay màn hình + hoạt họa (giảng dạy, vlog kiến thức, kể chuyện) có thư viện bố cục, chuyển chế độ và kiểm nhịp riêng: dùng skill `video-kit` (kit `vlog`); reference này cho storyboard chung và một chế độ.

Tạo file storyboard từ [mẫu chung](../assets/storyboard.md) trong project/trạm được chọn. Đây là thiết kế để người hoặc agent dựng tiếp; không tự coi là spec, EDL, code hay video đã chạy. Nếu chỉ giao storyboard, dừng ở storyboard.

Chọn mức tự do trước ([creative-modes.md](creative-modes.md)). **Mức Dựa khuôn và Tự do, cùng một agent dựng tiếp:** một tệp ngắn là đủ (ý và ba ẩn dụ đã nghĩ, thế giới, dữ kiện có nguồn, bảng cảnh), kèm bảng ảnh tĩnh.

Khi theo khuôn, có nhiều bên duyệt, hoặc storyboard giao cho người khác dựng, dùng **toàn bộ mẫu chi tiết**: brief, treatment, thiết kế chung, bản đồ cảnh, thẻ từng cảnh, nguồn/quyền và handoff. Mỗi cảnh cần lời nguyên văn, bố cục có vị trí, hình/icon cụ thể, lựa chọn motion có nguồn và lý do, bảng cue theo thời gian (trước → hành động → sau), âm, nối cảnh, chỉ dẫn dựng và mốc kiểm. Không thay thẻ chi tiết bằng một đoạn tóm tắt. Nếu chỉ được giao phác thảo ngắn, ghi rõ các phần chưa thiết kế.

Khi mở rộng storyboard sẵn có, lấy bản đó làm baseline: giữ các cảnh và quyết định dựng còn hiệu lực (lời, bố cục, cue, caption, âm, asset, nguồn, kiểm); nếu thay/gộp thì ghi rõ nội dung chuyển đi đâu và lý do. Bản tóm tắt là file riêng trỏ tới bản đầy đủ khi người dùng yêu cầu. Trước khi giao, đối chiếu nội dung thực của từng trường trong từng cảnh với mẫu, không chỉ kiểm có tiêu đề; kiểm cue liên tục, nguồn/quyền, sự khớp lời–hình–âm và chỉ dẫn thực thi; ô thiếu hoặc chưa kiểm phải ghi rõ, không tuyên bố đã chứng minh video.

## Phân tích và chọn cách kể

1. Đọc brief, tài liệu, treatment, transcript, footage/ghi chú đã được phép cung cấp. Tổng hợp người xem, mục tiêu, thông điệp, sự thật có nguồn, giả định, độ dài, định dạng, nguồn/quyền và các quyết định còn thiếu. Không bịa số liệu hay nhận minh họa là bản quay thật.
2. Xây 2–3 hướng kể khi có lựa chọn thực chất; so sánh phù hợp người xem, nội dung, tài nguyên và công sức, chọn một hướng có lý do. Chia nhịp theo ý, tránh cùng bố cục lặp lại. Người dùng đã chốt thì giữ hướng đó.
3. Xác định hệ hình: tỷ lệ, màu, font có glyph phù hợp, thứ bậc chữ, vùng phụ đề, cách dùng hình, ảnh, icon, biểu đồ, footage, demo và âm. Chỉ chọn thứ giúp hiểu hoặc cảm nhận; không dùng motion là lựa chọn hợp lệ, thời gian giữ đủ đọc.

## Chọn nguồn hình và độ sâu

Chọn theo việc hình phải làm cho từng cảnh. Tư liệu đã xác minh vẫn dùng được khi lệch bảng màu. Áp theme ở nền, khung và nhãn để giữ nguyên chi tiết có giá trị bằng chứng. Với minh họa tái dùng, kiểm cả quyền, chủ đề và theme.

| Cảnh cần gì | Nguồn hình ưu tiên |
|---|---|
| Xác nhận một người, sự kiện, địa điểm, giao diện hoặc vật thể có thật | Ảnh, footage hoặc ảnh chụp màn hình có nguồn kiểm được và quyền dùng. Thiếu bằng chứng thì điều chỉnh hoặc giữ lại phần cần xác nhận theo quy trình của thể loại. |
| Tạo nhân vật, đạo cụ hoặc môi trường minh họa có silhouette và bản sắc riêng theo chủ đề | Tạo ảnh bằng Codex ImageGen hoặc công cụ tạo hình tương đương nếu thư viện thiếu hình đạt. Khóa bộ nhận diện hình, màu, ánh sáng, góc nhìn và tỷ lệ nhân vật. Khi hình có thể bị nhầm là tư liệu thật, ghi rõ là minh họa. |
| Đọc dữ kiện, chữ, nút, đường nối hoặc quan hệ có thể chỉnh chính xác | Dựng bằng SVG/HTML hoặc đồ họa có tham số. Có thể ghép hình AI cho phần vỏ hoặc nhân vật và giữ số, chữ, mỏ neo và cơ cấu tương tác trên các lớp chỉnh được. |

Quyết định 2D/3D riêng với nguồn hình. **2D** cho quan hệ, quy trình, so sánh, biểu đồ, hoặc vật thể chỉ cần silhouette và hành động dễ đọc trên một mặt phẳng. **3D** khi thể tích, chiều sâu, nhiều góc nhìn, lắp ghép, che khuất hoặc tiếp xúc giúp giải thích. Ảnh minh họa AI có thể dùng trong cả hai hướng. Ghi vào thẻ cảnh chủ thể và lý do, nguồn hoặc prompt/theme master, mức nhận diện cần kiểm, 2D/3D và điều gì sẽ chuyển động. Ảnh AI tĩnh hoặc các pose xuất GIF đi theo tuyến chuẩn bị tài sản. Với Zoom Presentation, đọc phần tài sản và motion trong kit.

## Tra thư viện và thiết kế từng cảnh

4. Dùng `video-library` tra catalog và chỉ mục motion theo vai trò, tỷ lệ, vùng hiển thị; ghi từ khóa, ID/link, phương án cân nhắc, lý do chọn, quyền và bằng chứng. Phân biệt mẫu chạy được, cần tự dựng, và reference chưa kiểm; link không cấp quyền chép/tải. Nếu không tìm thấy, thiết kế mới, nêu giới hạn và cách kiểm, không bịa mã. Không tự tải hoặc cài nguồn chưa được phép.
5. Với mỗi cảnh điền mẫu: ý cần hiểu; thời gian và cue lời; bố cục/vị trí; hình, icon, chữ, màu; trạng thái **trước → hành động → sau** với đối tượng, thứ tự, thời lượng; âm/nhạc/SFX; cách nối cảnh; hướng dẫn dựng và nguồn asset; điểm kiểm đầu–giữa–cuối, trước/sau cue và tua ngược. Ví dụ quy trình: ô xuất hiện trước, connector dẫn đến ô đó sau; mũi tên của bước tương lai ẩn. Đối chiếu hình và lời, tránh panel trống, callout sai hoặc phụ đề chồng lên phụ đề nguồn.
6. Chuyển hướng dẫn thành đầu việc khả thi cho `video-edit`/EDL hoặc `hyperframes`/composition và `video-studio render` theo routing. Ghi phụ thuộc, giới hạn runtime và cảnh cần thử; không hứa template tin có thể nhận motion tùy biến nếu engine chưa hỗ trợ.

Trước khi duyệt storyboard explainer/vlog có avatar, đọc [chuẩn chuyển động và bố cục](storyboard-general/motion-layout-standard.md): icon luôn động, hiện theo lời, liên kết chạy liên tục, không chỗ trống, không chữ chạm nhau, không màn đứng yên quá 6 s. Chủ chỉ đưa transcript cho tập chủ đề mới: đọc [sáng tạo icon theo lời thoại](storyboard-general/creative-icon-brainstorm.md) để brainstorm ẩn dụ, icon có tương tác bên trong và motion liên kết. Rồi theo [storyboard ảnh tĩnh trước](storyboard-general/storyboard-stills-first.md): chủ duyệt khung tĩnh trước khi dựng motion, bốn điểm dừng, thời lượng máy, bẫy.

Khi yêu cầu ba draft nâng cấp hoặc phản biện sáng tạo, đọc [review sáng tạo](storyboard-general/creative-review.md): tổ chức các góc nhìn chuyên môn, review toàn bài theo bằng chứng và lập kế hoạch sửa cụ thể từng cảnh trước mỗi lượt; không tự nhận đã có chuyên gia độc lập.

Cảnh cần **clip sinh bằng AI** (b-roll hoặc ảnh tĩnh được sinh thành clip) thì ghi thẻ cảnh “Nguồn hình: genvideo” kèm **khối genvideo** đủ trường (định nghĩa chuẩn ở skill `video-scene-generation`, không chép lại); clip 4–8 s, thiếu thì chia cảnh. Mặt người thật không đi đường này (`avatar-create`).

## Motion infographic cho Daily/Weekly News và Weekly Repo

Áp dụng khi chiến dịch yêu cầu storyboard có ảnh và motion. Giữ 7–10 cảnh nội dung theo hợp đồng chiến dịch. Dùng `photo`, `motion_2d` và `motion_3d` để ghi hình chính. Bản tin có ít nhất một motion 2D và một motion 3D. Agent tự phối số lượng và vị trí theo luận điểm. Nếu cảnh dựa vào ảnh, mô tả thêm motion dự phòng dựng được từ dữ liệu và đồ họa local.

- **2D** cho SmartArt, so sánh, số liệu hoặc nhiều phần tử cần đọc cùng lúc, kể cả trong tin có vật thể thật. **3D** khi vị trí, khoảng cách, góc nhìn, tiếp xúc hoặc đổi tư thế của vật giúp giải thích nội dung. Ảnh gốc có thể đi cùng lớp 3D như bằng chứng. Giữ nhãn, đơn vị và phụ đề ở lớp 2D nếu chúng không cần di chuyển theo vật.
- Mỗi cảnh 3D nêu rõ vật thể, dấu hiệu nhận biết, bộ phận tham gia hành động và cue làm rõ hành động. Chọn hình theo chức năng, như cổng cho thiết bị định tuyến, quạt cho rack máy chủ, máng và khay cho máy phân loại. Dùng lại đúng vật thể khi cần nối cảnh. Kiểm hai mốc trong cùng cue để xác nhận vệt sáng đã di chuyển theo đúng chiều.
- Ghi từng lớp, quan hệ, trước → hành động → sau, cue lời, thời lượng, hướng, easing, nhịp giữ và nối cảnh. Chỉ rõ engine và thư viện. Ghi bố cục Full và Short riêng. Với đường nối có hướng, mở đường rồi cho vệt highlight chạy A→B, làm điểm B nổi khi vệt tới. Lặp vệt có giới hạn trong đoạn quan hệ còn hiện; dim đường ngoài cue. Dùng [chuẩn motion liên kết](storyboard-general/motion-layout-standard.md#icon-và-liên-kết) làm mẫu.
- Cảnh 2D giữ quầng đèn, vệt sáng hoặc tương tác nội bộ nhẹ theo ý; 3D giữ ánh sáng lướt, chuyển động vật thể hoặc camera có nghĩa. Chữ và số giữ yên trong khoảng đọc. Mọi trạng thái đều tính được theo thời điểm tua. Kiểm khung đầu, giữa, cuối và trước/sau cue ở cả hai tỷ lệ.
- Cột trái có một tiêu đề, mô tả ngắn và các bullet có icon đúng nghĩa. Bullets theo trình tự có huy hiệu số. Mỗi bullet khai cue vào, cửa nhấn và nhả. Mục đang đọc nổi lên; mục đã qua giảm nhấn nhưng vẫn nhìn thấy. Mô tả bằng `motion_plan.left_panel`, `motion_plan.connectors`, `motion_plan.ambient_motion` và `motion_plan.beats` để script dùng được.
- Mỗi infographic khai `motion_plan.style_id`, `viewpoint`, `composition` và `signature_motion`. Chọn cách biểu diễn theo ý cần giải thích. Khi có nhiều cảnh cùng loại, đa dạng ít nhất hai yếu tố giữa bố cục, góc nhìn, vật liệu và cơ chế chuyển động. Ví dụ 2D dùng đồ thị quỹ đạo, so sánh hai vế hoặc phiếu đánh giá. 3D dùng mặt cắt kỹ thuật, góc máy giới thiệu sản phẩm hoặc mô hình thu nhỏ. Lặp motif khi chủ thể tiếp nối có chủ ý trong storyboard.
- Với News và video clip có infographic, ghi thêm câu hỏi cảnh trả lời, vai trò của từng icon và hành động chính giữa cảnh. So những cảnh trong tập và các tập gần nhất. Đổi ít nhất hai yếu tố hình học hoặc cách chuyển động nếu thấy cùng công thức. Kiểm cả khung ở giữa hành động và kết quả sau đó trên video đã render. Xem mục Bất biến sáng tạo trong reference News của `video-kit`.
- Mục tiêu ảnh tối thiểu hai tệp khác nhau trong bản tin chiến dịch. Ảnh đầu nói đúng chủ đề. Ảnh kế tiếp bổ sung một chi tiết như demo, sự kiện, hạ tầng hay công ty. Chỉ dùng ảnh cá nhân nếu lời đọc cần đến người đó và ghi rõ vai trò. Ưu tiên 3–5 ảnh khi có đủ ứng viên phù hợp. Nếu thiếu ảnh đạt thì ghi lý do và dùng motion dự phòng; kiểm nguồn, tệp tải, nội dung, quyền sử dụng và trùng lặp trước khi đưa vào.

## Giao tiếp và review

Giao file storyboard, tóm tắt ý tưởng, lựa chọn motion, nguồn/quyền, chi phí và điểm cần người dùng quyết. Nếu được giao dựng video đầy đủ, theo [workflow chung](video-workflow.md): draft 1 → agent xem/nghe trực tiếp, đề xuất và sửa → draft 2 → xem/nghe, đề xuất sáng tạo phù hợp và sửa → draft 3; kiểm và bàn giao cả ba để người dùng chọn. Pilot ngắn không tính draft. Nếu không thể xem hoặc nghe trực tiếp, ghi rõ chưa kiểm, không tự nhận đã review và báo phần phụ thuộc chưa hoàn thành. Không tự mở thêm vòng sau draft 3 nếu chưa được giao.

Sau khi video dài đã dựng và giao xong, hỏi người dùng có muốn đóng gói thành short 9:16 không, kèm ít nhất 3 ý tưởng cắt từ lời gốc; đồng ý thì chuyển skill `video-long-to-shorts`.
