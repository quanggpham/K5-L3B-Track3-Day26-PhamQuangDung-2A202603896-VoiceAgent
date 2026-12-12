# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Phạm Quang Dũng, 2A202603896
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Trợ lý hướng dẫn lab Day 26 Voice Agent

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: [https://drive.google.com/file/d/1sCmIQ662UKM_hnPw7grK1bjtKNplO8ID/view?usp=sharing](https://drive.google.com/file/d/1sCmIQ662UKM_hnPw7grK1bjtKNplO8ID/view?usp=sharing)

## Khai báo sử dụng AI


| Công cụ                       | Dùng cho phần nào                                                                                                                                                                                        |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Claude Code (Claude Opus 5.5) | điều phối các worker, review code, chạy test/lint, đổi `.env` giữa các cấu hình tuning, đọc transcript và log thật trong `logs/` để điền bảng tuning (`ARCHITECTURE.md` mục 4–6) và `docs/EVALUATION.md` |
| Codex (GPT) workers           | viết knowledge base + bộ eval, code bài nâng cao C (đo latency tự động) + test                                                                                                                           |
