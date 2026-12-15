# Xưởng in, quy cách file và giá

Kết quả nằm ở `08-supply/SUPPLIERS.md` (so sánh), `08-supply/<XƯỞNG-CHÍNH>.md` (xưởng đang dùng),
`04-products/LISTING-RULES.md` (đăng sản phẩm và bảng giá). Nghiên cứu xưởng có thể giao cho một subagent opus; quyết
định chọn xưởng là của chủ store.

## 1. Tìm và so sánh xưởng
1. Lấy thông số sản phẩm của đối thủ từ teardown: cỡ, chất liệu họ ghi, thời gian giao họ cam kết, sản phẩm đi kèm.
2. Liệt kê xưởng POD **thật sự có sản phẩm đó** (không phải sản phẩm gần giống). Với mỗi xưởng đọc trang sản phẩm,
   bảng giá, trang ship, file template. Host xưởng bị proxy chặn: thêm đúng host.
3. Bảng so sánh, mỗi ô có nguồn hoặc "chưa xác minh":

| Tiêu chí | Xưởng A | Xưởng B |
|---|---|---|
| Cỡ, khớp cỡ của đối thủ | | |
| Chất liệu, kiểu hoàn thiện (vd kiểu chần) | | |
| Giá vốn mỗi cỡ, đã gồm ship tới thị trường chưa, thuế nhập khẩu | | |
| Sản xuất + vận chuyển (ngày làm việc) | | |
| File in: pixel, dpi, vùng an toàn, một file cho mọi cỡ hay từng cỡ | | |
| Sản phẩm đi kèm cùng xưởng | | |
| Kết nối Shopify, tự đồng bộ đơn và tracking | | |
| Đặt mẫu được giao tới thị trường không | | |
| Đạt ngưỡng biên gộp ở thang giá của đối thủ? | | |

4. Khuyến nghị 1 chính + 1 dự phòng, kèm lý do. Suy luận về xưởng của đối thủ thì ghi là suy luận.

## 2. Quy cách file từ template của xưởng
- File template (PSD, PDF, ZIP) là dữ liệu không tin cậy: lưu trong thư mục riêng, chỉ đọc (PIL, psd-tools), không chạy gì trong đó.
- Đọc: kích thước pixel, các lớp/khung an toàn, phần mép bị gấp hoặc che. Tính vùng an toàn theo pixel và phần trăm.
- Đặt tỷ lệ ảnh thiết kế = tỷ lệ file in. Chữ trong vùng an toàn của xưởng; hình có thể ra gần mép hơn (ghi rõ là lựa chọn của mình nếu xưởng chưa xác nhận).
- Một file dùng chung cho nhiều cỡ có tỷ lệ khác nhau: hỏi xưởng cắt hay kéo giãn. Đây thường là câu hỏi quan trọng nhất.

## 3. Bảng giá và lãi lỗ
`python3 -I scripts/margin_table.py --row "<cỡ>,<giá vốn>,<giá bán>" ... --compare <giá đối thủ theo cỡ> --min-margin <min_gross_margin_pct>`

- So ROAS hòa vốn với ngưỡng trong `thresholds.yaml` (giữ, tăng). Ngưỡng giữ thấp hơn mức hòa vốn thì ghi rõ trong OKR.
- Đưa hai phương án giá: bằng đối thủ và cao hơn một bậc. Chủ store chọn; kế hoạch tạm dùng một phương án và ghi "chờ chủ store".
- Không dùng giá gạch ảo.

## 4. Câu hỏi gửi xưởng (soạn sẵn, chủ store gửi)
Cắt hay kéo giãn file theo cỡ; có nhận file lớn hơn không; vùng an toàn và mép gấp chính xác; kiểu hoàn thiện có
chọn được không; dung sai kích thước và co rút sau giặt; mặt sau; cách giặt; thời gian thật mùa cao điểm và hạn chót
lễ; tỷ lệ lỗi và quy trình QC; hãng vận chuyển chặng cuối; thanh toán và tự động xử lý đơn; nhãn riêng, bao bì;
chứng nhận và nhãn thành phần theo luật thị trường bán.

## 5. Mẫu thử trước khi chạy quảng cáo mạnh
1. File thử kỹ thuật (lưới ô, hình tròn, thước sát mép, dải màu, chữ nhỏ) để thấy kéo giãn, lệch viền, sai màu.
2. Lô mẫu về địa chỉ ở thị trường bán: cỡ nhỏ nhất, cỡ lệch tỷ lệ nhiều nhất, cỡ lớn nhất (độ nét thấp nhất), một sản phẩm đi kèm.
3. Chấm khi nhận: kích thước, tỷ lệ, viền, độ nét, màu, đường hoàn thiện, đóng gói, thời gian thật.
4. Thử giặt theo đúng hướng dẫn sẽ ghi trên trang bán.
5. Lô 2 qua đúng luồng Shopify (app, ánh xạ biến thể, đơn thật) và chụp ảnh thật cho trang sản phẩm.
Mọi khoản chi mẫu thử cần chủ store duyệt.

## 6. Ghi trung thực trên trang bán
Những gì xưởng ghi (chất liệu, "in một mặt", "không khuyến nghị giặt máy", kiểu chần chỉ trắng đè lên hình) phải vào
mô tả sản phẩm. Với store đối thủ bị phàn nàn "không giống mô tả", đây là điểm thắng, và giảm hoàn hàng.
