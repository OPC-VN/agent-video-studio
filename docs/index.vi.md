# Tài liệu agent-video-studio

*[English](index.md)*

Bắt đầu ở [hướng dẫn dùng](../GUIDE.vi.md): cài, đọc `doctor`, bài mẫu đầu tiên, ba việc chính và
cách dùng với từng ứng dụng AI. Agent cài giúp người dùng làm theo [INSTALL.md](../INSTALL.md).
Trang dưới đây liệt kê tài liệu sâu hơn trong thư mục `docs/`.

## Cài đặt và trạm

- [Cài tay](../GUIDE.vi.md#3-cài-tay) — mục 3 của hướng dẫn: Node, ffmpeg, font, **cài vào venv nào**, phần thêm, chỗ khác của macOS, gỡ.
- [WORKSPACE.md](WORKSPACE.md) — trạm chứa gì, hai chế độ cài (embedded, separate), thư mục nào xoá được, sao lưu gồm gì.
- [Trang cài cho người dùng](install/index.html) — bản web của prompt nhờ AI cài và bảng đọc `doctor`.

## Dùng và tích hợp

- [cli-guide.md](../skills/video-routing/references/cli-guide.md) — thuộc skill `video-routing`: agent lái trọn quy trình: kiểm máy, dựng trạm, render từ spec, lồng tiếng, xem trước, sửa footage.
- [CONTRACT.md](CONTRACT.md) — khuôn spec và hợp đồng gọi lệnh, mã thoát cho pipeline và agent khác.
- [reference-to-remix.md](reference-to-remix.md) — từ một video mẫu tới video mới dựng bằng tư liệu của mình.
- [Kế hoạch video kể chuyện](storytelling-roadmap.md) — định tuyến, kit, phong cách, thiết kế âm và cách kiểm phim có lời kể.

## Thiết kế và bố cục

- [THEME-LIBRARY.md](THEME-LIBRARY.md) — thư viện layout cho bản tin, deep-dive, short, bài giảng và luật cứng khi render.
- [NEWS_V2_DESIGN.md](NEWS_V2_DESIGN.md) — hướng thiết kế infographic của bản tin v2.
- [SHORT_LAYOUT.md](SHORT_LAYOUT.md) — layout và asset chuẩn cho short dọc 9:16.
- [TOPSTORY_IMAGE_RIGHT.md](TOPSTORY_IMAGE_RIGHT.md) — Top Story hai cột, ảnh bên phải.

## Engine cục bộ (thử nghiệm, Windows)

- [LATENTSYNC.md](LATENTSYNC.md) — LatentSync 1.5 + GFPGAN vùng miệng cho avatar nói.
- [MUSETALK.md](MUSETALK.md) — MuseTalk 1.5, đường lip-sync nhanh cho bản nháp.
- [MINIMAX-H3.md](MINIMAX-H3.md) — MiniMax-H3 sinh clip minh hoạ từ chữ hoặc ảnh khung.

## Nguồn chưng cất

- [UPSTREAM-UPDATES.md](UPSTREAM-UPDATES.md) — theo dõi và cập nhật nguồn distill ghi trong `upstream.json`.
