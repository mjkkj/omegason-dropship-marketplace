# Bước 0: đọc teardown thành bảng sự kiện

Kế hoạch chỉ tốt bằng bảng sự kiện. Viết `01-competitor-data/TEARDOWN-FACTS.md` trước mọi bước khác; các bước
sau trích từ file này chứ không đọc lại trang teardown.

## Lấy dữ liệu từ đâu

| Đầu vào user đưa | Cách đọc |
|---|---|
| Link artifact teardown (claude.ai/…/artifact/…) | `read_artifact` (trang lớn thì đọc theo `offset`/`limit`). Lấy số trong hero, các bảng, chú thích ảnh, mục Nguồn |
| Thư mục `<ws>/raw` của store-teardown | `python3 -I store-teardown/scripts/catalog_stats.py <raw>`; file `best_*.json`, `collections.json` dùng lại cho bước 2 |
| Chỉ có domain | Chạy skill `store-teardown` trước |
| Teardown cũ hơn 2 tuần | Kéo lại `best_*.json` và `collections.json` bằng `store-teardown/scripts/shopify_pull.py`; hạng bán chạy đổi nhanh |

Cần `best_*.json` cho bước chọn ngách. Nếu chỉ có artifact mà không có thư mục raw: chạy
`python3 -I store-teardown/scripts/shopify_pull.py <domain> <ws>/raw --pages 1` (vài phút, chỉ đọc JSON công khai).

## Khung TEARDOWN-FACTS.md

Mỗi dòng một sự kiện, kèm nguồn (endpoint, tag, collection, ad id, URL review). Suy luận thì ghi "(suy luận)".

1. **Mô hình:** POD hay có tồn kho; số sản phẩm, số loại sản phẩm, số vendor; cách sinh thiết kế (ma trận chủ đề × bố cục?).
2. **Giá:** bậc giá theo cỡ, giá gạch, add-on, test giá A/B và kết quả (đếm trong top 10/24/toàn bộ bán chạy).
3. **Họ bố cục / kiểu thiết kế:** tên từng họ, số lượng trong bán chạy, đặc điểm, điểm yếu nhìn thấy (rối ở cỡ nhỏ, chữ AI sai, chi tiết ngách sai…).
4. **Ngách:** trục chủ đề và % trong bán chạy; collection lớn nhất; độ sâu (bao nhiêu giống chó, bang…).
5. **Bán chạy:** top 24 (tên, hạng, giá, nhóm test, ngày tạo).
6. **Đang lên:** sản phẩm mới vào top, ad mới rank cao, đợt tung hàng gần nhất (ngày, số sản phẩm, loại).
7. **Nhịp vận hành:** tag `launch-*`, `wave*`, utm_campaign theo thời gian.
8. **Quảng cáo:** tổng ads, ads 3–7 ngày gần nhất, số page, định dạng creative, thế hệ caption, quốc gia.
9. **Khách phàn nàn gì:** đọc trang review của store (nếu có widget review công khai), Trustpilot, bình luận dưới ad. Đây là nguồn điểm thắng quan trọng nhất (vd "không phải quilt thật", "mỏng", "giao 3 tuần").
10. **Khoảng trống teardown đã nêu:** kênh không chạy, thị trường không bán, cá nhân hóa, trung thực về chất liệu…
11. **Không biết:** doanh thu thật, traffic thật, CPA của họ. Ghi rõ để không ai lấy suy đoán làm số liệu.

## Lỗi đã gặp
- Dùng con số trong hero teardown đã bị sửa ở thân bài: luôn lấy số ở thân bài hoặc dữ liệu thô.
- Đếm ngách chỉ theo collection: thiếu mẫu bán chạy nằm ngoài collection (xem `niche_pack.py --match`).
- Nhầm hạng WinningHunter với doanh số: viết "WH xếp #1", không viết "bán chạy nhất".
