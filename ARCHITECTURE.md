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
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.6` giây (đặt trong `.env`; `.env.example` giữ 0.2), `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Theo thí nghiệm mục 4: 0.6 s ít tách lượt khi ngập ngừng, vẫn cho phép học viên nói chen. |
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
| 0 | Baseline (`.env.example`) | 4.21 (p90 8.27) | 0 | 4/5 | Session `b3766b2e`. STT nghe "grounding" thành "grading" nên `search_knowledge` trả found=false; 1 lượt LLM TTFB 6.1 s kéo latency lên 8.3 s |
| 1 | `VAD_STOP_SECS=0.6` | 2.81 (p90 3.22) | 0 | 5/5 | Session `6107ff12`. Câu "grounding" lần này STT nghe đúng nên trả lời đúng 25 điểm; không có lượt LLM chậm bất thường |
| 2 | `LLM_MAX_TOKENS=150` | 2.10 (p90 2.78) | 0 (người dùng đếm); transcript có 1 lượt bị tách ("Bot." rồi phần còn lại) | 2/5 lần hỏi đầu (4/5 tính cả hỏi lại) | Session `abc99121`, 15 lượt. STT nghe sai nhiều ("Voice Action Evil", "VAD stop sex", mảnh rác "롱?", "Lung."), bot hỏi lại nhiều lần; câu VAD cuối cùng trả lời sai hướng ("dừng sớm hơn"). Latency thấp hơn một phần vì nhiều câu hỏi lại ngắn |
| 3 | `TTS_VOICE=cedar` | 2.68 (p90 3.36) | 0 | 3/5 lần hỏi đầu (5/5 tính cả hỏi lại) | Session `43572bfc`. STT nghe "grounding" thành "rounding" và "VAD stop secs" thành "VLD stocksex", bot từ chối/hỏi lại, hỏi lại thì đúng. Người dùng nhận xét giọng cedar kém tự nhiên hơn marin khi đọc tiếng Việt |

Kết luận: chốt cấu hình #1 (`VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=300`, `TTS_VOICE=marin`, phần còn lại như baseline). Đây là cấu hình duy nhất đúng 5/5 ngay lần hỏi đầu và không có lượt bị tách. Latency đo được (2.81 s) chưa gồm thời gian VAD chờ im lặng, nên thời gian chờ thực tế cao hơn baseline khoảng 0.4 s; đổi lại câu nói có ngập ngừng ít bị chia đôi (ở #2 với 0.2 s, "Bot." bị tách thành một lượt riêng). `LLM_MAX_TOKENS=150` không cải thiện rõ: latency thấp hơn chủ yếu vì nhiều câu hỏi lại ngắn. Giọng `cedar` không nhanh hơn và nghe kém tự nhiên hơn `marin`. Hạn chế: mỗi cấu hình chỉ 5 câu, một người nói, nên chênh lệch latency chịu ảnh hưởng lớn của biến động LLM TTFB (có lượt 6.1 s ở #0) và lỗi STT với thuật ngữ tiếng Anh ("grounding", "eval", "VAD stop secs"), là nguồn lỗi lớn nhất ở mọi cấu hình. Ở phiên eval 26 câu với cấu hình chốt (`docs/EVALUATION.md`), latency trung bình lên 4.92 s do có lượt LLM TTFB 14–17 s, cho thấy số đo 5 câu chưa đủ ổn định. Pipecat 1.18 cũng cảnh báo `stop_secs` 0.6 khác giá trị khuyến nghị 0.2 mà turn analyzer dùng để ước lượng p99.

## 5. Xử lý tình huống lỗi

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Prompt yêu cầu tra cứu. Khi nhận `found=false`, bot báo chưa có thông tin trong tài liệu và gợi ý hỏi chủ đề khác. | Có: "Giá vàng SJC hôm nay" bị từ chối ở cả 4 cấu hình (sessions `b3766b2e`, `6107ff12`, `abc99121`, `43572bfc`) |
| STT nghe sai / câu mơ hồ | Khi lời nhận dạng thiếu rõ ràng, prompt yêu cầu bot hỏi lại một câu ngắn. | Có: khi STT ra "VLD stocksex" hoặc mảnh rác "롱?", bot hỏi lại ("Bạn nói rõ hơn được không?") thay vì đoán (sessions `abc99121`, `43572bfc`) |
| Người dùng ngắt lời | Khi `ALLOW_INTERRUPTIONS=true`, Pipecat cho phép lượt nói mới của người dùng ngắt lời đang phát. Lượt trợ lý có nội dung được ghi kèm cờ `interrupted`. Với `false`, `AlwaysUserMuteStrategy` bỏ qua mic phía agent khi bot đang nói. | Có: session `fe7fb1c8` câu 9, người dùng nói "Dừng lại cho mình hỏi câu khác" khi bot đang đọc, lượt trợ lý ghi `interrupted: true`, bot dừng và nghe câu mới |
| Provider lỗi 401/429/timeout | Dùng `voice-agent check --online` để kiểm tra trước khi chạy. Trong phiên, lỗi được giao cho Pipecat và SDK của provider. Bot không có retry, fallback hay câu thông báo lỗi bằng giọng nói do ứng dụng định nghĩa. | Một phần: `voice-agent check --online` với key giả báo `key bị từ chối (HTTP 401)` và exit code 1. Lỗi 429/timeout giữa phiên chưa tái hiện được |
| Người dùng im lặng lâu | Sau lời chào, bot chờ lượt nói tiếp theo. Pipeline hiện không cấu hình lời nhắc khi im lặng. Khi client ngắt kết nối, bot hủy worker runner. | Có: session `fe7fb1c8` im lặng ~19 s sau câu cuối, bot không nhắc (đúng như thiết kế hiện tại); khi ngắt kết nối log ghi `Client disconnected` và đường dẫn transcript |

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

Phần cứng và mạng thực tế khi đo latency: Intel Core i5-10400F, RAM 24 GB, Windows 11; kết nối WiFi (link 866.7 Mbps), ping trung bình tới `api.openai.com` 23 ms (4 gói, đo ngày 2026-12-12). Server chạy `localhost:7860`, client Chrome trên cùng máy.
