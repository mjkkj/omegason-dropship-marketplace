---
name: store-teardown
description: >
  Teardown (mổ xẻ) toàn diện một store Shopify đối thủ chỉ từ domain — mô hình kinh doanh,
  danh mục & bậc giá, test giá A/B, họ thiết kế, ngách, sản phẩm bán chạy và ĐANG LÊN, lịch tung
  hàng, cách họ chạy quảng cáo (page, utm, creative, thế hệ copy) — rồi xuất báo cáo artifact
  đẹp, có ẢNH SẢN PHẨM + ẢNH QUẢNG CÁO thật và playbook "copy cách làm + ngách" cho Omegason.
  Dùng skill này khi user đưa một URL/domain store và nói "phân tích store này", "teardown",
  "mổ xẻ đối thủ", "phân tích mô hình kinh doanh", "sản phẩm nào đang lên", "họ chạy ads thế nào",
  "làm báo cáo chi tiết store X", "copy cách làm của store này", kể cả khi user không nói chữ
  "teardown". Khác store-intel (bắt đầu từ link WinningHunter, tập trung ads): skill này bắt đầu
  từ domain, khai thác catalog Shopify công khai và đi sâu sản phẩm + sản phẩm đang lên.
language: vi
---

# Store Teardown — domain → báo cáo mổ xẻ có hình ảnh

Đầu vào: một domain Shopify (vd `littlequilthouse.com`). Đầu ra: một artifact (trang web riêng tư) tiếng Việt với ảnh thật, số liệu có nguồn và playbook làm theo. Ví dụ đầy đủ đã làm: `assets/example-report.html`; tóm tắt phát hiện trong `references/example-littlequilthouse.md` — đọc để biết độ sâu cần đạt.

Giá trị của báo cáo nằm ở **bằng chứng** (tag, collection, utm, ngày tạo, ad id) chứ không ở nhận xét chung chung. Mỗi nhận định nên truy được về dữ liệu; chỗ nào suy luận thì nói là suy luận.

## Cần có
- **Mạng** tới domain store, `cdn.shopify.com`, `media.winninghunter.com`. Nếu proxy chặn: `get_environment` → nói một câu lý do → `update_environment` thêm đúng các host đó.
- **WinningHunter MCP** cho dữ liệu quảng cáo (không có thì vẫn làm phần catalog, ghi rõ thiếu phần ads).
- Python + PIL, Playwright (có sẵn trong môi trường cloud).
- Thư mục làm việc trong scratchpad: `<ws>/raw`, `<ws>/build/img`, `<ws>/build/vid`, `<ws>/site`.

## Quy trình

### 1. Kéo dữ liệu (chạy song song)
- Catalog: `python3 -I scripts/shopify_pull.py <domain> <ws>/raw` — sp mới nhất, toàn bộ collection (có `products_count`), collection bán chạy, mẫu mỗi dòng sp lớn. Nếu tên collection bán chạy lạ, tìm trong `collections.json` rồi kéo tay `/collections/<handle>/products.json?limit=250`.
- Quảng cáo: các lệnh WinningHunter trong `references/winninghunter.md` (store details, top ads, mới nhất, chạy lâu, đang scale). Chuyển kết quả thành bảng bằng `scripts/ads_extract.py`.
- Đọc `body_html` của 3–4 sp bán chạy qua `/products/<handle>.json` (chất liệu, lời hứa, add-on).

### 2. Phân tích
Chạy `python3 -I scripts/catalog_stats.py <ws>/raw` để có số liệu nền, rồi đào sâu theo `references/analysis-playbook.md`: mô hình → sản phẩm (quy mô, bậc giá, test A/B, họ layout, sp đi kèm) → ngách → bán chạy → **đang lên** (giao giữa sp mới trong bestseller, ad mới rank cao/upscaling, đợt launch mới nhất) → cách chạy ads → playbook.

Mục Sản phẩm và Đang lên là trọng tâm: dành nhiều ảnh và con số nhất cho hai mục này. Tự viết script nhỏ cho những phép đếm riêng của store (vd đếm theo bang, giống chó) — đừng ước lượng bằng mắt.

### 3. Ảnh
Lập `manifest.tsv` (`name<TAB>url`): ~12 ảnh hero, 1–3 ảnh mỗi loại sp, top 24 bestseller, ảnh mẫu mỗi họ layout, ~40–50 ảnh ad tiêu biểu, 1–2 video. Rồi `python3 -I scripts/fetch_images.py manifest.tsv <ws>/build/img`. Đặt tên có tiền tố rõ (`type_`, `best_`, `ad_n1`, `prod_`).

### 4. Dựng trang
- Đọc `guide` (topic `pages` và `design`) trước lần publish đầu của phiên.
- Theo cấu trúc 11 mục trong `references/report-design.md`; tái dùng CSS/component của `assets/example-report.html` nhưng **đổi bảng màu theo thương hiệu store** đang phân tích.
- Viết tên ảnh đầy đủ trong HTML/JS (`img/best_x.jpg` hoặc `'best_x'`), không ghép chuỗi.

### 5. Kiểm tra rồi publish
1. `python3 -I scripts/pack_site.py <ws>/build/index.html <ws>/build/img <ws>/site --vid <ws>/build/vid` → `site/files.json`; sửa mọi ảnh "THIẾU".
2. `node scripts/check_page.js <ws>/site/index.html <ws>/shots` → 0 lỗi console, 0 ảnh vỡ, không tràn ngang ở 400px; xem ảnh chụp sáng/tối.
3. Đối chiếu lại các con số chính (hero = thân bài = dữ liệu thô). Lần trước từng ghi nhầm tỉ lệ test giá và ngày tung hàng — kiểm lại bằng script trước khi publish.
4. `mcp__claude-artifacts__publish_files` với danh sách từ `files.json` (title "<Store> teardown", icon "report").

### 6. Trả lời user
Một câu nói trang là gì + link, tóm tắt 5–8 phát hiện chính (ưu tiên sản phẩm đang lên và cách chạy ads), rồi các lưu ý: không có doanh thu/traffic thật (trừ khi có nguồn), rank là của WinningHunter, playbook là đề xuất chưa kiểm chứng, host mạng đã thêm. Giữ `<ws>/raw`: bước tiếp theo là skill `competitor-store-plan` (teardown → kế hoạch dựng store cạnh tranh) dùng lại các file `best_*.json` và `collections.json`.

## Lưu ý
- Chỉ dùng dữ liệu công khai storefront và công cụ có quyền; không đăng nhập, không vượt rào.
- Playbook "copy" nghĩa là copy **cách làm và ngách**, không sao chép thiết kế, ảnh, tên thương hiệu của đối thủ — nhắc điều này trong mục rủi ro.
- Store không phải Shopify (JSON 404): bỏ bước 1 catalog, dựa vào WinningHunter + đọc trang bằng WebFetch, nói rõ giới hạn.
- Muốn lưu bộ dữ liệu cho lần sau (theo dõi đối thủ theo thời gian): giữ `<ws>/raw` và ghi ngày kéo vào mục Nguồn.
