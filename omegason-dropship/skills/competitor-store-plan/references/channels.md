# Kênh bán và quy tắc ra quyết định

Kết quả: `06-channels/META-ADS-PLAYBOOK.md`, `06-channels/PINTEREST-GOOGLE-PLAYBOOK.md`,
`06-channels/RULE-37-KILL-SCALE.md` + `rule37.py`, `06-channels/FLAT-DESIGN-TEST.md` + `adscore.py`
(chép từ `references/` và `scripts/` của skill, rồi thay số của kế hoạch này).
Mọi ngưỡng số lấy từ `thresholds.yaml`; không ghi số cứng ở chỗ khác. Chỗ nào kế hoạch khác `thresholds.yaml` thì
liệt kê để chủ store duyệt; không sửa file đó.

## 1. Meta: học gì từ đối thủ
Bảng 3 cột "Họ làm | Bằng chứng (từ teardown) | Mình làm". Thường gặp: rải rất nhiều mẫu mỗi mẫu một ad ảnh đơn
(mình: ít mẫu hơn, mỗi mẫu 3 creative); ảnh phẳng sản phẩm là creative chính (giữ); caption nói về người nhận (dùng
giọng này, lấy câu từ hồ sơ ngách); mở nhiều nước cho ngách nhỏ (tháng đầu chỉ một thị trường); mạng nhiều page
(tháng đầu 1 page chính + 1 dự phòng).

## 2. Cấu trúc tài khoản
- 1 campaign test mỗi ngách, mục tiêu Sales, tối ưu Purchase, ngân sách cấp campaign.
- 1 ad set nhắm rộng mỗi campaign (giữ mốc). Ad set theo sở thích chỉ mở ở pha Nhảy cho ngách đang giữ hoặc tăng.
- 4 mẫu × 3 creative = 12 ad, bật theo đợt: đợt 1 chỉ 4 ad ảnh phẳng; đợt 2, 3 chỉ cho mẫu còn sống.
- 1 campaign scale chung (chỉ nhận ad được phán TĂNG); 1 campaign retarget nhỏ (xem hoặc thêm giỏ 14 ngày, catalog).

## 3. Creative và caption
Ba creative mỗi mẫu: (1) ảnh toàn sản phẩm trong bối cảnh, 4:5, không chữ đè; (2) cận cảnh hình chính + câu chữ, 1:1;
(3) video 8–12 giây 9:16 dựng từ ảnh tĩnh.
Caption 3 câu: gọi đúng người mua bằng cảm xúc ở mục 2 hồ sơ ngách; sản phẩm có gì người trong ngách nhận ra; dịp
tặng + thời gian giao thật. Cấm: "perfect gift", đếm ngược giả, giảm giá ảo, chữ sai sự thật về chất liệu. Không
nhắm hay ám chỉ đặc điểm cá nhân ("Are you grieving?"). Quảng cáo tưởng nhớ không dùng giọng khuyến mãi.

## 4. Vòng test 20 ngày theo quy tắc 37%
| Pha | Ngày | Việc |
|---|---|---|
| Nhìn | 1–8 | Bật mọi campaign test, ngân sách chia đều, không tăng, không so; chỉ dừng theo quy tắc dừng cứng |
| Đặt mốc | 9 | `rule37.py decide` cấp ngách và cấp ad; ghi mốc; dừng ứng viên chưa có đơn và thua mốc quá 37% |
| Nhảy | 9–14 | Bật creative đợt 2 cho mẫu còn sống; xét mỗi 2 ngày |
| Nhảy | 15–20 | Ad được phán TĂNG sang campaign scale, tăng theo `scale_step_pct` |
| Kết vòng | 20 | Chưa ai được tăng thì xét ứng viên giữ mốc; viết bản bài học |
Chi tiết thuật toán: `references/rule-37-kill-scale.md`. Test thiết kế theo lô (1 campaign CBO, 1 ad set, 10 ad ảnh,
chấm CPM/CTR/CPC/CPP so với mốc cùng tuổi 1/7/14/30 ngày): `references/flat-design-test.md`.

## 5. Mô phỏng với số của kế hoạch
`python3 -I scripts/rule37.py simulate --niches <n> --days 20 --budget <B> --aov <giá trị đơn> --margin <biên trước phí %> --cpa <CPA giả định>`

- **CPA giả định** là tiền quảng cáo bỏ ra để có một đơn mà một ngách sẽ có nếu chạy đủ lâu. Mô phỏng rút CPA của mỗi
  ngách ngẫu nhiên quanh trung vị này; "ngách tốt thật" là ngách có ROAS thật ≥ ngưỡng tăng. Chưa có số thật thì
  chọn trung vị khắt khe (khoảng 1,5–2 lần CPA hòa vốn) và ghi rõ là giả định; thay bằng CPA thật sau 1–2 tuần.
- Bảng mô phỏng dẫn tới 5 việc, ghi vào kế hoạch:
  1. Không chia đều ngân sách; mọi cách có quy tắc dừng đều lỗ ít hơn.
  2. Chọn độ dài pha Nhìn theo tiền mặt và kế hoạch scale: pha Nhìn ngắn lỗ ít hơn nhưng dừng oan ngách tốt nhiều
     hơn. 37% đáng giá khi một ngách thắng mang về lãi lớn hơn phần lỗ thêm chia cho phần ngách tốt giữ lại thêm.
     Tiền mặt eo hẹp: 20%. Không nên xuống 10%.
  3. Đặt trước mức lỗ tối đa của tháng test (học phí) cộng chi phí làm ảnh.
  4. Thay CPA giả định bằng số thật sau 1–2 tuần rồi chạy lại; CPA thật dưới mức hòa vốn thì nới quy tắc, cao gấp đôi
     thì xem lại giá, giá trị đơn, ngách trước khi bàn quy tắc.
  5. Liệt kê chỗ quy tắc khác `thresholds.yaml` để chủ store duyệt trước khi bot áp.
  Quy tắc chỉ cắt lỗ. Lãi đến từ CPA thấp hơn: creative tốt hơn, giá trị đơn cao hơn (sản phẩm đi kèm, mua 2).

## 6. Pinterest và Google (thường là khoảng trống của đối thủ)
- Pinterest: tài khoản business, xác minh domain, tag, catalog; 10 pin mỗi mẫu (ảnh phẳng, cận cảnh, bối cảnh, theo
  dịp); board theo ngách và theo dịp; chiến dịch Shopping khi catalog đồng bộ.
- Google: Merchant Center, feed có GTIN/brand/product_type đúng, tiêu đề bắt đầu bằng từ khóa ngách; Standard
  Shopping + Search từ khóa ý định mua (lấy từ mục 8 hồ sơ ngách); trang giải thích kiểu sản phẩm cho SEO.

## 7. Đo lường
Pixel + Conversions API, GA4, Pinterest tag; một đơn thử ghi nhận đủ trên cả ba.
UTM: `utm_source=<kênh>&utm_medium=paid&utm_campaign=<ngách>_<wave>&utm_content=<SKU>_<creative>`. Tag sản phẩm
`wave:YYYYMMDD` để nối đợt tung hàng với chiến dịch (cách đối thủ dùng `launch-YYYYMMDD`).
