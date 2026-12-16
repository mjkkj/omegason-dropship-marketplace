# Kế hoạch tổng: dựng store <ngành hàng> cạnh tranh với <đối thủ>

Ngày lập: <dd/mm/yyyy>. Nguồn: teardown <link hoặc thư mục>, dữ liệu kéo ngày <dd/mm>. Tài liệu này liệt kê toàn bộ
việc cần làm, ai làm, việc nào đã xong.

## 1. Chiến lược trong một trang

**Đối thủ thắng nhờ:** <3–5 ý, mỗi ý một bằng chứng>

**Mình thắng họ ở <n> điểm:**
1. **<điểm>.** <làm gì> — bằng chứng: <từ TEARDOWN-FACTS>

**Mình học theo họ ở <n> điểm:** <…>

**Dữ liệu ngách của họ mình tận dụng thế nào:** <collection là bản đồ ngách; danh sách bán chạy cho biết ngách và bố cục thắng; tag launch và utm cho biết nhịp>

| Ngách | Bằng chứng từ đối thủ | Khoảng trống mình đánh vào |
|---|---|---|

Ngách dự bị: <4 ngách>.

## 2. Danh sách công việc

Ký hiệu: ✅ đã xong · 🔶 đã có bản đầu, cần làm tiếp · ⬜ chưa làm.

### A. Nền tảng và quyết định của chủ store
| # | Việc | Trạng thái | Ai |
|---|---|---|---|
| A1 | Chốt tên thương hiệu, tên miền, logo | ⬜ | chủ store |
| A2 | Chốt ngân sách tháng đầu và ngưỡng ROAS | ⬜ | chủ store |
| A3 | Mở tài khoản: Shopify, Meta Business, Pinterest, Google Merchant Center và Ads, xưởng | ⬜ | chủ store |
| A4 | Cài nền tảng bot, nhập team | ⬜ | chủ store |
| A5 | Tìm người trong nghề cho các ngách nghề nghiệp, động vật | ⬜ | chủ store |

### B. Hệ thống thiết kế
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| B1 | Mổ xẻ các họ bố cục của đối thủ | | `02-template-system/TEMPLATE-LIBRARY.md` mục 1 |
| B2 | Template gốc | | `TEMPLATE-LIBRARY.md` mục 3 |
| B3 | Khung prompt và cổng duyệt | | `TEMPLATE-LIBRARY.md` mục 4, 6 |
| B4 | Lô ảnh mẫu, bài học sản xuất | | `02-template-system/PRODUCTION-PIPELINE.md` |

### C. Nghiên cứu ngách
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| C1 | Bảng xếp hạng ngách từ dữ liệu đối thủ | | `01-competitor-data/NICHE-SCAN.md`, `NICHE-SCORING.md` |
| C2 | Gói dữ liệu đối thủ cho từng ngách | | `01-competitor-data/<ngách>.md` |
| C3 | Hồ sơ ngách sâu | | `03-niche-research/<ngách>.md` |
| C4 | Kiểm chứng số liệu và trích dẫn | ⬜ | |
| C5 | Kiểm nhãn hiệu cho slogan sẽ dùng | ⬜ | |

### D. Sản phẩm
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| D1 | Quy tắc đăng sản phẩm và bảng giá | | `04-products/LISTING-RULES.md` |
| D2 | Mẫu đầu tiên (ngách × 4), hồ sơ sản phẩm, báo cáo duyệt | | `04-products/<ngách>/` |

### E. Xưởng và vận hành
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| E1 | So sánh và chọn xưởng | | `08-supply/SUPPLIERS.md` |
| E2 | Bảng lãi lỗ theo cỡ | | `08-supply/<XƯỞNG>.md` |
| E3 | Hỏi xưởng, đặt mẫu thử | ⬜ | cần duyệt chi |
| E4 | Chính sách giao hàng, đổi trả, mẫu trả lời khách | ⬜ | |

### F. Store
| # | Việc | Trạng thái |
|---|---|---|
| F1 | Dựng store: theme, trang chủ, collection, trang sản phẩm mẫu | ⬜ |
| F2 | Nội dung SEO | ⬜ |
| F3 | Đo lường: Pixel + CAPI, GA4, Pinterest tag | ⬜ |
| F4 | Kết nối xưởng với Shopify, chạy thử một đơn | ⬜ |

### G. Kênh bán
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| G1 | Playbook Meta | | `06-channels/META-ADS-PLAYBOOK.md` |
| G2 | Quy tắc 37% dừng, giữ, tăng + mô phỏng với số của kế hoạch | | `06-channels/RULE-37-KILL-SCALE.md` |
| G3 | Test thiết kế theo lô 10 ad | | `06-channels/FLAT-DESIGN-TEST.md` |
| G4 | Playbook Pinterest và Google | | `06-channels/PINTEREST-GOOGLE-PLAYBOOK.md` |

### H. Team bot
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| H1 | Vai trò, luồng bàn giao, cổng duyệt | | `05-agent-team/` |
| H2 | Gói nhập cho nền tảng bot | | |

### I. Mục tiêu
| # | Việc | Trạng thái | Kết quả |
|---|---|---|---|
| I1 | OKR tháng đầu và lịch 30 ngày | | `07-okr/OKR-THANG-1.md` |

## 3. Team bot và phân công
<bảng vai trò | việc | phải xin duyệt khi>

## 4. Rủi ro chính và cách xử lý
| Rủi ro | Mức | Cách xử lý |
|---|---|---|

## 5. Chờ chủ store quyết
<danh sách: thương hiệu, ngân sách, giá cao hay thấp, chỗ quy tắc khác thresholds.yaml, mẫu thử, … kèm phương án mặc định>

## 6. Bản đồ thư mục
```
00-MASTER-PLAN.md      file này
01-competitor-data/    TEARDOWN-FACTS, NICHE-SCAN, NICHE-SCORING, gói dữ liệu từng ngách, raw/
02-template-system/    thư viện template, prompt, pipeline, script, font
03-niche-research/     hồ sơ ngách
04-products/           quy tắc đăng + thư mục từng ngách
05-agent-team/         gói team bot
06-channels/           playbook, quy tắc 37%, test theo lô, script
07-okr/                OKR tháng đầu
08-supply/             xưởng, lãi lỗ, câu hỏi
09-decisions/          nhật ký quyết định
10-report/             trang báo cáo
```
