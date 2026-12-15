> Tài liệu này viết cho store quilt (ví dụ Little Quilt House, 12/2026). Khi dùng cho store khác: giữ thuật toán, thay giá trị đơn, biên gộp, ngân sách, số ngách bằng số của kế hoạch mới rồi chạy lại `rule37.py simulate`.

# Quy tắc 37%: dừng, giữ, tăng ngân sách quảng cáo Meta

Áp cho bốn cấp: ngách, campaign, ad set, ad. Công cụ tính: `scripts/rule37.py` của skill. Ngưỡng tuyệt đối vẫn lấy từ `thresholds.yaml` của Omegason; tài liệu này thêm phần **khi nào được quyết** và **so với cái gì**.

**Nguồn.** Chủ store chỉ định video "Quy Luật 37%: Toán Học Chỉ Bạn Chính Xác Khi Nào Nên Chốt Người Yêu, Mua Nhà Hay Nhận Việc!" (kênh Axiom Math) làm nguyên tắc. Ngày 14/12/2026 YouTube chặn phiên làm việc bằng trang kiểm tra robot, nên chỉ đọc được tiêu đề và tên kênh, **chưa đọc được nội dung video**. Bộ quy tắc dưới đây dựng từ chính quy luật 37% (bài toán dừng tối ưu). Nếu video có biến thể hay ví dụ riêng cần đưa vào, dán lời thoại video để cập nhật.

## 1. Quy luật nói gì

Bài toán gốc: có N lựa chọn lần lượt đi qua, xem xong cái nào phải nhận hoặc bỏ ngay, bỏ rồi không quay lại được. Cách có xác suất chọn đúng cái tốt nhất cao nhất:

1. **Pha Nhìn:** bỏ qua khoảng 37% lựa chọn đầu (chính xác là N chia cho e, với e ≈ 2,718). Chỉ xem để biết "tốt" trông thế nào. Cái tốt nhất trong pha này là **mốc**.
2. **Pha Nhảy:** từ đó trở đi, gặp cái đầu tiên vượt mốc thì chọn ngay.

Kết quả với N lớn, đã kiểm lại bằng mô phỏng (`rule37.py simulate`):

| Chuyện xảy ra | Xác suất |
|---|---|
| Chọn đúng cái tốt nhất | khoảng 37% |
| Không cái nào vượt mốc (cái tốt nhất đã nằm trong pha Nhìn) | khoảng 37% |
| Chọn một cái vượt mốc nhưng chưa phải tốt nhất | khoảng 26% |

Với N nhỏ, số lựa chọn của pha Nhìn không đúng bằng 37% × N. Bảng chính xác:

| N | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 12 | 15 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Pha Nhìn | 0 | 1 | 1 | 2 | 2 | 2 | 3 | 3 | 3 | 4 | 5 | 7 |
| Xác suất chọn đúng cái tốt nhất | 50% | 50% | 46% | 43% | 43% | 41% | 41% | 41% | 40% | 40% | 39% | 38% |

Khi không biết trước N mà chỉ biết khoảng thời gian, quy luật áp theo thời gian: nhìn trong 37% thời gian đầu.

## 2. Quảng cáo khác bài toán gốc ở đâu

| Bài toán gốc | Quảng cáo Meta | Cách xử lý |
|---|---|---|
| Xem là biết ngay hơn kém | Số liệu nhiễu khi chi còn ít | Mỗi ứng viên chỉ được so khi tới **điểm xét** (mục 4) |
| Bỏ rồi không quay lại được | Bật lại được quảng cáo đã tắt | Cuối vòng không ai vượt mốc thì **quay lại ứng viên giữ mốc** |
| Chỉ biết thứ hạng | Có ngưỡng tuyệt đối (ROAS giữ 1,4; ROAS tăng 1,6) | Vượt mốc **và** đạt ngưỡng tuyệt đối mới được tăng |
| Lựa chọn đến lần lượt | Nhiều ứng viên chạy song song | Chạy song song thì pha Nhìn tính theo **37% ngân sách hoặc số ngày** của vòng |
| Mục tiêu: chọn đúng một cái tốt nhất | Mục tiêu: lãi | Ứng viên có lãi mà không vượt mốc vẫn được **giữ**, chỉ không được tăng |

Định lý 37% chỉ đúng cho bài toán gốc. Với quảng cáo chạy song song và số liệu nhiễu, 37% là một mức chia có kỷ luật, không phải mức tối ưu đã được chứng minh. Mục 8 cho thấy nó hoạt động thế nào với ngân sách của mình.

## 3. Thuật toán chung cho mọi cấp

1. **Chốt vòng trước khi bật:** số ứng viên N, ngân sách, số ngày. Ghi lại. Không đổi giữa vòng.
2. **Pha Nhìn:** K ứng viên đầu (theo bảng mục 1), hoặc 37% ngân sách và số ngày đầu nếu chạy song song. Ngân sách chia đều. Không tăng, không so sánh. Chỉ dừng khi chạm quy tắc dừng cứng trong `thresholds.yaml` hoặc lỗi kỹ thuật, chính sách.
3. **Đặt mốc:** hết pha Nhìn, ứng viên tốt nhất trên thang đo (mục 4) là mốc. Ghi tên, bậc đo, con số.
4. **Pha Nhảy:** mỗi ứng viên tới điểm xét nhận một phán quyết theo mục 5. Ứng viên nào vượt mốc thì thành mốc mới.
5. **Hết vòng mà chưa ai được tăng:** ứng viên giữ mốc là người thắng tạm nếu đạt ngưỡng giữ. Nếu không đạt, vòng kết thúc không có người thắng: đổi thứ lớn hơn (góc nói, mẫu, hoặc ngách), không kéo dài vòng.
6. **Quỹ Nhảy không ép tiêu.** 63% ngân sách còn lại chỉ mở cho ứng viên được phán TĂNG hoặc GIỮ. Không ai đủ điều kiện thì tiền để nguyên.

## 4. Thang đo và điểm xét

Dùng bậc sâu nhất mà ứng viên đủ dữ liệu:

| Bậc | Con số | Cần tối thiểu |
|---|---|---|
| 1. Đơn hàng | ROAS (doanh thu chia tiền chi) | 2 đơn |
| 2. Thêm giỏ | chi phí mỗi lượt thêm giỏ | 5 lượt |
| 3. Bấm | chi phí mỗi lượt bấm link | 50 lượt |

- Ứng viên có đơn thật luôn xếp trên ứng viên chưa có đơn.
- Chỉ được vượt mốc ở đúng bậc sâu nhất mà mốc đang có. Hơn về lượt bấm không thắng được mốc đã có số liệu thêm giỏ.

| Cấp | Điểm xét (tiền đã chi) | Cách tính |
|---|---|---|
| Ad | $37 | 37% của mức xét $100 trong `thresholds.yaml` |
| Ad set | $100 | `decision_review_after_spend_usd` |
| Campaign | $100 | như trên |
| Ngách | $185 | 37% của ngân sách test $500 |

## 5. Bốn phán quyết

Xét theo thứ tự từ trên xuống; dừng ở dòng đầu tiên khớp.

| Phán quyết | Điều kiện |
|---|---|
| **DỪNG (cứng)** | Đã chi từ 5 lần giá trị đơn mà chưa có đơn (`kill_rule`). Áp cả trong pha Nhìn. |
| **GIỮ (pha Nhìn)** | Chưa hết pha Nhìn: giữ ngân sách đều. |
| **CHỜ** | Chưa tới điểm xét, hoặc chưa đủ sự kiện để so với mốc. |
| **DỪNG (dưới ngưỡng)** | Có từ 2 đơn, và kể cả cộng thêm 2 đơn ngay bây giờ thì ROAS vẫn dưới ngưỡng giữ 1,4. |
| **TĂNG** | Giữ mốc hoặc vượt mốc, **và** ROAS từ 1,6, **và** đủ 5 đơn. Tăng 20%, cách lần đổi trước ít nhất 48 giờ. |
| **GIỮ** | Vượt mốc nhưng chưa đủ điều kiện tăng; hoặc ROAS đạt ngưỡng giữ; hoặc kém mốc không quá 37%. Ngân sách giữ nguyên. |
| **DỪNG (thua mốc)** | Chưa có đơn và kém mốc hơn 37% trên cùng bậc đo. |

Mọi phán quyết là đề xuất. Thay đổi ngân sách phải ghi Decision Record (cấp, vòng, pha, mốc, bậc đo, con số) và được người duyệt đồng ý.

## 6. Áp cho bốn cấp

Số liệu tháng đầu: Meta $3.000, 6 ngách, khoảng 20 ngày chạy, giá trị đơn giả định $85.

| Cấp | Ứng viên | N của vòng | Pha Nhìn | Ai quyết, khi nào |
|---|---|---|---|---|
| Ngách | một ngách (toàn bộ quảng cáo của nó) | 6, cộng ngách dự bị | 8 ngày đầu, khoảng $1.200 (chạy song song; 37% của 20 ngày là 7,4, làm tròn lên) | Dex đề xuất ngày 9 và cuối vòng |
| Campaign | campaign test của một ngách ($500) | theo ngách | $185 đầu của campaign | Ava kiểm hằng ngày, đổi cách nhau 48 giờ |
| Ad set | một tệp khán giả | 3 | 1 ad set (nhắm rộng) | Ava, chỉ mở ở pha Nhảy |
| Ad | một creative của một mẫu | 12 mỗi ngách | 4 ad đầu | Ava, mỗi 2 ngày |

### Ngách

- **Vì sao chạy song song:** vòng test đi qua Giáng sinh và năm mới. Test lần lượt từng ngách sẽ so ngách chạy trước lễ với ngách chạy sau lễ, không công bằng.
- **Pha Nhìn, ngày 1–8:** 6 ngách, mỗi ngách $25 mỗi ngày. Không chuyển tiền giữa các ngách. Hết ngày 8 mỗi ngách đã chi khoảng $200, qua điểm xét $185.
- **Ngày 9, đặt mốc:** ngách tốt nhất trên thang đo giữ mốc. Ngách chưa có đơn và kém mốc hơn 37% thì dừng.
- **Pha Nhảy, ngày 9–20:** ngách còn lại chạy tiếp ngân sách cũ cho tới khi đủ dữ liệu. Ngách đạt TĂNG nhận tiền từ quỹ Nhảy theo bậc 20%.
- **Ngách dự bị** chỉ mở khi còn ít nhất 8 ngày và quỹ Nhảy còn ít nhất $300. Nó là ứng viên vào sau: phải vượt mốc mới được tăng.
- **Quyết định đi kèm:** ngách được TĂNG thì sản xuất thêm mẫu cho ngách đó. Ngách bị dừng không làm thêm mẫu trong vòng này; có thể thử lại vòng sau với góc nói khác.

### Campaign

- Mỗi campaign test có đồng hồ riêng: $185 đầu (37% của $500) không đổi ngân sách, không phán gì ngoài dừng cứng.
- Sau đó áp bảng mục 5, mốc là campaign test tốt nhất trong tài khoản.
- **Campaign scale** chỉ nhận ad đã được TĂNG. Ngân sách của nó lấy từ quỹ Nhảy (khoảng $1.800 còn lại sau pha Nhìn), mỗi lần tăng 20%, cách nhau 48 giờ.
- **Lùi bậc (đề xuất mới, cần duyệt):** sau một lần tăng, nếu 3 ngày kế tiếp rơi vào "DỪNG (dưới ngưỡng)" thì lùi về mức trước đó thay vì tắt.
- Campaign retarget không thuộc quy tắc này: nó không phải bài toán tìm kiếm.

### Ad set

- N = 3 tệp cho mỗi ngách: nhắm rộng, sở thích, tệp thứ ba do Ava đề xuất. Bảng mục 1 cho N = 3: pha Nhìn 1.
- **Nhắm rộng chạy trước và giữ mốc.** Tệp thứ hai chỉ mở ở pha Nhảy, cho ngách đang được GIỮ hoặc TĂNG.
- Tệp mới tới điểm xét $100: vượt nhắm rộng thì thành mốc và nhận ngân sách; không vượt thì tắt, trừ khi nó tự có ROAS đạt ngưỡng giữ.

### Ad

**Test design ảnh phẳng theo lô 10 ad (1 campaign CBO, 1 ad set) làm theo `FLAT-DESIGN-TEST.md`:** chấm điểm 4 chỉ số so với mốc theo tuổi, ngày 7 giữ 4 ad, ngày 14 kết luận. Phần dưới đây là cách bật theo đợt khi một ngách chỉ có 4 mẫu.

- N = 12 cho mỗi ngách (4 mẫu × 3 creative). Bảng mục 1 cho N = 12: pha Nhìn 4.
- **Đợt 1 = 4 ad ảnh phẳng, mỗi mẫu một ad.** Đây là dạng creative đối thủ đã chứng minh, nên dùng nó để đặt mốc. Khoảng $200 của pha Nhìn chia cho 4 ad là $50 mỗi ad, qua điểm xét $37.
- **Đợt 2 và 3 = 8 ad còn lại** (ảnh cận cảnh, video), chỉ làm cho mẫu đang được GIỮ trở lên. Mỗi ad cần $37 để tới điểm xét; 8 ad là khoảng $296. Cộng với pha Nhìn là khoảng $496, vừa trong $500 của một ngách.
- Ad nào được TĂNG thì chuyển sang campaign scale.

## 7. Lịch một vòng 20 ngày

| Ngày | Pha | Việc |
|---|---|---|
| 1–3 | Nhìn | Bật 6 campaign, mỗi campaign 4 ad ảnh phẳng. Không chỉnh gì trừ lỗi kỹ thuật. |
| 4–8 | Nhìn | Vẫn không tăng, không so. Chuẩn bị creative đợt 2. Chỉ dừng cứng. |
| 9 | Đặt mốc | Chạy `rule37.py decide` cho cấp ngách và cấp ad. Ghi mốc. Dừng ứng viên thua mốc hơn 37%. |
| 9–14 | Nhảy | Bật ad đợt 2 cho mẫu còn sống. Xét mỗi 2 ngày. Mở ad set thứ hai cho ngách đang giữ mốc. |
| 15–20 | Nhảy | Ad đạt TĂNG sang campaign scale, tăng 20% mỗi 48 giờ. Mở ngách dự bị nếu đủ điều kiện. |
| 20 | Kết vòng | Chưa ai được tăng thì xét ứng viên giữ mốc theo bước 5 của mục 3. Viết bản bài học. |

## 8. Kết quả mô phỏng và giới hạn

Mô phỏng 8.000 lần: 6 ngách chạy song song 20 ngày với $3.000, giá trị đơn $85, biên gộp 70%. Chi phí mỗi đơn thật của từng ngách rút ngẫu nhiên quanh trung vị $100, nên khoảng 1 trong 10 ngách là tốt thật (ROAS thật từ 1,6). Đây là giả định, chưa có số liệu thật.

| Cách chạy | Tiền chi | Lãi gộp sau quảng cáo | Ngách tốt bị dừng oan | Ngách lỗ còn chạy cuối vòng |
|---|---|---|---|---|
| Chia đều, không quy tắc | $3.000 | −$974 | 0% | 100% |
| Pha Nhìn 10% | $1.703 | −$269 | 23% | 7% |
| Pha Nhìn 20% | $1.920 | −$317 | 16% | 8% |
| **Pha Nhìn 37%** | $2.256 | −$502 | 13% | 10% |
| Pha Nhìn 50% | $2.313 | −$564 | 13% | 11% |
| Pha Nhìn 70% | $2.539 | −$724 | 10% | 12% |

Đọc bảng này thế nào:

- **So với chia đều, quy tắc giảm khoảng một nửa số lỗ của tháng test** (−$502 so với −$974) trong giả định này.
- **37% không phải mức lỗ ít nhất.** Pha Nhìn ngắn hơn lỗ ít hơn nhưng dừng oan ngách tốt nhiều hơn (23% ở mức 10%). Từ 37% trở lên tỷ lệ dừng oan gần như không giảm nữa, nên 37% là điểm cân bằng hợp lý giữa tiền học phí và nguy cơ bỏ lỡ ngách tốt.
- **Tháng test vẫn lỗ ở mọi cách chạy** nếu chi phí mỗi đơn trung vị là $100. Mục tiêu của tháng đầu là tìm ra ngách tốt với ít tiền nhất.
- **Điều kiện "cộng thêm 2 đơn" ở mục 5 đến từ mô phỏng.** Bản đầu dừng ngay khi ROAS dưới 1,4 với 2 đơn; nó dừng oan 45% số ngách tốt. Thêm điều kiện này thì còn 13%.
- **Biên 37% của "thua mốc" hầu như không đổi kết quả** khi thử 25%, 37% và 50%. Nó là quy ước cho dễ nhớ.

Giới hạn: mô phỏng chỉ kiểm cấp ngách; không có mỏi creative, không có mùa vụ, và giả định lượt thêm giỏ dự báo được đơn hàng. Phải rà lại bằng số liệu thật sau vòng đầu.

## 9. Dùng công cụ

```
python3 rule37.py plan --n 12 --budget 500 --days 20
python3 rule37.py decide so_lieu.csv --level ad --progress 0.45 --aov 85
python3 rule37.py simulate
```

- File CSV: `name,wave,spend,link_clicks,atc,purchases,revenue,days_since_change`. `wave` = 1 cho ứng viên của pha Nhìn.
- `--progress` là phần ngân sách hoặc số ngày của vòng đã dùng (0 đến 1).
- Ngưỡng: `--thresholds <repo>/omegason-dropship/skills/dropship-orchestrator/config/thresholds.yaml` (hoặc đặt file cạnh `rule37.py`).
- Số liệu mẫu và kết quả mô phỏng: thư mục `assets/rule37-examples/` của skill.

## 10. Những con số cần người duyệt xác nhận

| Con số | Giá trị | Nguồn |
|---|---|---|
| Phần của pha Nhìn | 37% (1 chia e) | quy luật |
| Biên "thua mốc" | 37% | quy ước; mô phỏng cho thấy ít ảnh hưởng |
| Số đơn cộng thêm khi xét ngưỡng giữ | 2 | chọn từ mô phỏng |
| Điểm xét cấp ad, cấp ngách | $37, $185 | 37% của $100 và của $500 |

Hai chỗ quy tắc này khác `thresholds.yaml` hiện tại, cần chủ store đồng ý trước khi áp:

1. **Dừng sớm hơn:** "DỪNG (thua mốc)" có thể dừng một ứng viên chưa có đơn trước khi nó chi tới 5 lần giá trị đơn.
2. **Dừng muộn hơn:** ứng viên có ROAS dưới 1,4 nhưng mới có vài đơn được giữ thêm, thay vì dừng ngay khi qua mức xét $100.

File `thresholds.yaml` trong repo chưa bị sửa.
