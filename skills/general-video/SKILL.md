---
name: general-video
description: Author or edit a custom HyperFrames composition when no specialised workflow fits - longer or multi-scene pieces, brand and sizzle reels, montages, static loops, static title cards, footage remixes and freeform builds. Use motion-graphics instead for a short unnarrated motion unit including an animated title. Route fresh creation through the hyperframes entry point before landing here.
---

# Dựng tự do khi không workflow nào khớp

> **Nguồn:** `heygen-com/hyperframes` · `skills/general-video/SKILL.md` @ **v0.8.51** · Apache-2.0 ·
> hash manifest `079d3479295e27b4` (4 file upstream).
> Bản này **đã dịch, rút gọn và biên tập lại** (Apache-2.0 §4(b)).

Có hai lý do hợp lệ để vào đây: không workflow chuyên biệt nào khớp, hoặc video ở mức **Tự do** theo
`video-routing/references/creative-modes.md` (người dùng muốn khác đi, hoặc ý đã chọn không vừa khuôn nào).
Còn lại thì dùng workflow chuyên biệt: nó mang theo bảng phân cảnh và bộ luật của thể loại.

Nghĩ xong ý và ẩn dụ rồi mới tra `video-library` để tìm cách dựng; không có thì tự viết. Với phần lấy
từ thư viện, giữ ID, nguồn và mức kiểm của thành phần được chọn. Khi dựng trong project có trạm đã được phép ghi, chủ động lưu và lập chỉ mục
pattern, prompt, asset hoặc liên kết hữu ích có thể tái dùng theo `video-library`, rồi kiểm
tìm lại. Ghi provenance, quyền và mức kiểm; quyền nguồn chưa rõ thì chỉ lưu metadata/liên kết
`reference_only`, không chép nội dung. Chưa có trạm hoặc quyền ghi thì báo chưa lưu, không tự
chọn đường; chỉ tra cứu thì không ghi. Không coi bundle nhiều file đã materialize được.

## Sáu bước

1. **Áp bộ chuyển nguồn chung** — có URL, có PR, có nhạc, có footage thì xử lý đầu vào đúng cách
   trước, đừng dán thẳng vào composition.
2. **Bắt đầu từ trạng thái project đang có.** Đọc `hyperframes.json`, `index.html`, danh sách
   sub-composition. Dựng lại từ đầu lên một project đang dở là xoá việc người khác.
3. **Đọc hình dạng của lượt việc** — làm mới hoàn toàn, hay đi kèm một bản thiết kế đã chốt, hay
   sửa một phần.
4. **Nạp tri thức cần cho từng chặng**, không nạp sẵn tất cả: `hyperframes-creative` cho thiết kế,
   `hyperframes-core` cho markup, `hyperframes-animation` cho chuyển động.
5. **Dựng composition.**
6. **Cổng luôn áp**, xem dưới.

## Bốn cổng luôn áp

- **Giữ phạm vi đúng bằng yêu cầu.** Thấy chỗ khác chưa đẹp thì ghi chú, đừng tiện tay sửa: người
  duyệt đang so với bản họ biết.
- **Chốt thiết kế trước khi viết HTML.** Viết HTML rồi mới bàn màu là viết hai lần.
- **Giữ nguyên hợp đồng composition** — id, khoá timeline, `data-*`, đường media của phần không
  liên quan không được đổi.
- **Mượn quy trình khác thì mượn cả bộ luật của nó.** Lấy bảng phân cảnh của một workflow mà bỏ
  phần nghiệm thu của nó là lấy đúng phần dễ.

## Khi nào nên quay lại workflow chuyên biệt

Giữa chừng phát hiện video thật ra là "giải thích một chủ đề", "ra mắt sản phẩm", "cắt theo nhạc"
hay "gắn card lên phỏng vấn" — thì **dừng và chuyển**, trừ khi đã chọn mức Tự do có chủ ý. Khi đó ở
lại, nhưng mượn phần nghiệm thu của workflow gần nhất (chữ đọc được, nhịp, âm, quyền).
