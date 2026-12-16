# Hệ thống thiết kế gốc từ các họ bố cục của đối thủ

Mục tiêu: một thư viện 8–10 template của riêng mình, mỗi sản phẩm = 1 template × 1 ngách × 1 bảng màu × 1 câu chữ.
Template dựng trên các cấu trúc truyền thống, công khai của ngành hàng (với quilt: medallion, attic windows, row
quilt, album, hexagon, Dresden, sampler, stained glass…), không sao chép bố cục, hình hay câu chữ của đối thủ.

## 1. Mổ xẻ họ bố cục của đối thủ
Lấy ảnh mẫu từng họ trong teardown. Lập hai bảng:

| Họ làm đúng | Vì sao hiệu quả |
|---|---|
| Một chủ đề, nhiều cảnh | Người mua thấy "đúng con chó nhà mình" ở ít nhất một ô |

| Họ làm yếu | Mình làm khác |
|---|---|
| 12–20 ô bằng nhau, không điểm nhấn; rối trên feed | Mỗi template có một hình chính chiếm ≥ 30% diện tích |
| Chữ do AI vẽ: sai nét, không sửa được | Chữ dựng bằng font thật, ghép sau |
| Không cá nhân hóa | Vùng chữ tách lớp: thêm tên, năm, địa danh |
| Chi tiết ngách sai | Hồ sơ ngách có mục "người trong nghề soi" bắt buộc |

## 2. Nguyên tắc chung (viết thành mục 2 của TEMPLATE-LIBRARY.md)
1. Thu nhỏ còn 300 px vẫn thấy: loại sản phẩm, chủ đề, hình chính.
2. Ba tầng nhìn: hình chính; 4–8 hình phụ kể chuyện; chi tiết nhỏ cho người phóng to.
3. Bảng màu giới hạn 6–7 màu, có một màu neo đậm; hình chính dùng màu đậm nhất.
4. Chất liệu có thật của ngành hàng (vải quilt có thật, không vân lạ).
5. Chữ không do AI vẽ: prompt chừa dải trơn, script ghép chữ.
6. Ảnh thiết kế thẳng, phẳng, tràn khung, không nền, không đạo cụ.
7. Tỷ lệ ảnh = tỷ lệ file in của xưởng ngay từ đầu.
8. Vùng an toàn theo template của xưởng: chữ trong vùng an toàn của xưởng; hình được ra gần mép hơn nếu chấp nhận mất họa tiết viền. Ghi rõ mức nào xưởng chưa xác nhận.

## 3. Mỗi template ghi
Gốc cấu trúc truyền thống; bố cục trên lưới (vd 60 × 72 đơn vị) với kích thước hình chính, cảnh phụ, vùng chữ;
% diện tích hình chính; hợp ngách nào; cách cắt cho sản phẩm đi kèm; lỗi model hay mắc.

## 4. Khung prompt
Một khung chung (tiếng Anh): góc nhìn thẳng, cấu trúc, bố cục với tỷ lệ, hình chính với chi tiết người trong nghề,
cảnh phụ, khối cấu trúc có tên, chất liệu và bảng màu (tên + hex), đường chần, vùng chữ để trống, viền, dải ngoài
cùng không có nội dung, cấm chữ/logo/khuôn mặt cận. Mẫu đầy đủ cho quilt: `example-quilt-plan.md` mục 4.

## 5. Cổng duyệt 10 điểm (ưu tiên số 1 là điểm 1)
1. **Có chỗ nào vô lý không.** Lỗi đã gặp: chim mái có mặt nạ đen, chim không chân, loài sai vùng, lồng cà chua
   lộn ngược, chó dachshund thành beagle, chim bay sai môi trường, hươu có gạc mà lông còn đốm, hoa sai mùa, vật treo
   không treo vào đâu, đồ nghề lắp sai (ống bọc dây chỉ bọc một phần). Không chắc thì ghi "chưa chắc, cần người trong nghề xem".
2. Thu nhỏ 300 px vẫn đọc được.
3. Hình học đúng template (số ô, tỷ lệ); hình chính đạt % diện tích.
4. Không có chữ, logo do AI vẽ (soi xe cộ, bao bì, biển hiệu).
5. Bảng màu đúng.
6. Chi tiết ngách đúng theo hồ sơ.
7. Con vật, người, dụng cụ không dị dạng.
8. Trông như chất liệu thật (đường chần, mép đắp, độ phồng).
9. Không vi phạm vùng an toàn; không cắt mép.
10. Cắt cho sản phẩm đi kèm vẫn đẹp.

## 6. Hai chế độ sản xuất
- **A, sinh một lần:** một prompt ra cả mẫu, ghép chữ bằng script. Dùng cho test quảng cáo.
- **B, ghép mô-đun:** sinh từng ô ở độ phân giải cao, dựng khung bằng script. Dùng cho mẫu đã có đơn, mẫu cá nhân hóa, mẫu chế độ A không làm đúng hình học.

## 7. Bài học sản xuất (từ lần làm 84 mẫu quilt, 12/2026)
- Bản vẽ bố cục đưa vào model làm hình chính nhỏ (10–25%) ở các template nhiều ô. Không đưa bản vẽ cho các template
  đó; ép cỡ bằng câu chia băng tỷ lệ ("three vertical bands 20% / 60% / 20%", "hero row 50% of the height") hiệu quả
  hơn "at least one third".
- Tránh chữ "landscape" trong prompt: ảnh có thể ra khổ ngang 16:9.
- Ghi số ô hai lần; mô tả vị trí kiểu mặt đồng hồ cho bố cục vòng tròn.
- Sửa cục bộ (cắt vùng, phóng to 2–3 lần, sửa, dán lại mép mờ) tốt cho một chi tiết sai; không đổi được tư thế
  người và không làm to được hình chính: những lỗi đó phải tạo lại.
- Chi phí tham khảo: khoảng $0.15 mỗi lần tạo hoặc sửa ảnh; một mẫu đạt tốn trung bình 2–3 lần.
- Tỷ lệ đạt lần đầu khoảng 60–75%. Kế hoạch sản lượng phải tính số lần làm lại.
- Đổi ảnh thì rà lại mô tả sản phẩm cho khớp.

## 8. Ảnh quảng cáo
Ảnh phẳng của thiết kế là creative số 1 (đối thủ đã chứng minh). Bản nâng cấp: sản phẩm đặt hoặc treo trong bối cảnh
liên quan gián tiếp tới thiết kế (ngoài trời hoặc trong nhà) để tăng CTR. Dựng bằng model sửa ảnh, rồi kiểm sản
phẩm còn giữ đúng thiết kế (so khớp đặc trưng, SSIM), không nghiêng quá 6%, không bị khung cắt, đạo cụ không che góc.
Năm, tên trên ảnh quảng cáo sai một chữ số không quan trọng vì khách sẽ tự điền; chỗ vô lý trong thiết kế mới quan trọng.
