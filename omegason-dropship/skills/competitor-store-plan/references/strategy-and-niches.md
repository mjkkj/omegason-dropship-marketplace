# Chiến lược và chọn ngách

## 1. Tìm điểm thắng và điểm học theo

Đi qua từng dòng TEARDOWN-FACTS và hỏi ba câu:

| Câu hỏi | Kết quả ghi vào |
|---|---|
| Điều này giúp họ bán được? (tốc độ, quy mô, giá, cách chạy ads) | "Đối thủ thắng nhờ" + "Mình học theo" nếu làm được với quy mô của mình |
| Điều này làm khách khó chịu hoặc bỏ đi? (review xấu, thiết kế rối, chi tiết sai, giao chậm) | "Mình thắng ở" |
| Họ bỏ trống chỗ nào? (kênh, thị trường, cá nhân hóa, sản phẩm đi kèm) | "Mình thắng ở" hoặc việc tháng 2 |

Các trục điểm thắng hay gặp với store POD quy mô lớn:
1. **Thiết kế đọc được ở cỡ nhỏ:** một hình chính rõ thay vì lưới ô bằng nhau.
2. **Đúng chi tiết ngách:** người nhận quà là người trong ngách và sẽ soi (dụng cụ nghề, giống loài, địa danh).
3. **Chữ thật và cá nhân hóa:** chữ dựng bằng font thật, ghép sau khi tạo ảnh; tên, năm, địa danh.
4. **Trung thực về sản phẩm:** ghi đúng cái gì in, cái gì thật; thời gian giao thật.
5. **Kênh bị bỏ trống:** Pinterest, Google Shopping, email.
6. **Tốc độ phản ứng:** nhân mẫu thắng sang sản phẩm đi kèm, ngách gần.

Điểm học theo thường là: một chủ đề nhiều cảnh, câu chữ ngắn trên sản phẩm, tên sản phẩm là từ khóa ngách viết
thẳng, tag theo đợt tung hàng để đo, nhân mẫu thắng sang sản phẩm đi kèm.

Giới hạn: 4–6 điểm thắng, 3–5 điểm học. Mỗi điểm một câu + bằng chứng.

## 2. Chọn ngách

### Bảng ứng viên
`niche_scan.py` cho bảng: hits (mẫu trong bán chạy), top50, hạng cao nhất, catalog (họ đã làm bao nhiêu mẫu),
/100sp (mật độ), điểm. Đọc bảng:
- **Collection lồng nhau** (`dogs` và `dachshund`, `birds` và `cardinals`): chọn ngách hẹp, có người mua tự nhận
  mình thuộc về ("dachshund mom"), không chọn ngách rộng.
- **Mật độ cao, catalog nhỏ** (vd thợ đường dây: 27 sản phẩm mà có mẫu hạng 2): cầu mạnh, đối thủ chưa đào sâu → ưu tiên.
- **Catalog lớn, hits nhiều** (vd bang Texas 456 sản phẩm): cầu đã được chứng minh nhưng cạnh tranh trong chính store
  họ cao → vào bằng khoảng trống cụ thể (vùng bị bỏ quên, người xa quê).
- **Khớp nhầm:** tên họ bố cục hoặc chữ chung ("star", "cabin", "garden" trong tên bố cục) → dùng `--strip`.

### Chấm 10–12 ứng viên (mỗi tiêu chí 1–5)

| Tiêu chí | 5 điểm khi |
|---|---|
| Bằng chứng bán chạy | Có mẫu trong top 50, hoặc từ 4 mẫu trong danh sách bán chạy (đếm cả mẫu ngoài collection) |
| Cảm xúc người mua | Quà cho bản sắc (nghề, thú cưng, quê hương, tưởng nhớ); người mua tự nhận mình thuộc nhóm |
| Khoảng trống | Gói dữ liệu cho thấy họ chưa làm góc nào đó (giọng người vợ, cá nhân hóa, vùng bị bỏ quên) |
| Hợp hệ thống thiết kế | Hình chính rõ, vẽ được bằng template gốc |
| Rủi ro thấp | Không dính nhãn hiệu, logo, đội thể thao, nhân vật; chi tiết ngành không quá khó vẽ đúng |
| Mùa vụ | Có dịp tặng trong 60 ngày tới, hoặc quanh năm |

Chọn 6 ngách có tổng điểm cao nhất, phủ ít nhất 3 trục (nghề, thú cưng/động vật, địa danh, sở thích). 4 ngách điểm
kế tiếp là dự bị. Ghi bảng chấm vào `01-competitor-data/NICHE-SCORING.md`.

### Bảng trong kế hoạch tổng
| Ngách | Bằng chứng từ đối thủ | Khoảng trống mình đánh vào |
|---|---|---|
| Dachshund | Giống chó số 1 của họ: 6 mẫu trong top 240, 491 sản phẩm | Hài hước về hành vi, tưởng nhớ, chọn kiểu lông, cá nhân hóa |

Nói đúng con số: lần đầu làm từng viết "ngách thợ đường dây chỉ có một mẫu bán chạy" trong khi thật ra có 3, một
mẫu hạng 2 toàn store (nằm ngoài collection `lineworkers`). Phải đính chính trong kế hoạch.
