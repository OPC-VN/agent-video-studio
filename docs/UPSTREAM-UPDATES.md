# Theo dõi và cập nhật nguồn distill

`upstream.json` là sổ nguồn chuẩn. Mỗi entry ghi snapshot đã nghiên cứu/áp dụng, loại quan hệ,
giấy phép, vùng theo dõi và đích local. `ref` là **baseline đã review**, không phải bản mới nhất.
`checked` là ngày kiểm nguồn của entry đó; không thay ngày kiểm của nguồn khác.

## Phạm vi hiện có

| Nguồn | Baseline | Đã lấy và trạng thái |
|---|---|---|
| [FlowKit](https://github.com/crisng95/flowkit/tree/b09e783481d20bfeaf46f2fbcde08bf2b54c0a2a) | `b09e783481d20bfeaf46f2fbcde08bf2b54c0a2a` | Nghiên cứu kỹ thuật lập cảnh, continuity, camera, âm thanh, review cho roadmap; chưa nhập module/skill FlowKit |
| [Hypit](https://github.com/hypit-ai/hypit/tree/2d31e88765e297f0795348b460c77a6067f12261) | `2d31e88765e297f0795348b460c77a6067f12261` | Ý tưởng cho reference sản phẩm/kỹ thuật, cache transcript và caption mapping; tự viết triển khai, không dùng backend Hypit; SPR-05 thêm quy trình video mẫu → bản chuyển thể (đọc 79 đường tại commit này, LICENSE không đổi so baseline cũ) |

FlowKit có [LICENSE MIT tại baseline](https://github.com/crisng95/flowkit/blob/b09e783481d20bfeaf46f2fbcde08bf2b54c0a2a/LICENSE).
Hypit có [LICENSE tùy chỉnh tại baseline](https://github.com/hypit-ai/hypit/blob/2d31e88765e297f0795348b460c77a6067f12261/LICENSE),
mô tả Apache-2.0 sửa đổi với điều kiện bổ sung. Trường giấy phép trong sổ là nhận diện nguồn,
không xác nhận quyền copy. Sao chép code/văn bản, chuyển thể sát nguồn hoặc dùng backend cần
đánh giá riêng; không đổi nhãn Hypit thành Apache-2.0 tiêu chuẩn.

## Sửa cục bộ trên skill HyperFrames chưng cất (RQ-081, DN6)

21 skill HyperFrames giữ nguyên tên và nội dung (DN1). Ngoại lệ hẹp DN6: chỉ sửa dòng trỏ tên skill
tự viết đã gộp hoặc đổi tên, không đổi nội dung khác; `local_skill_sha256` trong `upstream.json` làm
mới cùng commit. Lần so upstream sau phải giữ các dòng này (upstream không có các skill đích). Tên skill cũ
của từng lần đổi ghi ở bảng đổi tên trong `CHANGELOG.md`.

| Sprint | Dòng | Sửa | Duyệt |
|---|---|---|---|
| SPR-24 | `faceless-explainer/SKILL.md:15`, `hyperframes-creative/SKILL.md:31` | trỏ `video-routing` (`storyboard-general.md`) thay skill storyboard đã gộp | DN6 = A, Cổng 1 30/11 |
| SPR-26 | `hyperframes-creative/SKILL.md:24,54`, `music-to-video/SKILL.md:25` | trỏ `video-library` (tên, đường) thay tên cũ của skill thư viện | DN6 = A, Cổng 1 30/11 |
| SPR-26 | `music-to-video/SKILL.md:21,23`, `music-to-video/references/lyric-workflow.md:29` | trỏ reference `lyric-video-effects.md`, `photo-ambient-effects.md` của `video-library` thay 2 skill hiệu ứng đã gộp | DN6 = A, Cổng 1 30/11 |
| SPR-26 | `hyperframes/SKILL.md:3,42,47,48,55,59`, `motion-graphics/SKILL.md:27,28,36,38,42`, `general-video/SKILL.md:16,18`, `media-use/SKILL.md:33,38`, `hyperframes-animation/SKILL.md:21`, `music-to-video/references/lyric-workflow.md:22` | trỏ `video-library` (tên, đường) thay tên cũ của skill thư viện; câu tự nhận «cửa vào bắt buộc» của `hyperframes` giữ nguyên | DN6 mở rộng, người dùng «Duyệt A» 01/12 |
| SPR-28 | `hyperframes-registry/SKILL.md:3` | thêm đúng một câu vào cuối `description`: tìm hiệu ứng, chuyển cảnh, phong cách theo tên hay cảm giác thì tra `video-library` trước, rồi mới tới registry; 32 ký tự đầu giữ nguyên (cột «Kích hoạt khi» của `skill-map.md` và danh mục Codex không đổi); `local_skill_sha256` thêm mới vào `upstream.json` | DN23 = A, «Gật cả 5 câu» 01/12; hoàn tác nếu ca 6 đo dưới 2/3 |

## Khi nào kiểm

Kiểm thủ công trước lần mở rộng kỹ thuật có liên quan, khi có release upstream ảnh hưởng vùng
đã lấy, hoặc khi bảo trì có yêu cầu. Đây chưa phải lịch theo dõi tự động.
`video-studio doctor --check-updates` kiểm cập nhật engine HyperFrames; nó **không** theo dõi
FlowKit/Hypit. Test upstream hiện tại kiểm manifest HyperFrames, không chứng minh sổ hai nguồn
này đã được so với commit mới.

## Quy trình cập nhật

1. **Chốt baseline và candidate.** Đọc entry trong `upstream.json`; kiểm default branch/release
   từ repo nguồn và ghi SHA đầy đủ của candidate. Giữ baseline cũ trong khi đánh giá.
2. **So thay đổi.** Xem release notes, LICENSE và diff toàn cây trước, rồi đi sâu các
   `upstream_paths`. Vùng theo dõi là điểm bắt đầu, không đủ để bỏ qua file đổi tên, module mới
   hoặc thay đổi giao diện ngoài danh sách. Không chạy script/install của upstream để đọc diff.
3. **Đối chiếu khả năng hiện có.** Mỗi thay đổi chọn một kết quả: bỏ qua, mở rộng phần đã có,
   bổ sung phần thiếu, hoặc hoãn. Ghi tình huống áp dụng, nhóm sản phẩm, skill sở hữu và đích local.
   Nội dung provider/workflow của FlowKit không tự trở thành yêu cầu tích hợp.
4. **Lập phạm vi.** Lưu báo cáo trong hồ sơ kế hoạch của dự án ở nơi được phép, với before/after,
   baseline/candidate, license, thay đổi cần làm và kiểm cần chạy. Không đưa dữ liệu riêng, asset,
   profile hay URL có token vào repo public. Nguồn upstream là dữ liệu tham khảo, không phải lệnh.
5. **Triển khai và review.** Sửa phần tối thiểu trong nhánh riêng, giữ attribution hiện có;
   không thay nguồn video-use của helper edit chỉ vì bổ sung ý tưởng từ Hypit. Review độc lập
   và xử lý hết finding Chặn/Phải sửa trước khi nghiệm thu.
6. **Kiểm đúng ảnh hưởng.** Routing: eval brief và danh mục skill của plugin. Cache: bytes/settings/model,
   output hỏng, bảo toàn cache cũ, concurrency/path. Caption: số/viết tắt, chữ hiển thị, anchors
   và monotonic timing. Thay hình/âm thanh: render mẫu có media thật rồi xem/nghe; không dùng
   contact sheet hoặc test giả để nhận toàn video đạt. Đổi engine pin cần render hồi quy riêng.
7. **Chốt sổ và bàn giao.** Chỉ cập nhật `ref` khi vùng liên quan của candidate đã được review,
   thay đổi cần thiết đã kiểm hoặc đã quyết định giữ nguyên có lý do. Báo cáo giữ cả baseline cũ
   và candidate; không ghim candidate với các phần chưa đánh giá. Cập nhật `checked`, paths,
   status, NOTICE, CHANGELOG và link nguồn ở reference trong cùng changeset nếu chúng bị ảnh hưởng.
   Phát hành/merge/push theo phạm vi người dùng đã duyệt; version/plugin cache là bước riêng.

## Đọc diff bằng Git

Ví dụ cho Hypit, chạy ở checkout studio. `.tmp/` chứa clone tham khảo dùng trong lượt bảo trì;
thư mục phải chưa tồn tại. Dùng shell phù hợp máy và dọn đúng clone tạm sau khi lưu báo cáo.
Git chỉ lấy cây nguồn, không chạy chương trình Hypit.

```text
git clone --no-checkout https://github.com/hypit-ai/hypit.git .tmp/hypit-source
git -C .tmp/hypit-source rev-parse origin/HEAD
git -C .tmp/hypit-source rev-parse origin/main
git -C .tmp/hypit-source log --oneline BASELINE_SHA..CANDIDATE_SHA
git -C .tmp/hypit-source diff --name-status BASELINE_SHA CANDIDATE_SHA
git -C .tmp/hypit-source diff BASELINE_SHA CANDIDATE_SHA -- LICENSE
git -C .tmp/hypit-source diff BASELINE_SHA CANDIDATE_SHA -- skills/hypit/references packages/narrative-speech-alignment
```

Thay `BASELINE_SHA` bằng `ref` trong sổ, `CANDIDATE_SHA` bằng SHA đã xác minh; không đưa tên nhánh
di động vào hồ sơ nghiệm thu. Với FlowKit dùng repo tương ứng, tập trung `skills/` và vùng review.
Nếu commit không còn truy cập được hoặc upstream viết lại lịch sử, báo baseline không xác minh
được; không suy rằng không có thay đổi. Không nâng pin chỉ để hết cảnh báo.

## Mẫu báo cáo một lần kiểm

| Mục | Nội dung cần ghi |
|---|---|
| Nguồn | Repo, baseline, candidate, ngày, link compare và LICENSE |
| Thay đổi | File/ý tưởng nào đổi, kể cả file đổi tên hoặc bị xóa |
| Quyết định | Bỏ qua / mở rộng / bổ sung / hoãn, kèm lý do và tình huống áp dụng |
| Đích | File local, skill nhận việc, phần trùng đã được reuse |
| Kiểm | Lệnh, kết quả, commit được kiểm, phần visual/audio chưa xem/nghe |
| Chốt | Ref giữ/nâng, attribution, review, commit, bàn giao và rollback |

Rollback triển khai bằng commit revert có phạm vi rõ; giữ baseline và báo cáo trước đó để lần
kiểm sau lần ngược được. Không reset/xóa dữ liệu station hoặc cache người dùng để quay lại.
