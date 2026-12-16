# Ví dụ đã làm: Little Quilt House → store quilt cạnh tranh (14–15/12/2026)

Dùng làm thước đo độ sâu, không phải khuôn nội dung. Teardown gốc nằm trong skill store-teardown (`references/example-littlequilthouse.md`), nếu đã cài.

## 1. Chiến lược
- **Đối thủ thắng nhờ:** in theo đơn nên không tồn kho; AI sinh thiết kế theo khoảng 11 bố cục lặp lại; rải hàng
  nghìn mẫu qua nhiều ngách; test quảng cáo rất nhanh (hơn 50.000 ad, gần 50 page); nhân mẫu thắng sang sản phẩm đi kèm.
- **Mình thắng ở:** bố cục có một hình chính, giống quilt thật; đúng chi tiết ngách; chữ thật và cá nhân hóa; trung
  thực "in trên mặt chăn, đường chần là thật" (khách đối thủ phàn nàn "không phải quilt", "mỏng", "giao 3 tuần");
  ba kênh thay vì chỉ Meta.
- **Mình học theo:** một chủ đề nhiều cảnh; câu chữ ngắn trên chăn; tên sản phẩm là từ khóa ngách viết thẳng (mẫu
  hạng 2 toàn store tên là "Electrical Lineworker"); nhân mẫu thắng sang gối, khăn bàn.

## 2. Ngách (đã kiểm lại bằng `niche_scan.py` + `niche_pack.py` trên dữ liệu 240 mẫu bán chạy)
| Ngách | Bằng chứng | Khoảng trống |
|---|---|---|
| Dachshund | 6 mẫu trong top 240, có mẫu hạng 1; 491 sản phẩm | Hài hước về hành vi, tưởng nhớ, chọn kiểu lông, cá nhân hóa |
| Thợ đường dây | 27 sản phẩm nhưng 3 mẫu trong top 240, hạng 2 và 18 (hạng 2 nằm ngoài collection `lineworkers`) | Giọng người vợ, người mẹ; quà lên thợ chính; đúng đồ nghề |
| Chim hồng y | 1.154 sản phẩm, 6 mẫu trong top 240 | Quà tưởng nhớ có tên và năm; bốn mùa |
| Làm vườn | Chủ đề xuất hiện nhiều nhất trong top 240 | Bản sắc người làm vườn thật, đúng mùa hoa, tên con cháu |
| Texas | Collection bang lớn nhất (456), 4 mẫu trong top 240 | Người Texas xa quê, vùng bị bỏ quên, tên thị trấn |
| Trang trại bò | 7 mẫu gia súc trong top 240, một mẫu được làm video | Cảnh lao động thật, tên trang trại và năm lập, đúng giống bò |

## 3. Hệ thống thiết kế
10 template gốc: T01 Medallion Story, T02 Attic Windows, T03 Row Story, T04 Album Appliqué, T05 Hex Garden, T06
Scenic Panorama, T07 Star Burst, T08 Storybook Sampler, T09 Dresden Ring, T10 Stained Glass. Mỗi template có hình
chính ≥ 30% diện tích, bảng vải riêng mỗi ngách, vùng chữ trống để ghép chữ bằng font thật (Rye, DM Serif Display,
Great Vibes, Alfa Slab One…). Tỷ lệ 10:11 theo file in của xưởng (5000 × 5500 px); chữ trong khung an toàn 412 px của
xưởng, hình ra tới 250 px.

## 4. Khung prompt quilt (rút gọn)
```
A flat, perfectly front-facing view of a finished handmade quilt that fills the entire image edge to edge ...
QUILT CONSTRUCTION / LAYOUT (with proportions) / HERO (insider details) / SUPPORTING SCENES / PIECED BLOCKS /
FABRICS: only real quilting cottons ... palette strictly limited to <names + hex> / QUILTING STITCHES / APPLIQUÉ STYLE /
TEXT ZONES: leave <zones> as plain solid fabric with NO lettering / BINDING / OUTER BAND ...
No text, no letters, no logos, no watermark, no people's faces in close-up, no photorealistic prints.
```

## 5. Xưởng và giá
Xưởng Pawdo (Blanket Quilt, chần quả trám): Throw $23.54 tới Mỹ đã gồm ship; bán $79.95 → biên trước phí 70,6%, ROAS
hòa vốn 1,49. Đối thủ bán Throw $69.95 (nhóm test A) và $79.95 (nhóm B). Merchize là dự phòng. Xưởng ghi "không
khuyến nghị giặt máy": phải vào mô tả.

## 6. Kênh và quy tắc
6 campaign test (mỗi ngách 1), 1 ad set rộng, 4 mẫu × 3 creative bật theo đợt; vòng 20 ngày theo quy tắc 37%.
Mô phỏng 8.000 lần ($3.000, 6 ngách, giá trị đơn $85, biên 70%, CPA trung vị $100 giả định): chia đều lỗ $974; pha
Nhìn 37% lỗ $502 và dừng oan 13% ngách tốt; pha Nhìn 10% lỗ $269 nhưng dừng oan 23%.

## 7. Kết quả sản xuất
- Đợt 1: 24 mẫu (6 ngách × 4), 18 qua cổng duyệt lần đầu, 22 sau khi làm lại.
- Đợt 2: 6 subagent opus chạy song song, mỗi ngách đủ 10 mẫu qua duyệt = 60 mẫu; 59 mẫu có ảnh quảng cáo treo chăn dùng được.
- Chi phí tạo ảnh cả dự án khoảng $46 (khoảng $0.15 mỗi lần gọi).
- Chưa có người trong nghề xem mẫu; khoảng một phần ba mẫu đợt 2 có hình chính dưới 30%.

## 8. Lỗi đã gặp và cách tránh
- Viết sai số mẫu bán chạy của ngách thợ đường dây (1 thay vì 3): đếm cả mẫu ngoài collection.
- Bản vẽ bố cục làm hình chính nhỏ ở 5 template nhiều ô: không đưa bản vẽ cho các template đó.
- Subagent bị dừng giữa chừng khi user ngắt: brief phải có mục "chạy tiếp" (đọc file đã có, đánh số SKU tiếp, không làm lại).
- Ngưỡng so khớp ảnh quảng cáo đặt quá chặt (SSIM 0,45): ảnh tốt chỉ đạt 0,40–0,55; hạ còn 0,33.
- Ảnh thiết kế cùng tỷ lệ khung ảnh quảng cáo bị model cho tràn kín khung: chừa lề 16% ở ảnh đầu vào.
- Năm trên ảnh mockup sai một chữ số không quan trọng (khách tự điền); chỗ vô lý trong thiết kế mới quan trọng.
