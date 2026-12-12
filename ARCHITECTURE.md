# Kiến trúc Voice Agent

Chạy `voice-agent submission-check` sau khi điền kết quả thực nghiệm.

## 1. Tổng quan hệ thống

- **Domain** — Trợ lý hướng dẫn lab Day 26 Voice Agent.
- **Người dùng** — Học viên K5 làm lab Day 26 và hỏi đáp bằng giọng nói tiếng Việt.
- **Phạm vi** — Quy định, hạn nộp, rubric, cách nộp bài, checkpoint, tuning và bài nâng cao của lab. Agent từ chối câu hỏi kiến thức ngoài phạm vi tài liệu lab.

```mermaid
flowchart LR
    Mic["Micro trình duyệt"] --> In["WebRTC vào"]
    In --> STT["STT"]
    STT --> User["Bộ gom lượt người dùng<br/>Silero VAD"]
    User --> LLM["LLM"]
    LLM <-->|search_knowledge| KB[("knowledge/faq.md")]
    LLM --> TTS["TTS"]
    TTS --> Out["WebRTC ra"]
    Out --> Speaker["Loa trình duyệt"]
    Out --> Bot["Bộ gom lượt trợ lý"]
    User -.-> Log[("logs/transcript-ID.jsonl")]
    Bot -.-> Log
    Worker["PipelineWorker"] -.-> Observer["LatencyObserver"] -.-> Log
    Ready["Client sẵn sàng"] -->|Lời chào có sẵn| TTS
    Ready -.->|Ghi lời chào có sẵn| Log
    Ready -->|AGENT_GREETING trống| LLM
```

Hai bộ gom lượt cập nhật ngữ cảnh hội thoại dùng chung cho LLM. VAD nằm trong bộ gom lượt người dùng. Khi client sẵn sàng, bot thêm lời chào có sẵn vào ngữ cảnh và gửi `TTSSpeakFrame`. Nếu lời chào để trống, bot yêu cầu LLM tự giới thiệu trong một câu.

## 2. Thành phần và cấu hình baseline

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Chỉ định tiếng Việt khi nhận dạng câu hỏi. |
| LLM | OpenAI `gpt-4.1-mini` | `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300`, `LLM_BASE_URL` trống | Hỗ trợ gọi tool. Temperature thấp hạn chế biến động và giới hạn token phù hợp với câu trả lời ngắn. |
| TTS | OpenAI Realtime `gpt-realtime-2.1-mini` | `AGENT_LANGUAGE=vi`, `TTS_VOICE=marin`, `TTS_SPEED=1.0`, `TTS_INSTRUCTIONS=Đọc bằng tiếng Việt, giọng ấm, tốc độ vừa phải.` | Đặt giọng và nhịp đọc cho câu trả lời tiếng Việt. |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.2` giây, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Dùng khoảng im lặng ngắn để phát hiện cuối lượt và cho phép học viên nói chen. |
| Knowledge base | knowledge/faq.md (≥ 18 mục, nguồn: tài liệu lab trong repo) | `KNOWLEDGE_PATH=knowledge/faq.md`, `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tra cứu Markdown cục bộ, giới hạn số mục đưa vào ngữ cảnh và lọc mục dưới ngưỡng. |

## 3. Grounding và an toàn

- `prompts.py` dùng tên, persona và ngôn ngữ từ cấu hình. Với baseline, bot trả lời bằng tiếng Việt, tối đa ba câu ngắn trừ khi được yêu cầu giải thích thêm. Prompt cấm Markdown, emoji, ký hiệu đặc biệt, bảng và gạch đầu dòng trong câu trả lời đọc thành tiếng.
- Trước mọi câu hỏi kiến thức, prompt yêu cầu LLM gọi `search_knowledge` với câu truy vấn ngắn, đủ từ khóa và chỉ dùng thông tin tool trả về. Bot có thể đáp tự nhiên khi chào hỏi, cảm ơn hoặc tạm biệt. Với câu mơ hồ hoặc nghe không rõ, prompt yêu cầu hỏi lại bằng một câu ngắn.
- Retriever chuẩn hóa chữ thường và bỏ dấu tiếng Việt, so khớp unigram và bigram theo trọng số IDF, ưu tiên từ khóa khớp tiêu đề hơn phần đáp. Tool trả `found=false` và danh sách rỗng khi truy vấn rỗng hoặc không có mục đạt ngưỡng. Prompt yêu cầu nói “Xin lỗi, mình chưa có thông tin này trong tài liệu.” rồi gợi ý hỏi chủ đề khác. Việc gọi tool và từ chối dựa trên chỉ dẫn cho LLM và kết quả tra cứu.
- Transcript JSONL ghi các lượt văn bản có nội dung vào `logs/transcript-<session_id>.jsonl`. Mỗi dòng có `ts` và `session`. Dòng hội thoại có thêm `role` và `text`. Lượt trợ lý có cờ `interrupted`, lời chào cấu hình sẵn có cờ `greeting=true`. `LatencyObserver` ghi mẫu đo hợp lệ vào cùng JSONL với `type=latency` và `latency_s`, tính từ timestamp của `UserStoppedSpeakingFrame` đến `BotStartedSpeakingFrame`. Transcript không lưu audio, API key từ cấu hình, hay đối số và kết quả tool dưới dạng bản ghi riêng. Nội dung hội thoại được ghi nguyên văn, vì vậy không đọc API key vào micro. Log terminal của tool ghi câu truy vấn, cờ `found` và điểm cao nhất.

## 4. Thí nghiệm tuning

Đo từ lúc người dùng ngừng nói đến khi nghe âm thanh đầu tiên của bot. Dùng cùng bộ câu hỏi (ít nhất 5 câu) cho mỗi cấu hình, đổi một tham số so với baseline rồi khởi động lại bot. TTFB của từng dịch vụ trong terminal giúp phân tích độ trễ. Bài nâng cao C tóm tắt mẫu latency theo frame từ phiên chạy thật bằng `voice-agent latency "logs/transcript-<session_id>.jsonl"`. Đối chiếu với mốc nghe trên trình duyệt khi đánh giá độ trễ đầu cuối.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | `VAD_STOP_SECS=0.6` | TODO | TODO | TODO | TODO |
| 2 | `LLM_MAX_TOKENS=150` | TODO | TODO | TODO | TODO |
| 3 | `TTS_VOICE=cedar` | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và đánh đổi giữa độ trễ, cắt lời và độ đúng — TODO.

## 5. Xử lý tình huống lỗi

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Prompt yêu cầu tra cứu. Khi nhận `found=false`, bot báo chưa có thông tin trong tài liệu và gợi ý hỏi chủ đề khác. | TODO |
| STT nghe sai / câu mơ hồ | Khi lời nhận dạng thiếu rõ ràng, prompt yêu cầu bot hỏi lại một câu ngắn. | TODO |
| Người dùng ngắt lời | Khi `ALLOW_INTERRUPTIONS=true`, Pipecat cho phép lượt nói mới của người dùng ngắt lời đang phát. Lượt trợ lý có nội dung được ghi kèm cờ `interrupted`. Với `false`, `AlwaysUserMuteStrategy` bỏ qua mic phía agent khi bot đang nói. | TODO |
| Provider lỗi 401/429/timeout | Dùng `voice-agent check --online` để kiểm tra trước khi chạy. Trong phiên, lỗi được giao cho Pipecat và SDK của provider. Bot không có retry, fallback hay câu thông báo lỗi bằng giọng nói do ứng dụng định nghĩa. | TODO |
| Người dùng im lặng lâu | Sau lời chào, bot chờ lượt nói tiếp theo. Pipeline hiện không cấu hình lời nhắc khi im lặng. Khi client ngắt kết nối, bot hủy worker runner. | TODO |

## 6. Tái lập môi trường

- Với cấu hình baseline, tên agent là “Trợ lý hướng dẫn lab Day 26 Voice Agent”, có lời chào cấu hình sẵn và persona trợ giảng K5.
- Môi trường Windows đã kiểm tra dùng Python **3.13.14** và `pipecat-ai` **1.18.0**. Các model baseline là `gpt-4o-transcribe` (STT), `gpt-4.1-mini` (LLM) và `gpt-realtime-2.1-mini` (TTS).
- Từ thư mục gốc repo, kích hoạt `.venv`, cài dự án, sao chép `.env.example` nếu chưa có `.env` và điền `OPENAI_API_KEY` thật. Giữ các giá trị mặc định còn lại để chạy baseline.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Sau khi điền key, chạy các lệnh sau rồi mở <http://localhost:7860/client>, bấm **Connect** và cho phép truy cập micro.

```powershell
voice-agent check --online
voice-agent run
```

Phần cứng và mạng thực tế khi đo latency — TODO.
