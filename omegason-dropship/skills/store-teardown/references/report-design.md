# Cấu trúc & thiết kế báo cáo

Mẫu đã làm thật: `assets/example-report.html` (Little Quilt House). Tái dùng CSS + component (hero mosaic, nav dính, flow, bar ngang, card ảnh, bảng giá, timeline, lightbox, nút Copy prompt); thay nội dung và **đổi bảng màu theo thương hiệu store** để mỗi báo cáo có bản sắc riêng.

## Các mục (id dùng cho nav)
1. **Hero** — tên store, câu định vị 1 dòng, mosaic 8–12 ảnh sp thật, 4 con số lớn (tổng sp, số loại sp, tổng ads, số page…).
2. `#mo-hinh` Mô hình — flow 5–7 bước + 3–4 ý chốt.
3. `#san-pham` Sản phẩm — card từng loại sp (ảnh, số lượng, giá), bar quy mô, sp đi kèm, bảng size/giá, ô ghi chú test A/B.
4. `#layout` Họ thiết kế — lưới ảnh theo họ layout, số lượng trong bestseller.
5. `#ngach` Ngách — bar theo trục chủ đề, bar collection lớn, bản đồ ngách.
6. `#ban-chay` Bán chạy — gallery top 24 (ảnh, giá, nhóm test, ngày tạo).
7. `#dang-len` Đang lên — winner + ngày lên hạng, sp mới nổi, đợt tung hàng gần nhất, xu hướng.
8. `#ads` Quảng cáo (band màu đậm) — bar số ads theo page, timeline utm/tag, 4 kiểu creative có ảnh thật, video.
9. `#copy` Thế hệ copy — 4–5 giai đoạn caption với ví dụ thật.
10. `#playbook` Copy cách làm — 6–8 bước, prompt có nút Copy, ngách theo tầng, khoảng trống.
11. `#nguon` Nguồn & rủi ro — nguồn dữ liệu, giới hạn, rủi ro pháp lý/thương hiệu (không sao chép thiết kế/ảnh của họ).

Mục 2 (sản phẩm) và 3 (đang lên) là trọng tâm: nhiều ảnh, nhiều con số nhất.

## Quy tắc kỹ thuật (artifact)
- Đọc `guide` topic `pages` và `design` trước lần publish đầu của phiên.
- Ảnh/video phải là file của chính artifact (`publish_files`); URL ảnh ngoài bị chặn. Font Google được phép.
- Viết đường dẫn ảnh đầy đủ `img/<name>.jpg` hoặc tên trần đầy đủ (`'ad_n1'`) trong HTML/JS để `pack_site.py` bắt được. Bản mẫu cũ ghép tên kiểu `'ad_'+id` nên script không bắt hết ảnh của nó; khi tái dùng component, sửa thành tên đầy đủ.
- Có `<meta name="claude:search">`, hỗ trợ sáng/tối (`light-dark()`), không tràn ngang ở 400px.
- Ngôn ngữ báo cáo: theo ngôn ngữ người dùng (mặc định tiếng Việt), thuật ngữ quảng cáo giữ tiếng Anh khi quen dùng.
- Dung lượng: ảnh 560px q74, tổng ~10MB là ổn; video chỉ 1–2 cái tiêu biểu.

## Kiểm tra trước khi publish
`node scripts/check_page.js site/index.html shots/` → 0 lỗi console, 0 ảnh vỡ (ảnh lightbox rỗng được bỏ qua), scrollWidth = viewport ở 1280 và 400. Xem vài ảnh chụp: chữ trên nền màu đậm đọc được, số hero không xuống dòng xấu.
