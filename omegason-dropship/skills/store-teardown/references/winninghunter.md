# Lấy dữ liệu quảng cáo bằng WinningHunter MCP

Gọi song song (không phụ thuộc nhau):

| Mục đích | Tool + tham số |
|---|---|
| Tổng quan store (doanh thu ước tính, app, theme, traffic nếu có) | `get_store_details {domain}` |
| Ads mạnh nhất của store | `get_store_top_ads {domain}` |
| Ads mới nhất | `search_facebook_ads {keyword: <domain>, searchkeyword: "landingurl", sort_by: "mostrecent", sort_order: "desc"}` |
| Ads chạy lâu nhất, còn sống | như trên + `sort_by: "longestrunning"`, `last_seen_from/to` = 3 ngày gần nhất |
| Ads đang scale | như trên + `scaling: "upscaling"`, `sort_by: "toprank"`, `sort_order: "asc"` |

`searchkeyword: "landingurl"` bắt mọi ad trỏ về domain dù chạy từ page nào → lộ ra cả mạng lưới page.
`find_similar_shops` thường ít giá trị cho teardown; chỉ dùng khi cần danh sách đối thủ.

## Lưu và xử lý
- Kết quả lớn được harness lưu vào file trong thư mục `tool-results` → đưa thẳng file đó vào `scripts/ads_extract.py --tag new|long|up`.
- Kết quả nhỏ (hiện trong ngữ cảnh) → ghi ra file JSON trong scratchpad rồi chạy script.
- Ảnh ad: `https://media.winninghunter.com/metalibrary/image/<hash>.jpg`; video: `.../metalibrary/video/<hash>.mp4`. Trường `image`/`poster`/`video` thường đã là URL đầy đủ.
- Chọn ~40–50 ad tiêu biểu (n*/l*/u*), mỗi ad giữ: caption, page, quốc gia, ngày bắt đầu, rank, sp đích, ghi chú.

## Mạng
Nếu proxy chặn domain store, `cdn.shopify.com` hoặc `media.winninghunter.com`: gọi `get_environment`, nói một câu lý do, rồi `update_environment` thêm đúng các host đó (người dùng sẽ duyệt). Không có ảnh thì báo cáo mất nửa giá trị.

## Diễn giải rank
`ad_rank` càng nhỏ càng mạnh trong phạm vi WH theo dõi. Viết "WH xếp #1 từ 25/11", không viết "bán chạy nhất".
