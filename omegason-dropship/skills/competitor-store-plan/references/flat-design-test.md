> Tài liệu này viết cho store quilt (12/2026). Với ngành hàng khác: giữ phương pháp chấm 4 chỉ số và mốc theo tuổi; thay mô tả ảnh quảng cáo và ngân sách lô cho hợp.

# Chiến thuật test design ảnh phẳng: chấm điểm 4 chỉ số, so với mốc theo tuổi

Cấu trúc: 1 campaign CBO, 1 ad set, 10 ad ảnh phẳng (mỗi mẫu thiết kế một ad). Công cụ: `adscore.py` (cùng thư mục). Tài liệu này đi cùng `RULE-37-KILL-SCALE.md`: quy tắc 37% quyết ngân sách ở cấp ngách và campaign; tài liệu này quyết **mẫu nào thắng** trong một lô test.

Mọi con số hiệu quả dưới đây đến từ mô phỏng, chưa có số liệu quảng cáo thật.

## Tóm tắt

- **Cách làm:** chấm mỗi ad một điểm từ CPM, CTR, CPC, CPP so với mốc cùng tuổi. Ngày 7 giữ 4 ad điểm cao nhất, tắt 6. Ngày 14 ad nào đạt từ 85 điểm và có từ 2 đơn là mẫu thắng.
- **Kết quả mô phỏng:** hơn cách "để Meta tự chọn" khoảng 27% (737 so với 579 USD mỗi lô test 742 USD), hơn cách chỉ nhìn CTR khoảng 10%.
- **Ba điều mô phỏng cho thấy khác với dự định ban đầu:**
  1. **CPP chỉ nên chiếm 20–30% trọng số**, không phải cao nhất. Ở mức ngân sách này mỗi ad chỉ có 0–2 đơn, nên CPP gần như là nhiễu.
  2. **Không dùng được mốc "$37 mỗi ad".** Meta dồn tiền rất lệch: tới ngày 7 chỉ khoảng 2,5 trong 10 ad chi được $37. Vì vậy $37 là mức trung bình: ngày 7 cả campaign đã chi 10 × $37 = $370.
  3. **Tách trọng số và mốc theo tuổi gần như không đổi kết quả** khi mọi ad trong lô cùng tuổi. Mốc theo tuổi cần khi so ad mới với ad cũ.

## 1. Cấu trúc và ngân sách

| Mục | Giá trị |
|---|---|
| Campaign | 1 campaign Sales, ngân sách đặt ở cấp campaign (CBO) |
| Ad set | 1, nhắm rộng |
| Ad | 10 ad, mỗi mẫu một ad, cùng caption. Ảnh là tấm chăn treo phẳng trong bối cảnh (dựng bằng `make_ad.py`) |
| Ngân sách | $53 mỗi ngày, 14 ngày, tổng $742 |
| Mốc $37 | ngày 7 campaign đã chi $370, trung bình $37 mỗi ad |

Tắt ad trong CBO không tiết kiệm tiền: Meta chuyển ngân sách sang các ad còn lại. Vì vậy cắt ad là để dồn tiền vào ad có triển vọng và lấy thêm số liệu cho chúng.

## 2. Cách chấm điểm

Bốn chỉ số, lấy số cộng dồn của ad tới ngày xét:

| Chỉ số | Cách tính | Tốt là |
|---|---|---|
| CPM | tiền chi ÷ lượt hiển thị × 1000 | thấp |
| CTR | lượt bấm link ÷ lượt hiển thị | cao |
| CPC | tiền chi ÷ lượt bấm link | thấp |
| CPP | tiền chi ÷ số đơn | thấp |

Với mỗi chỉ số, tính tỷ lệ so với mốc (mốc ÷ ad cho ba chỉ số chi phí; ad ÷ mốc cho CTR). Điểm là tích có trọng số của bốn tỷ lệ:

```
Điểm = 100 × (CPM mốc ÷ CPM)^a × (CTR ÷ CTR mốc)^b × (CPC mốc ÷ CPC)^c × (CPP mốc ÷ CPP)^d
```

Điểm 100 là ngang mốc; 85 là kém mốc khoảng 15%.

**Trọng số theo tuổi của ad** (chọn từ mô phỏng):

| Tuổi | CPM (a) | CTR (b) | CPC (c) | CPP (d) |
|---|---|---|---|---|
| 1 ngày | 0,2 | 0,3 | 0,3 | 0,2 |
| 7 ngày | 0,2 | 0,4 | 0,2 | 0,2 |
| 14 ngày | 0,2 | 0,4 | 0,2 | 0,2 |
| 30 ngày | 0,1 | 0,3 | 0,3 | 0,3 |

Hai điều cần biết về trọng số:

- **CPC = CPM ÷ CTR**, nên ba chỉ số đầu chồng lên nhau. Chia trọng số giữa ba chỉ số này thế nào cũng cho kết quả gần như nhau; điều quyết định là CPP chiếm bao nhiêu.
- **Vì sao CPP thấp:** trong mô phỏng, mỗi ad có trung bình 0,06 đơn sau 1 ngày, 0,76 đơn sau 7 ngày, 1,66 đơn sau 14 ngày, 3,70 đơn sau 30 ngày. CPP tính trên 0–2 đơn dao động quá mạnh. Khi ngân sách lớn hơn và mỗi ad có nhiều đơn hơn, trọng số CPP nên tăng.

Độ chính xác khi xếp hạng (tương quan thứ hạng giữa điểm và CPP thật; 1,0 là đúng hoàn toàn):

| Tuổi | Chỉ CPM | Chỉ CTR | Chỉ CPC | Chỉ CPP | Điểm (trọng số trên) | Trọng số bằng nhau | Trọng số nặng CPP |
|---|---|---|---|---|---|---|---|
| 1 ngày | 0,07 | 0,27 | 0,28 | 0,05 | 0,29 | 0,29 | 0,28 |
| 7 ngày | 0,36 | 0,44 | 0,48 | 0,08 | 0,49 | 0,49 | 0,44 |
| 14 ngày | 0,43 | 0,50 | 0,54 | 0,17 | 0,56 | 0,56 | 0,43 |
| 30 ngày | 0,49 | 0,55 | 0,60 | 0,31 | 0,63 | 0,62 | 0,44 |

**Số liệu ít được kéo về mức trung bình.** Công cụ cộng thêm 5 lượt bấm và 1 đơn "ở mức trung bình" vào mỗi ad trước khi tính. Ad chưa có đơn vẫn có CPP để chấm, và ad mới chi vài USD nhận điểm gần mức trung bình thay vì điểm cực đoan.

## 3. Mốc theo tuổi

- **Nhóm mốc** là 37% ad điểm cao nhất trong số các ad đã test, xếp theo điểm ở khung sâu nhất mà ad đó đã chạy tới.
- **Mốc của mỗi khung** (1, 7, 14, 30 ngày) là số liệu gộp của nhóm mốc khi chúng ở đúng tuổi đó: cộng tiền, cộng lượt, rồi mới chia. Mốc 1 ngày cho biết các ad về sau tốt trông thế nào ở ngày đầu.
- **Tuổi nằm giữa hai khung** thì mốc được nội suy.
- **Lô đầu tiên** chưa có lịch sử: mốc lấy từ chính lô đó.
- **Sau mỗi lô**, thêm số liệu vào file lịch sử và chạy lại `adscore.py bench`.

Mốc dựng từ ít lô còn dao động. Bảng dưới là điểm mà một ad trung bình nhận được ở ngày 14, tùy mốc dựng từ bao nhiêu lô:

| Lịch sử | Mốc = nhóm 37% | Mốc = chỉ 1 ad tốt nhất |
|---|---|---|
| 1 lô (10 ad) | 96 ± 19 | 92 ± 25 |
| 3 lô (30 ad) | 89 ± 12 | 74 ± 18 |
| 10 lô (100 ad) | 86 ± 7 | 63 ± 15 |
| 30 lô (300 ad) | 85 ± 4 | 53 ± 11 |

- Mốc nhóm 37% ổn định dần và dừng quanh 85. Mốc là một ad tốt nhất thì càng nhiều lịch sử càng khó vượt (ad may mắn nhất từ trước tới nay), nên không dùng.
- Trong 3 lô đầu mốc còn lỏng: ad trung bình cũng gần chạm ngưỡng thắng. Xem mục 5 về độ chính xác của lô đầu.

## 4. Quy trình ra quyết định

| Ngày | Việc | Quy tắc |
|---|---|---|
| 1 | THEO DÕI | Chấm điểm để xem, không tắt ad. Chỉ kiểm lỗi kỹ thuật, chính sách, ad không được phân phối. |
| 7 | CẮT | Giữ 4 ad điểm cao nhất (37% của 10), tắt 6 ad còn lại. |
| 14 | KẾT LUẬN | Ad đạt từ 85 điểm và có từ 2 đơn là **THẮNG**: chuyển sang campaign scale. Các ad khác **KẾT THÚC**. |
| 30 | THEO DÕI AD THẮNG | So ad trong campaign scale với mốc 30 ngày. Tăng ngân sách theo `RULE-37-KILL-SCALE.md` và `thresholds.yaml`. Bước này chưa được mô phỏng. |

Mẫu thắng là đầu vào cho bước sau: làm thêm creative (cận cảnh, video) và nhân mẫu sang template, ngách khác.

## 5. Kết quả mô phỏng

Giả định của mô phỏng:

- 8.000 lô, mỗi lô 10 mẫu. Giá trị đơn $85, biên gộp 70%, CPP hòa vốn $59,5.
- CPP thật của các mẫu có trung vị $107; 22% mẫu là mẫu thắng thật (CPP thật không quá hòa vốn).
- Mẫu được bấm nhiều thì hơi dễ được mua hơn (tương quan 0,3).
- Meta chỉ biết số liệu đã quan sát, dồn tiền và cho giá hiển thị rẻ hơn cho ad nó ước lượng là tốt. Ad nhận nhiều tiền nhất chiếm 42% ngân sách sau 14 ngày, và trùng với mẫu tốt nhất thật trong 47% số lô.
- CTR giảm dần 20% theo tuổi; CPM ngày đầu cao hơn 25%.

"Tổng" = lãi gộp của 14 ngày test + lãi kỳ vọng khi chạy tiếp mỗi mẫu được chọn thêm $500, tính bằng CPP thật. Sai số chuẩn mỗi dòng khoảng ±14.

| Cách làm | Tổng (USD mỗi lô) | Số mẫu chọn | Chọn đúng | Bắt được mẫu thắng thật |
|---|---|---|---|---|
| Để Meta tự chọn (2 ad chi nhiều nhất) | 579 | 1,70 | 57% | 44% |
| Chỉ nhìn CTR (ngày 7 giữ 4, lấy 2 ad CTR cao nhất) | 667 | 1,54 | 61% | 43% |
| Chỉ nhìn CPP (tắt ad chi $37 chưa có đơn) | 580 | 1,66 | 58% | 44% |
| Điểm + cổng $37 mỗi ad (tắt khi dưới 63, thắng khi từ 100) | 611 | 0,57 | 92% | 24% |
| **Bản chốt: ngày 7 giữ 4 điểm cao nhất, thắng từ 85** | **737** | 1,08 | 79% | 39% |
| Bản chốt, trọng số bằng nhau | 737 | 1,07 | 79% | 39% |
| Bản chốt, trọng số nặng CPP (0,5–0,7) | 717 | 0,88 | 83% | 34% |
| Bản chốt, dùng mốc 30 ngày cho mọi tuổi | 738 | 1,17 | 76% | 41% |
| Bản chốt, không cắt ở ngày 7 | 662 | 1,13 | 76% | 40% |
| Bản chốt, thêm cắt ở ngày 1 (giữ 8) | 736 | 1,07 | 79% | 38% |
| Chọn đúng hoàn toàn mẫu thắng thật (không cắt) | 969 | 2,18 | 100% | 100% |

Đọc bảng này thế nào:

- **Bản chốt hơn "Meta tự chọn" 158 USD mỗi lô** và lấy được khoảng 40% khoảng cách tới mức chọn đúng hoàn toàn.
- **Hai phần đóng góp gần bằng nhau:** lần cắt ở ngày 7 (662 lên 737) và việc chọn mẫu thắng bằng điểm thay vì bằng số tiền Meta chi (579 lên 662).
- **Chọn đúng 79%:** cứ 5 mẫu được phán THẮNG thì khoảng 1 mẫu thật ra không thắng. **Bắt được 39%:** hơn một nửa số mẫu thắng thật bị bỏ sót, phần lớn vì Meta không cho chúng đủ tiền để lộ ra.
- **Phương án ban đầu (cổng $37 mỗi ad, thắng khi vượt mốc 100)** rất ít sai (92%) nhưng bỏ sót quá nhiều, nên tổng thấp hơn.
- **Trọng số:** bộ đã chọn và bộ chia đều cho kết quả như nhau. Chỉ bộ nặng CPP là kém hơn.
- **Mốc theo tuổi:** dùng mốc 30 ngày cho mọi tuổi cho cùng kết quả ở đây, vì các ad trong lô cùng tuổi nên thứ hạng không đổi. Khác biệt chỉ ở ngưỡng tuyệt đối: với ad 1 ngày tuổi, 14% đạt từ 85 điểm theo mốc đúng tuổi, nhưng 21% theo mốc 30 ngày.
- **Ngày 1 không nên cắt:** thêm lần cắt ở ngày 1 không cải thiện.

Ngưỡng 4 ad và 85 điểm nằm trên vùng phẳng của kết quả: giữ 2–4 ad và ngưỡng 80–85 đều cho 736–749.

**Lô đầu và thư viện mốc còn ít:**

| Mốc dựng từ | Tổng | Chọn đúng |
|---|---|---|
| chính lô đang test (lô đầu tiên) | 684 | 63% |
| 1 lô lịch sử | 685 | 69% |
| 3 lô | 694 | 74% |
| 10 lô | 706 | 77% |
| 30 lô | 710 | 78% |

Bốn dòng sau chạy trên ít lô hơn nên sai số lớn hơn (khoảng ±30). Xu hướng rõ: lô đầu vẫn hơn "Meta tự chọn", nhưng cứ 3 mẫu phán THẮNG thì 1 mẫu sai. Trong 3 lô đầu nên coi THẮNG là "đáng thử tiếp", chưa phải kết luận.

**Độ nhạy theo giả định** (Tổng, USD mỗi lô):

| Giả định thay đổi | Meta tự chọn | Chỉ CTR | Chỉ CPP | Bản chốt |
|---|---|---|---|---|
| Bấm nhiều không đi cùng mua nhiều (tương quan −0,3) | −71 | −24 | −30 | 49 |
| Tương quan 0 | 232 | 296 | 251 | 384 |
| Tương quan 0,6 | 956 | 1.080 | 941 | 1.118 |
| Sức mua giữa các mẫu ít lệch | 62 | 173 | 38 | 232 |
| Sức mua giữa các mẫu lệch rất nhiều | 1.818 | 1.803 | 1.915 | 1.898 |
| Ngân sách $26 mỗi ngày | 370 | 412 | 364 | 446 |
| Ngân sách $106 mỗi ngày | 1.011 | 1.150 | 1.040 | 1.269 |
| Meta chia tiền đều cho mọi ad | 40 | 337 | 280 | 447 |
| Meta dồn tiền mạnh hơn | 614 | 686 | 620 | 751 |

- Bản chốt đứng đầu hoặc ngang đầu trong mọi trường hợp đã thử.
- **Trường hợp nó không hơn:** khi sức mua giữa các mẫu lệch rất nhiều, chỉ nhìn CPP cho kết quả ngang (1.915 so với 1.898).
- **Trường hợp rủi ro nhất:** nếu mẫu được bấm nhiều lại ít được mua (tương quan âm), bản chốt vẫn đứng đầu nhưng chỉ chọn đúng 46%.

## 6. Giới hạn

- **Chưa có số liệu thật.** Trọng số, ngưỡng 85 và số ad giữ lại được chọn trong chính thế giới mô phỏng này. Chúng đã được kiểm lại trên bộ số ngẫu nhiên khác, nhưng cùng một mô hình.
- **Cách Meta phân phối là giả định.** Thuật toán thật không công khai.
- **Quan hệ giữa "được bấm" và "được mua" chưa biết.** Đây là giả định ảnh hưởng nhiều nhất tới trọng số.
- **Khung 30 ngày và việc tăng ngân sách sau khi thắng chưa được mô phỏng.**
- **Không có mùa vụ.** Lô chạy qua Giáng sinh sẽ có số liệu khác lô chạy tháng 1; mốc tích lũy qua các lô sẽ lẫn hai mùa.

**Việc cần làm khi có số liệu thật:** sau 5–10 lô, đo tương quan giữa điểm ngày 7 và CPP ngày 30 của chính tài khoản. Nếu thấp hơn nhiều so với 0,49 thì chỉnh lại trọng số trước khi tin vào phán quyết.

## 7. Dùng công cụ

```
python3 adscore.py score lo-moi-ngay7.csv --bench moc.json --n 10
python3 adscore.py bench lich-su.csv --out moc.json
python3 adscore.py simulate
```

- Cần Python 3 và thư viện numpy (`pip install numpy`).
- File chấm điểm: `name,age_days,spend,impressions,link_clicks,purchases` (số cộng dồn của từng ad).
- File lịch sử: `ad,age_days,spend,impressions,link_clicks,purchases`, mỗi ad một dòng cho mỗi khung 1, 7, 14, 30 ngày mà nó đã chạy tới.
- Không truyền `--bench` thì mốc lấy từ chính lô trong file (dùng cho lô đầu).
- `--breakeven-cpp` đặt CPP hòa vốn (mặc định 59,5).
- Ví dụ và kết quả mô phỏng đầy đủ: thư mục `assets/adscore-examples/` của skill. Số liệu trong đó là số mô phỏng.
