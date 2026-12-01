# Chuyển code demo sang HyperFrames: các bẫy đã gặp

**Khi nào đọc:** có một cảnh đã chạy được ở trang demo (hàm `window.render(t)`, vòng `requestAnimationFrame`, canvas, three.js, SVG) hoặc một mô tả phong cách phim, và cần dựng nó thành composition HyperFrames render ra MP4. Viết composition từ đầu thì đọc `hyperframes-core`; còn đây là những chỗ **chuyển** hay vỡ. Chữ tự viết, rút từ ba phim mẫu của kit `animated-film` (SPR-28); không chép chữ của thư viện phong cách.

## Nguyên tắc: khung hình là hàm thuần của thời điểm tua

HyperFrames không phát video: nó **tua** timeline tới từng khung rồi chụp. Mọi thứ nhìn thấy phải tính ra được chỉ từ `t`.

| Demo thường làm | Trong HyperFrames |
|---|---|
| `requestAnimationFrame`, `Date.now`, `performance.now`, `THREE.Clock` | bỏ hết; `t` lấy từ timeline |
| `Math.random()` | PRNG có seed (mulberry32) khởi tạo một lần, dùng lúc dựng cảnh, không dùng lúc vẽ |
| `repeat: -1` | số lần hữu hạn, hoặc viết hàm của `t` |
| `window.render(t)` | một `draw(t)` gọi từ timeline: `gsap.timeline({paused:true}).to(proxy,{t:DUR,duration:DUR,ease:"none",onUpdate:()=>draw(proxy.t)})`, rồi `draw(0)` và `window.__timelines["<id>"] = tl` |
| `setTimeout`, `tl.call(...)` để đổi chữ | `tl.call` **không chạy** khi tua nhảy cóc. Đổi chữ trong `draw(t)` (so sánh rồi gán) hoặc dùng hai phần tử và tween độ mờ |

`id` của `window.__timelines` phải bằng `data-composition-id` của gốc; lệch thì ra video trắng mà không báo lỗi. Độ dài render là `data-duration` của gốc, không phải độ dài timeline.

## Cổng `check --strict` của `video-studio render --project-dir`

Cảnh báo cũng làm hỏng cổng, không chỉ lỗi. Ba cái gặp thật:

- **`container_overflow`:** nhóm SVG trôi hay bay ra ngoài khung (lớp đồi trượt, tờ giấy bay đi) bị báo. Chủ ý thì thêm `data-layout-allow-overflow` lên đúng nhóm đó.
- **`rotation_pivot_drift`:** xoay một nhóm SVG đã bị GSAP dịch bằng `x`/`y` hay đặt trong nhóm cha có `transform` thì tâm xoay trôi. `svgOrigin` tính trong hệ toạ độ gốc SVG, không theo nhóm cha. Cách an toàn: nhóm ngoài chỉ dịch (`y`), nhóm trong chỉ co giãn; hoặc vẽ vật quanh toạ độ `(0,0)` rồi đặt vị trí bằng `transform` tĩnh của nhóm ngoài cùng. Cần xoay thật thì thử `check` ngay, đừng đoán.
- **Độ tương phản chữ:** phép đo lấy màu nền **sau khi** vân giấy được vẽ. Nền kem trộn nhiễu bằng `soft-light` tối đi nhiều (chữ xám đo ra 2,5:1). Lớp vân đặt thành một hình riêng độ mờ 0,5 trên nền sáng, chữ xám đậm hơn, rồi đo lại.

## Chữ và font

- Font có tên: engine tự nhúng bằng cách **tải từ Google Fonts** lúc biên dịch (log `Fetched … from Google Fonts`), kể cả `Georgia` (`dataviz` dùng `Georgia` + `Space Mono`, `papercut-red` dùng `Playfair Display`), và mọi họ đặt làm dự phòng (thêm `"Times New Roman"` là thêm một lần tải). Máy không có mạng: chưa đo; hãy tự khai `@font-face` trỏ font cục bộ có giấy phép. Muốn bớt tải thì chỉ nêu một họ, không liệt kê dự phòng. Báo người dùng trước khi render lần đầu.
- **Không dùng chữ nghiêng cho tiếng Việt** với `Georgia` thay thế: dấu (hỏi, huyền, sắc) lệch khỏi chữ cái. Chữ thường và chữ đậm đúng.
- Chữ nên là phần tử HTML (không phải `<text>` SVG vẽ tay) để phép đo tương phản và bố cục đọc được.

## three.js

- `three` là ESM hai tệp (`three.module.js`, `three.core.js`), cấp bằng `--lib three` (`video-studio libs fetch three --yes`, một lần, ghim 0.187.0). Gọi `<script type="module">` và `import … from "./three.module.js"` cạnh `gsap.min.js`.
- `new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true })`; canvas **không** cần `data-start`; đặt `data-*` lên gốc.
- Mặt nước hay vật chuyển động là hàm của `t` (tổng sin, tính trên CPU cho thuyền nhấp nhô cùng hàm sóng), không dùng chuyển động tích luỹ qua các khung.
- Đo ở SPR-27: canvas 2D và three.js đều render ra cùng băm khung khi chạy lại trên một máy (`tests/test_render_determinism.py`, bật bằng `RENDER_DETERMINISM_TEST=1`). Chưa đo máy khác, GPU khác.

## SVG và hiệu ứng giấy

- `feTurbulence` có `seed` cố định nên tất định; `feDisplacementMap` làm mép giấy cắt rung nhẹ; `mask` cho lỗ thật (hình trắng trừ hình đen).
- Bộ lọc nặng: một cảnh 24 s với vài chục mảnh lọc mất khoảng 2 phút render. Engine in «cấu trúc HTML/SVG chưa được hỗ trợ» khi bộ lọc không đi đường nhanh; không phải lỗi, nó lùi về chụp màn hình.
- Chuyển động «bước 12 fps» (nhân vật giấy, tay vẽ): `ease: "steps(n)"` với `n = thời lượng × 12`, trong khi camera và vật bay chạy mượt.

## Trước khi tin kết quả

1. `video-studio render --project-dir <dự án> --lib gsap [--lib three] --out <thư mục>`; mã `2` là `check --strict` hỏng, đọc từng dòng `✗` / `⚠`.
2. Render **hai lần**, so băm từng khung (`ffmpeg -i x.mp4 -f framemd5 -`), không chỉ vài khung; băm tệp MP4 cũng nên khớp. Có khi lệch thật: bản đầu của phim `dataviz` ra khác nhau tới 15/255 ở vài chục nghìn điểm ảnh (vòng đỏ và ô đơn vị) dù hai lượt trước khớp. Sau khi bỏ `opacity` khỏi hình có bộ lọc `feTurbulence` (đưa độ mờ vào chính ma trận màu của bộ lọc) và đặt `will-change: opacity` cho chữ HTML sẽ tween độ mờ, các lượt kiểm đều khớp (4 lượt trong `render-final` và 3/3 lượt đối chứng CO5 ra cùng một băm). Khi dựng lại tổ hợp cũ (`opacity="0.5"` trên `<rect>` lọc `feTurbulence` kèm bỏ `will-change: opacity`), CO5 tái hiện được lệch ngẫu nhiên (1/3 lượt lệch 299 khung `201..499`, sai khác `1..17/255` trên nền giấy và vùng ghép lớp phía dưới; tách riêng từng yếu tố khớp 3/3 nên chưa cô lập được một nguyên nhân duy nhất ở cỡ mẫu 3 lần, nhưng giữ đồng thời cả hai sửa đổi cho kết quả ổn định). Lệch thì sửa rồi render lại hai lần, đừng giao.
3. Làm contact sheet vài chục khung và **xem trọn**: lỗi bố cục, chữ cắt, dấu tiếng Việt lệch chỉ hiện trong ảnh.
