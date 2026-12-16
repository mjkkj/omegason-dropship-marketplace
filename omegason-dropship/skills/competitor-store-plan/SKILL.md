---
name: competitor-store-plan
description: >
  Từ một bản teardown store đối thủ đã có (artifact của skill store-teardown, hoặc thư mục dữ liệu thô của nó),
  lập KẾ HOẠCH DỰNG STORE CẠNH TRANH đầy đủ: chiến lược thắng/học theo, chọn 6 ngách bằng bằng chứng bán chạy
  của đối thủ, gói dữ liệu và hồ sơ ngách sâu, hệ thống template thiết kế gốc, xưởng in và bảng lãi lỗ theo cỡ,
  quy tắc đăng sản phẩm, playbook Meta/Pinterest/Google kèm quy tắc dừng-giữ-tăng 37% và test design theo lô,
  OKR tháng đầu, team bot, rủi ro, kế hoạch tổng có trạng thái từng việc, trang báo cáo và gói bàn giao.
  Dùng khi user nói "lập kế hoạch store cạnh tranh", "dựng store đánh lại store X", "từ teardown làm kế hoạch",
  "copy cách làm của đối thủ thành store của mình", "kế hoạch tổng cho store mới theo đối thủ", "làm tiếp từ
  bản teardown", hoặc đưa link một artifact teardown và hỏi bước tiếp theo, kể cả khi không nói chữ "kế hoạch".
  Chưa có teardown thì chạy store-teardown trước.
language: vi
---

# Competitor Store Plan: teardown → kế hoạch dựng store cạnh tranh

Đầu vào: một bản teardown (link artifact, hoặc thư mục `<ws>/raw` của store-teardown). Đầu ra: một thư mục kế hoạch
có số thứ tự (mẫu ở `assets/master-plan-template.md`), một trang báo cáo riêng tư, và tin nhắn tóm tắt.
Ví dụ đã làm thật: Little Quilt House → store quilt 6 ngách (`references/example-quilt-plan.md`). Đọc nó để biết
độ sâu cần đạt.

**Nguyên tắc.** Mỗi quyết định trong kế hoạch phải truy về một sự kiện trong teardown (tag, collection, hạng bán
chạy, utm, ad id, review). Mỗi con số không có nguồn phải ghi "giả định" và vào danh sách chờ người duyệt. Copy
**cách làm và ngách**, không copy thiết kế, ảnh, câu chữ, tên thương hiệu của đối thủ.

## Cần có
- Teardown của đối thủ. Không có thì chạy skill `store-teardown` trước. Chưa cài skill đó thì tối thiểu kéo catalog bằng
  `scripts/shopify_pull.py` (bản chép từ store-teardown) rồi `scripts/catalog_stats.py`, và nói rõ thiếu phần quảng cáo.
  Mọi script nằm trong skill này; chạy bằng đường dẫn tuyệt đối tới thư mục `scripts/` của skill.
- Mạng tới domain đối thủ (để kéo gói dữ liệu ngách). Proxy chặn: `get_environment`, nói một câu lý do, `update_environment` thêm đúng host.
- Web search để nghiên cứu ngách và xưởng in.
- Agent tool cho nghiên cứu song song. **Subagent dùng `model: "opus"`.**
- Tùy chọn: model tạo ảnh (vd fal.ai, key là network secret của proxy, không bao giờ ghi key vào file hay chat) cho lô ảnh mẫu.
- `thresholds.yaml` của Omegason: `omegason-dropship/skills/dropship-orchestrator/config/thresholds.yaml`.

## Quy trình

Thư mục làm việc: `<plan>` = `<scratchpad>/<tên-store>-plan/`. Các bước 3, 4, 5 chạy song song được.

### 0. Nhận đầu vào và hỏi tối thiểu
Đọc teardown: link artifact → `read_artifact`; thư mục raw → `scripts/catalog_stats.py`. Viết
`01-competitor-data/TEARDOWN-FACTS.md` theo `references/intake.md`.
Không chặn việc để hỏi. Thiếu quyết định thì dùng mặc định rồi ghi vào bảng "chờ chủ store". Mặc định: thị trường
Mỹ, 6 ngách, ngân sách quảng cáo tháng đầu theo `default_test_budget_usd` × số ngách, giá bán cao hơn đối thủ một
bậc nếu biên gộp vẫn đạt. Chỉ hỏi trước khi chi tiền thật (đặt mẫu, tạo ảnh vượt vài đô).

### 1. Chiến lược trong một trang
Viết mục 1 của `00-MASTER-PLAN.md`: đối thủ thắng nhờ gì; mình thắng ở 4–6 điểm; mình học theo 3–5 điểm. Mỗi điểm
dẫn bằng chứng từ TEARDOWN-FACTS. Cách tìm điểm thắng ở `references/strategy-and-niches.md` mục 1.

### 2. Chọn ngách bằng dữ liệu
1. `python3 -I scripts/niche_scan.py <raw> --strip "<tên các họ bố cục>" --out <plan>/01-competitor-data/NICHE-SCAN.md`
2. Lọc 10–12 ứng viên theo `references/strategy-and-niches.md` mục 2, rồi mỗi ứng viên chạy
   `python3 -I scripts/niche_pack.py <domain> <handle> <raw>/best_<...>.json <plan>/01-competitor-data --name <ngách> [--match "<regex>"]`.
   Đếm cả mẫu bán chạy nằm ngoài collection (lần đầu làm từng đếm thiếu ngách thợ đường dây vì bỏ qua nhóm này).
3. Chọn 6 ngách + 4 dự bị. Bảng trong kế hoạch tổng: ngách | bằng chứng từ đối thủ | khoảng trống mình đánh vào.

### 3. Hồ sơ ngách sâu (song song, mỗi ngách một subagent opus)
Brief theo `references/niche-dossier-schema.md`: đưa gói dữ liệu ngách, thư viện template (bước 4) và khung 9 mục.
Kết quả `03-niche-research/<ngách>.md`. Khi nhận về: kiểm nguồn của 5 con số ngẫu nhiên, gom các câu "chưa chắc"
và slogan cần tra nhãn hiệu vào danh sách chờ.

### 4. Hệ thống thiết kế gốc
Theo `references/design-system.md`: bảng "họ làm đúng / làm yếu → mình làm khác" cho từng họ bố cục của đối thủ,
nguyên tắc chung, 8–10 template gốc dựa trên cấu trúc có thật của ngành hàng, khung prompt, cổng duyệt 10 điểm (ưu
tiên số 1: chỗ vô lý). Kết quả `02-template-system/TEMPLATE-LIBRARY.md`. Nếu có model tạo ảnh: lô mẫu một ảnh mỗi
template, ghi bài học vào `PRODUCTION-PIPELINE.md`.

### 5. Xưởng in và giá
Theo `references/supply-and-pricing.md`: so sánh xưởng có đúng sản phẩm, chọn 1 chính + 1 dự phòng, lấy quy cách
file và vùng an toàn từ template của xưởng, bảng lãi lỗ theo cỡ:
`python3 -I scripts/margin_table.py --row "<cỡ>,<giá vốn>,<giá bán>" ... --compare <giá đối thủ>`.
Kết quả `08-supply/`, `04-products/LISTING-RULES.md` (tên, mô tả 5 khối, tag, collection, giá).

### 6. Kênh bán và quy tắc ra quyết định
Theo `references/channels.md`: playbook Meta (cấu trúc, 3 creative mỗi mẫu, công thức caption, lịch vòng 20 ngày),
Pinterest và Google (kênh đối thủ bỏ trống), quy tắc 37% (`references/rule-37-kill-scale.md`, `scripts/rule37.py`)
và test design theo lô 10 ad (`references/flat-design-test.md`, `scripts/adscore.py`). Chạy lại mô phỏng với số
của kế hoạch này:
`python3 -I scripts/rule37.py simulate --niches 6 --budget <B> --aov <giá trị đơn> --margin <biên %> --cpa <CPA giả định>`.
Ghi rõ CPA là giả định và 5 việc mà bảng mô phỏng dẫn tới (`references/channels.md` mục 5).

### 7. OKR, team, rủi ro, kế hoạch tổng
Theo `references/okr-team-handoff.md`: OKR tháng đầu có bảng giả định cần xác nhận, lịch 30 ngày; team bot (vai
trò, việc, khi nào phải xin duyệt); bảng rủi ro; bảng việc A–I với ✅ 🔶 ⬜ và đường dẫn kết quả.

### 8. Kiểm, dựng trang, bàn giao
1. `python3 -I scripts/plan_check.py <plan>` → 0 đường dẫn hỏng; dòng "giả định / chưa kiểm" đưa vào mục chờ duyệt.
2. Đối chiếu số: con số ở mục 1 kế hoạch tổng = số trong gói dữ liệu = số trên trang.
3. Trang báo cáo: đọc `guide` (topic `pages`, `design`) trước lần publish đầu; tái dùng bố cục của
   `assets/example-plan-report.html` với các mục ở `references/okr-team-handoff.md` mục 5; kiểm bằng
   `node scripts/check_page.js <site>/index.html <shots>`; publish riêng tư.
4. Nếu user dùng team bot (MausBot hoặc khác): viết `HANDOFF.md` và đóng gói theo `references/okr-team-handoff.md` mục 6.

### 9. Trả lời user
Một câu nói đã làm gì + link trang. Rồi: 6 ngách và bằng chứng, 4–6 điểm thắng, giá và biên gộp, ngân sách và kết
quả mô phỏng (nói rõ là giả định), việc đã xong và chưa xong, danh sách quyết định chờ chủ store, chi phí đã tiêu
(tạo ảnh, nếu có), host mạng đã thêm.

## Lưu ý
- Kế hoạch là đề xuất chưa kiểm chứng bằng số liệu quảng cáo thật; nói rõ ở trang và tin nhắn.
- Không viết chung chung. Mỗi mục phải đủ cụ thể để một họa sĩ, người viết quảng cáo hoặc bot làm được ngay.
- Không tự chi tiền thật, không tự bật quảng cáo, không gửi tin cho xưởng thay chủ store.
- File in chỉ tạo khi có đơn hoặc khi chủ store đồng ý in thử vài file.
- Rủi ro pháp lý nhỏ (vd bố cục theo kiểu truyền thống phổ biến) chấp nhận được; nhãn hiệu, logo, nhân vật, đội thể
  thao, tên người thật thì tránh, và slogan cần tra trước khi in.
