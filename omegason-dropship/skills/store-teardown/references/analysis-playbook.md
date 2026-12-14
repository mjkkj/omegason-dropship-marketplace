# Đọc tín hiệu từ dữ liệu công khai

Mục tiêu: biến JSON thô thành **nhận định có bằng chứng**. Mỗi câu trong báo cáo phải chỉ ra được nó đến từ đâu (endpoint, tag, collection, ad id). Nếu là suy luận thì ghi rõ là suy luận.

## 1. Mô hình kinh doanh (mục "Mô hình")
| Câu hỏi | Nhìn vào đâu |
|---|---|
| POD hay hàng có sẵn? | Số sp khổng lồ (hàng chục nghìn) + 1 vendor + mã SKU kiểu `TD000123-QB` → POD/in theo yêu cầu, thiết kế sinh hàng loạt. Vài trăm sp, nhiều vendor → dropship/bán lẻ. |
| Nền tảng sinh thiết kế | Tiêu đề lặp theo khuôn ("<Chủ đề> <Họ layout> Quilt Blanket") → ma trận chủ đề × layout. |
| Đường đi tiền | Giá gốc / compare_at, add-on (gói quà, bảo hiểm, ưu tiên in), upsell sp đi kèm cùng mẫu. |
| Nhiều page / nhiều store? | Tên page quảng cáo gần giống nhau, ngày tạo dồn cục → mạng lưới page để scale và né giới hạn. |

Vẽ thành flow 5–7 bước: nguồn chủ đề → sinh thiết kế → đăng hàng loạt → test quảng cáo → lọc winner → mở rộng (sản phẩm đi kèm, thị trường mới).

## 2. Sản phẩm (đi sâu)
- **Quy mô từng dòng:** `products_count` của các collection theo loại sp (chính xác hơn đếm sp đã kéo).
- **Bậc giá:** option Size/Variant + giá từng bậc + compare_at. Lập bảng size → kích thước → giá.
- **Test giá A/B:** tìm tag `price-test-a/b`, `ab-*`, `variant-*`. Đếm trong top 10/24/toàn bộ bestseller nhóm nào chiếm nhiều hơn. Báo cáo đúng con số (vd "5/10 top 10"), không làm tròn thành xu hướng mạnh nếu không có.
- **Họ layout / kiểu thiết kế:** bóc tiêu đề bằng regex bỏ mã SKU, gom theo cụm từ lặp (Sampler, Patch-Block, Log Cabin…). Mỗi họ: số lượng trong bestseller + 1 ảnh mẫu.
- **Sản phẩm đi kèm (matching pieces):** cùng mẫu in ra nhiều loại (gối, khăn bàn, thảm) → tăng AOV không tốn thiết kế mới.
- **Mô tả sp:** đọc `body_html` 3–4 sp bán chạy: chất liệu thật hay "in hình quilt", lời hứa, chính sách.

## 3. Ngách
- Tag chủ đề (`*-theme-*`, `*-state-*`, `*-breed-*`…) đếm trong bestseller → % theo trục (thú cưng, địa danh, nghề, sở thích, lễ).
- Collection lớn nhất theo chủ đề → nơi họ đặt cược.
- Bản đồ ngách: trục × độ sâu (bao nhiêu biến thể con, vd 50 bang, 200 giống chó).

## 4. Bán chạy & đang lên
- **Bán chạy:** thứ tự sp trong collection kiểu `best-selling-*` (Shopify thường sắp theo doanh số nếu collection để sort best-selling; nếu là collection thủ công có tag kiểu `top240-90d` thì đó là danh sách họ tự chọn). Ghi rõ đây là tín hiệu do store công bố, không phải doanh thu thật.
- **Đang lên:** giao giữa (a) sp tạo gần đây trong bestseller, (b) quảng cáo mới bắt đầu nhưng rank cao / được đánh dấu upscaling, (c) đợt tag launch mới nhất.
- **Đợt tung hàng:** histogram `created_at` theo ngày của trang products mới nhất → "ngày X tung N sp loại Y".
- **Tag vận hành:** `launch-YYYYMMDD-*`, `wave*`, `sold-*`, `*-expansion`, `gap-*` cho biết lịch và lý do tung hàng. Ghép với utm_campaign của quảng cáo để dựng timeline.

## 5. Cách chạy quảng cáo
- Tổng số ads, số ads thấy trong 3–7 ngày gần nhất (nhịp hiện tại).
- Số page + ngày tạo page; page nào gánh nhiều ads.
- utm_campaign → tên chiến dịch nội bộ (test 100 sp, mở rộng top 240, quốc tế, đẩy video…).
- Định dạng creative: ảnh đơn sp, ảnh lifestyle, carousel, video; mỗi sp bao nhiêu creative; headline đổi thế nào.
- Các thế hệ copy: nhóm caption theo thời gian, rút ra công thức từng giai đoạn.
- Quốc gia chạy (US-only hay đã mở NZ/IE/UK/AU…).

## 6. Playbook copy
Biến các phát hiện trên thành 6–8 bước làm được ngay cho Omegason, kèm: ngách nên vào theo tầng (đánh ngay / thử / tránh), prompt sinh thiết kế mẫu, ngân sách test gợi ý, và **khoảng trống** đối thủ chưa làm. Ghi rõ đây là đề xuất, chưa kiểm chứng.

## Cạm bẫy
- `products.json` chỉ trả sp mới nhất; đừng suy toàn bộ catalog từ 1.000 sp đầu.
- Rank WinningHunter là thứ hạng nội bộ của WH, không phải chi tiêu.
- Không có doanh thu/traffic thật trừ khi có nguồn (WH get_store_details, Similarweb) — nêu rõ trong mục Nguồn & rủi ro.
- Sửa số liệu ngay khi kiểm lại thấy sai; số trong hero phải khớp số trong thân bài.
