# Changelog

Định dạng theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/); phiên bản theo [SemVer](https://semver.org/lang/vi/).

## [Unreleased]
### Added
- Tooltip hover cho toàn bộ chip skill, tool MCP, file .md, thresholds, lệnh trong `docs/index.html` và `docs/playbook-classic.html` — hiện popup 'Việc / Chạy' để user đọc dễ hiểu.
### Changed
- `docs/index.html`: đổi sang landing phong cách ecom homepage (hero, product-card grid, CTA cài plugin). Bản tài liệu chi tiết chuyển thành `docs/playbook-classic.html`.
### Changed
- `docs/index.html`: cập nhật playbook v4 — thêm section Creative Strategy Hậu Andromeda, 3 skill creative (matrix-planner/bigger-swings/ad-clone-adapt), MCP Gethookd, đa kênh, plugin trỏ repo thật.

## [1.4.0] - 2026-12-14
### Added
- Skill `store-teardown`: mổ xẻ store Shopify đối thủ từ domain (catalog JSON công khai + WinningHunter) → báo cáo artifact có ảnh sản phẩm/ảnh quảng cáo, đi sâu sản phẩm & sản phẩm đang lên, playbook copy cách làm + ngách. Kèm script kéo dữ liệu, thống kê catalog, rút ads, tải ảnh, đóng gói & kiểm tra trang.

## [1.3.0] - 2026-08-06
### Added
- Skill `bigger-swings-writer`: viết concept/hook/kịch bản/ad copy đa dạng thật (chống lazy iteration) cho WF 06.

## [1.2.0] - 2026-08-06
### Added
- Skill `creative-matrix-planner`: ma trận đa dạng 4 trụ + quota volume/win-rate, xuất batch concept brief cho WF 06.

## [1.1.0] - 2026-08-06
### Added
- Skill `ad-clone-adapt`: Replicate & Adapt mẫu quảng cáo thắng (Gethookd MCP + Higgsfield) cho WF 06.
### Added
- Nền tảng open-source: LICENSE (MIT), CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, ROADMAP.
- Issue/PR templates cho đóng góp skill, yêu cầu chỉnh sửa, báo lỗi, đề xuất tính năng.
- CI `validate.yml`: kiểm plugin + sinh catalog trên mỗi PR.
- `scripts/validate_plugin.py`, `scripts/generate_catalog.py`, `SKILLS.md`.
- `docs/`: playbook HTML + mẫu skill.

## [1.0.0] - 2026-08-05
### Added
- Plugin `omegason-dropship`: orchestrator 10 workflow + 29 skill + command `/greenlight`.
