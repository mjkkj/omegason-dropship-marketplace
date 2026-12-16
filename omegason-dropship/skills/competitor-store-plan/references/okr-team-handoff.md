# OKR, team bot, rủi ro, kế hoạch tổng, trang báo cáo, bàn giao

## 1. OKR tháng đầu (`07-okr/OKR-THANG-1.md`)
Câu mở: tháng đầu là tháng dựng hệ thống và tìm mẫu thắng, chưa phải tháng lấy lãi.

**Bảng giả định cần chủ store xác nhận** (đặt đầu file): ngân sách quảng cáo theo kênh, ngân sách mẫu thử và công cụ,
tên thương hiệu và tên miền, xưởng, thị trường. Mỗi dòng ghi giá trị đang dùng và vì sao cần xác nhận.
Thêm hai lưu ý: lãi lỗ (biên gộp, ROAS hòa vốn so với ngưỡng giữ/tăng) và mùa vụ (mở bán trước hay sau dịp lớn).

Bốn mục tiêu, mỗi mục 4–6 kết quả then chốt có chỉ tiêu, hạn (ngày thứ mấy), người phụ trách:
- **O1 Store chạy thật và đáng tin:** store mở bán; đo lường 3 kênh; tốc độ trang trên điện thoại; mẫu thử nhận và chấm; xưởng trả lời câu hỏi mở.
- **O2 Danh mục đẹp và đúng:** thư viện template; hồ sơ ngách; số mẫu qua cổng duyệt; tỷ lệ đạt lần đầu; mẫu cá nhân hóa; người trong nghề xem mẫu.
- **O3 Hệ thống bán ba kênh tìm ra mẫu thắng:** số ad test (theo quy tắc 37%, đợt 2–3 chỉ cho mẫu còn sống); pin và catalog; sản phẩm được duyệt trên Merchant Center; số đơn (ghi rõ ước tính từ ngân sách / CPA giả định); số mẫu thắng; mỗi quyết định có Decision Record.
- **O4 Team bot vận hành ổn định:** nhập bot và routine; tỷ lệ routine chạy đúng lịch; thời gian chủ store duyệt mỗi ngày; bản bài học mỗi tuần.

Lịch 30 ngày theo tuần (trọng tâm, cột mốc). Cách chấm: thang 0–1,0 mỗi thứ Hai; ≥ 0,7 là đạt; dưới 0,4 giữa tháng thì đề xuất cắt hoặc dồn lực.

## 2. Team bot (`05-agent-team/`)
Vai trò mẫu (đổi tên tùy nền tảng bot):

| Vai trò | Việc chính | Phải xin duyệt khi |
|---|---|---|
| Điều phối | OKR, chia việc, bản tin sáng, gom yêu cầu duyệt | (là người gom yêu cầu) |
| Nghiên cứu ngách | Hồ sơ ngách, đề xuất ngách mới | chọn ngách |
| Giám đốc nghệ thuật | Template, bảng màu, prompt | đổi template |
| Sản xuất thiết kế | Tạo ảnh, ghép chữ, file in | chi phí tạo ảnh vượt mức lô |
| Kiểm định | Cổng duyệt ảnh và trang sản phẩm | (có quyền trả lại) |
| Sản phẩm và store | Trang sản phẩm, collection, giá | chuyển nháp sang bán, đổi giá |
| Xưởng và đơn hàng | Xưởng, mẫu thử, đơn, khách | mọi khoản chi, gửi tin thay chủ store |
| Quảng cáo Meta | Campaign, creative, caption | bật, tắt, đổi ngân sách |
| Pinterest và Google | Pin, feed, Shopping, Search, SEO | bật, tắt, đổi ngân sách |
| Số liệu và đối thủ | Bản tin ngày, đề xuất dừng/giữ/tăng, theo dõi đối thủ | (chỉ đề xuất) |

Luồng: nghiên cứu → nghệ thuật → sản xuất → kiểm định → store → quảng cáo → số liệu → điều phối → chủ store.
Gói nhập: mô tả team, cấu hình (yaml), mỗi vai trò một skill có tài liệu của kế hoạch, routine theo lịch, luật an toàn
(xin duyệt, không ghi khóa API, file in chỉ khi có đơn, thiết kế nguyên bản). Không biết định dạng nền tảng bot thì hỏi
user hoặc đọc tài liệu của nền tảng; không đoán định dạng nhập.

## 3. Rủi ro (mục 4 kế hoạch tổng)
Bảng: rủi ro | mức (cao, vừa, thấp) | cách xử lý. Luôn xét: chất lượng in thật kém ảnh; một file cho nhiều cỡ; độ
nét ở cỡ lớn; cách giặt và chất liệu; chi tiết ngách sai; tài khoản quảng cáo mới bị hạn chế; slogan trùng nhãn hiệu;
đối thủ chép lại; giao hàng chậm mùa cao điểm.

## 4. Kế hoạch tổng (`00-MASTER-PLAN.md`)
Mẫu: `assets/master-plan-template.md`. Bảng việc theo nhóm A–I: A nền tảng và quyết định của chủ store; B hệ thống
thiết kế; C nghiên cứu ngách; D sản phẩm; E xưởng và vận hành; F store; G kênh bán; H team bot; I mục tiêu.
Trạng thái ✅ đã xong · 🔶 có bản đầu · ⬜ chưa làm. Mỗi dòng ✅ có đường dẫn kết quả. Cập nhật file này mỗi khi xong
một việc; `plan_check.py` bắt đường dẫn sai.
Thêm `09-decisions/` (nhật ký quyết định, mỗi quyết định một file: ngày, ai, chọn gì, vì sao, số liệu kèm theo).

## 5. Trang báo cáo (artifact riêng tư)
Mục: hero (tên dự án, một câu chiến lược, 4 con số: số ngách, số template, số mẫu, ngân sách) · thắng họ ở đâu, học
họ ở đâu (bảng có bằng chứng) · template gốc (ảnh mẫu nếu có) · ngách và mẫu đã làm · dây chuyền làm một mẫu và chi
phí · team bot · xưởng và lãi lỗ · kênh bán, quy tắc 37%, test theo lô, bảng mô phỏng (ghi giả định) · OKR · việc cần
chủ store quyết. Ví dụ bố cục: `assets/example-plan-report.html` (trang đã làm cho store quilt; ảnh không kèm theo).
Kiểm bằng `node scripts/check_page.js <site>/index.html <shots>` (0 lỗi, 0 ảnh vỡ, không tràn ở 400 px, sáng và tối) rồi publish.

## 6. Bàn giao cho team bot (`HANDOFF.md`)
Mục: bộ file gồm các gói nào và giải nén thế nào; cài đặt (nhập team, thư viện Python, khóa API đặt bằng biến môi
trường, chạy script từ thư mục dự án); bảng lệnh hằng ngày kèm chi phí; dự án đang ở đâu; việc còn dở theo thứ tự;
bài học sản xuất; ranh giới đã đặt.
Đóng gói: tách tài liệu (nhỏ) khỏi ảnh (lớn); không đưa vào gói dữ liệu thô của xưởng, thư mục nháp `_work`, khóa.
Kiểm: mọi file mà hồ sơ sản phẩm tham chiếu có trong các gói (0 thiếu); giải nén ra thư mục trống và chạy thử 2–3
lệnh hằng ngày. Ghi rõ những gì chưa từng chạy thử trên máy thật.
