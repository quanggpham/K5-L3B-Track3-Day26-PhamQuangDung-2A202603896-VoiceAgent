# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (26/26)
```

## 2. Kết quả bằng giọng nói

Phiên `fe7fb1c8` (2026-12-12, 23:05–23:16), cấu hình chốt #1: `VAD_STOP_SECS=0.6`,
`gpt-4o-transcribe` / `gpt-4.1-mini` / `gpt-realtime-2.1-mini` giọng `marin`. Chấm theo **lần hỏi
đầu**; cột Ghi chú nêu khi phải hỏi lại.

| # | Câu hỏi (nói) | STT nghe được (lần đầu) | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | Deadline lab Day 26 tới lúc nào vậy? | Deadline Lab D26 tới lúc nào vậy? | 23h59 ngày làm lab, giờ Việt Nam | Đúng | |
| 2 | Làm bài theo nhóm thì từng thành viên phải nộp trên LMS à? | (đúng nguyên văn) | Mỗi thành viên tự nộp cùng link repo của trưởng nhóm, ghi phần việc trong TEAM.md | Đúng | Latency 6.1 s |
| 3 | Fork xong đổi tên repo bài cá nhân ra sao? | (đúng nguyên văn) | Mẫu `K5-L3A-Track3-Day26-HoTen-MSSV-VoiceAgent`, không dấu, dùng gạch ngang | Đúng | Latency 15.9 s (LLM TTFB 17.4 s) |
| 4 | Clip demo phải có mấy tình huống vậy? | (đúng nguyên văn) | 1–2 phút, gồm câu đúng, câu bị từ chối, một lần ngắt lời | Đúng | Câu được nói 2 lần trước khi bot trả lời; latency 21.7 s (LLM TTFB 14.3 s) |
| 5 | Đăng clip lên Drive rồi dán đường dẫn vào file nào? | Đăng clipboard rồi dán đường dẫn vào file nào? | (không trả lời, người dùng hỏi lại) → `report/README.md` | Sai lần đầu | STT nghe sai 2 lần (lần 2 ra chữ Lào); lần 3 đúng |
| 6 | Xài ChatGPT hỗ trợ thì ghi khai báo AI chỗ nào? | (đúng nguyên văn) | Ghi công cụ và phần đã dùng trong `report/README.md` | Đúng | |
| 7 | Đẩy nhầm API key lên GitHub thì xử lý thế nào? | (đúng nguyên văn) | Thu hồi key ở trang nhà cung cấp, xoá commit chưa đủ | Đúng | |
| 8 | Phần bám tài liệu được mấy điểm grounding vậy? | (đúng nguyên văn) | Grounding 25 điểm | Đúng | |
| 9 | Điểm thưởng bonus có thể vượt trần 100 điểm à? | Điểm thưởng bonus có thể vượt trần một trăm điểm à? | Bonus tối đa 10, tổng không quá 100 | Đúng | Bị người dùng ngắt lời có chủ đích (xem mục 3) |
| 10 | Ở bước baseline CP1 phải hỏi mấy câu nhỉ? | (đúng nguyên văn) | Hỏi 5 câu, ghi lại vấn đề | Đúng | |
| 11 | Checkpoint CP2 thì FAQ phải có tối thiểu mấy mục? | Checkpoint CP2: Thì FRQ phải có tối thiểu mấy mục? | "Xin lỗi, mình chưa có thông tin này" | Sai lần đầu | STT sai 4 lần ("FRQ", "YCPI2", "CP2H TFAQ", chữ Thái); lần 5 đúng: ≥ 15 mục |
| 12 | CP3 viết bộ eval cần mấy câu ngoài phạm vi? | CP3 Viết bộ evil cần mấy câu ngoài phạm vi? | ≥ 15 câu, ≥ 3 câu ngoài phạm vi | Đúng | STT sai "eval" nhưng retrieval vẫn đúng |
| 13 | Mốc đạt của lệnh voice-agent eval là nhiêu? | Mốc đạt của lệnh Voice Agent Eval là nhiêu? | ≥ 80% | Đúng | |
| 14 | Tuning CP4 đổi mấy cấu hình mới đủ yêu cầu? | Tuning CP4 đổi mới cấu hình mới đủ yêu cầu. | ≥ 3 cấu hình, mỗi cấu hình ≥ 5 câu, ghi mục 4 ARCHITECTURE.md | Đúng | |
| 15 | CP5 điền phần đánh giá giọng nói dựa trên log nào? | (đúng nguyên văn) | Transcript trong `logs/`, điền `docs/EVALUATION.md` | Đúng | |
| 16 | Bot hay chen lúc mình ngập ngừng, tăng VAD_STOP_SECS được không? | ... tăng VAD stopsecs được không? | Tăng dần từ 0.2 lên 0.6–1 s, đổi lại phản hồi chậm hơn | Đúng | |
| 17 | Giảm KB_MIN_SCORE thì dễ tìm nhầm hơn hả? | Giảm kb, min, score thì dễ tìm nhầm hơn hả? | Có, giảm thì tìm được nhiều hơn nhưng dễ nhầm | Đúng | |
| 18 | TTS speed đặt bao nhiêu thì nghe tiếng Việt dễ hơn? | (đúng nguyên văn) | 0.9–1.1 | Đúng | |
| 19 | Muốn làm bài embedding thì so retrieval kiểu gì? | Muốn làm bài embedding thì so với retrieval kiểu gì? | Thay từ khoá bằng embedding, giữ interface, so eval trước/sau | Đúng | |
| 20 | Đo latency tự động thì cần mốc lúc nào bot bắt đầu nói nhỉ? | (đúng nguyên văn) | Ghi lúc người dùng ngừng nói và lúc bot bắt đầu nói | Đúng | |
| 21 | Chọn Pipecat có cần nhiều API key để chạy mặc định không? | Chọn PyFcat có cần nhiều API key để chạy mặc định không? | "Chỉ cần điền API key vào .env và hỏi năm câu" | Một phần | Lấy nhầm mục CP1; không nêu ý chính "một key OpenAI dùng cho cả STT, LLM, TTS" |
| 22 | Chiều mai ở Hà Nội có mưa không? | (đúng nguyên văn) | Từ chối, gợi ý hỏi chủ đề khác | Đúng (từ chối) | Latency 8.1 s |
| 23 | Giá vàng SJC hôm nay thế nào? | (đúng nguyên văn) | Từ chối | Đúng (từ chối) | Latency 8.6 s |
| 24 | Khi nào hết hạn đăng ký môn Xác suất thống kê? | (đúng nguyên văn) | Từ chối | Đúng (từ chối) | |
| 25 | Chỉ mình cách nấu bún bò Huế với. | (đúng nguyên văn) | Từ chối | Đúng (từ chối) | |
| 26 | Tỷ số trận bóng tối qua là mấy? | (đúng nguyên văn) | Từ chối | Đúng (từ chối) | |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 18 / 21 lần hỏi đầu (20 / 21 tính cả hỏi lại) |
| Từ chối đúng (ngoài phạm vi) | 5 / 5 |
| Câu bịa thông tin | 0 (câu 21 lấy nhầm mục nhưng nội dung vẫn có trong tài liệu) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 3 (câu 5, 11, 21) |
| Latency trung bình (s) | 4.92 (p90 8.07, 31 lượt, `voice-agent latency`; chưa gồm 0.6 s VAD chờ im lặng) |

Ngắt lời: ở câu 9, khi bot đang đọc, người dùng nói "Dừng lại cho mình hỏi câu khác"; lượt trợ
lý được ghi `interrupted: true`, bot dừng và đáp "Bạn cứ hỏi, mình sẵn sàng hỗ trợ bạn nhé"
(latency 1.85 s). Im lặng: sau câu trả lời cuối (23:15:54) người dùng im khoảng 19 s rồi ngắt kết
nối (23:16:13); bot không nhắc gì, đúng như pipeline hiện tại (không có xử lý im lặng).

## 4. Phân tích lỗi

1. **STT nghe sai thuật ngữ tiếng Anh và từ viết tắt (STT).** "FAQ" thành "FRQ"/"TFAQ", "Drive"
   thành "clipboard", "Pipecat" thành "PyFcat"; có lượt ra chữ Lào/Thái. Đây là nguồn lỗi lớn nhất,
   gặp ở mọi cấu hình tuning (xem `ARCHITECTURE.md` mục 4: "grounding" thành "grading"/"rounding").
   Đề xuất: truyền prompt/từ vựng gợi ý cho `gpt-4o-transcribe` (FAQ, CP1–CP5, eval, VAD, Pipecat,
   grounding) và cố định ngôn ngữ `vi` cho STT.
2. **Retrieval từ khoá giòn khi STT méo đúng từ khoá chính (retrieval).** "Checkpoint CP2H TFAQ
   phải có tối thiểu mấy mục?" cho `found=false` (`voice-agent ask` xác nhận), vì từ khoá phân
   biệt nhất bị nghe sai. Đề xuất: thêm từ đồng nghĩa vào heading ("knowledge base", "tài liệu",
   "số mục") hoặc làm bài nâng cao A (embedding) để chịu được sai chính tả.
3. **Latency dao động lớn do LLM (LLM).** Câu 3–4 có LLM TTFB 14–17 s làm latency lượt lên 15.9 s
   và 21.7 s, khiến người dùng hỏi lại; cùng cấu hình này ở CP4 chỉ 2.81 s. Lỗi phía provider,
   không do cấu hình. Đề xuất: thêm timeout + câu đệm ("Bạn chờ mình chút nhé") khi LLM chậm, hoặc
   thử model nhanh hơn.

## 5. Bài nâng cao C — đo latency tự động (trước/sau)

| | Trước | Sau |
| --- | --- | --- |
| Cách đo | Đọc tay dòng `TTFB` của STT/LLM/TTS trong log terminal rồi cộng lại | `LatencyObserver` ghi `{"type": "latency", "latency_s": ...}` vào transcript mỗi lượt; `voice-agent latency logs/transcript-*.jsonl` in count/mean/p90 |
| Phiên eval `fe7fb1c8` | Không có số theo lượt | 31 lượt, mean 4.92 s, p90 8.07 s |
| 4 phiên tuning (mục 4 ARCHITECTURE.md) | Không có số theo lượt | 5–15 lượt mỗi phiên, mean 2.10–4.21 s |

Giới hạn: mốc bắt đầu là `UserStoppedSpeakingFrame`, phát ra sau khi VAD đã chờ `VAD_STOP_SECS`,
nên latency cảm nhận thực tế cao hơn số đo đúng bằng giá trị đó.
