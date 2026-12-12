# Trợ lý hướng dẫn lab Day 26 Voice Agent

## Hạn chót nộp bài lab Day 26 là mấy giờ?

Hạn nộp là 23 giờ 59 ngày làm lab, theo giờ Việt Nam. Coach có thể gia hạn tối đa 48 giờ.

## Làm nhóm thì ai nộp link repo lên LMS?

Mỗi thành viên tự nộp cùng một link repo lên LMS. Nhóm dùng repo của trưởng nhóm và ghi rõ phần việc từng người trong TEAM.md.

## Đặt tên repo cá nhân theo mẫu nào?

Mẫu là K5-L3A-Track3-Day26-HoTen-MSSV-VoiceAgent. Thay L3A bằng L3B nếu bạn học lớp L3B, điền tên không dấu, không khoảng trắng và dùng dấu gạch ngang giữa các phần.

## Video demo cần quay những tình huống nào?

Quay màn hình có tiếng trong một đến hai phút. Demo một câu trả lời đúng theo tài liệu, một câu ngoài phạm vi bị từ chối và một lần ngắt lời bot.

## Dán đường dẫn video demo trên Google Drive vào file nào?

Tải video lên Google Drive và bật quyền xem cho bất kỳ ai có đường liên kết. Dán link vào report/README.md.

## Dùng ChatGPT hay công cụ hỗ trợ khác thì ghi khai báo AI ở đâu?

Bạn được dùng AI để viết code và tài liệu. Ghi rõ công cụ nào đã dùng và dùng cho phần nào trong report/README.md, đồng thời bảo đảm bạn giải thích được mọi phần đã nộp.

## Lỡ commit API key lên repo thì xử lý thế nào?

Thu hồi ngay API key đó ở trang của nhà cung cấp. Chỉ xóa commit thì chưa đủ.

## Rubric chấm bao nhiêu điểm cho grounding?

Grounding chiếm 25 điểm. Agent cần trả lời đúng theo tài liệu, từ chối câu ngoài phạm vi và tránh bịa thông tin.

## Điểm thưởng bonus có được cộng vượt trần 100 điểm không?

Bonus tối đa 10 điểm và dùng để bù điểm mất ở phần bắt buộc. Tổng điểm cuối cùng tối đa là 100.

## Chạy baseline ở bước CP1 thì cần hỏi mấy câu?

Cài đặt theo README, điền API key vào file .env, chạy agent rồi hỏi năm câu. Ghi lại những vấn đề bạn quan sát được.

## CP2 cần bao nhiêu mục trong kho kiến thức FAQ?

CP2 cần ít nhất 15 mục từ tài liệu thật của một chủ đề. Đổi tên, lời chào và phong cách của trợ lý cho hợp với chủ đề đó.

## CP3 cần bao nhiêu câu eval và câu ngoài phạm vi?

Bộ eval cần ít nhất 15 câu, trong đó ít nhất ba câu ngoài phạm vi có expect là null. Diễn đạt câu hỏi khác với tiêu đề trong kho kiến thức.

## Chạy voice-agent eval cần đạt độ chính xác bao nhiêu?

Chạy voice-agent eval để đo độ chính xác truy xuất tài liệu. Kết quả cần đạt ít nhất 80 phần trăm.

## CP4 tuning phải thử bao nhiêu cấu hình và đo gì?

Thử ít nhất ba cấu hình, hỏi cùng ít nhất năm câu ở mỗi cấu hình. Ghi kết quả đo thực tế và lý do chọn cấu hình vào mục 4 của ARCHITECTURE.md.

## CP5 đánh giá bằng giọng nói và ghi transcript thế nào?

Hỏi bằng giọng nói đủ bộ câu hỏi. Dùng transcript trong thư mục logs để điền docs/EVALUATION.md và xóa thông tin cá nhân trước khi đưa trích đoạn vào.

## Bot cắt lời khi người dùng ngập ngừng thì chỉnh VAD_STOP_SECS thế nào?

Tăng dần VAD_STOP_SECS từ mặc định 0,2 giây và thử 0,6 đến một giây. Chờ lâu hơn giúp bot ít cắt lời khi bạn ngập ngừng, nhưng phản hồi sẽ chậm hơn.

## Ngưỡng KB_MIN_SCORE ảnh hưởng thế nào đến việc từ chối?

Tăng KB_MIN_SCORE thì bot từ chối nhiều hơn. Hạ ngưỡng giúp tìm được nhiều câu hơn nhưng dễ lấy nhầm mục.

## Chỉnh tốc độ giọng đọc tiếng Việt bằng TTS_SPEED thế nào?

TTS_SPEED có khoảng từ 0,25 đến 1,5. Với tiếng Việt, khoảng 0,9 đến 1,1 thường dễ nghe.

## Bài nâng cao về embedding retrieval cần làm gì?

Thay tìm kiếm từ khóa bằng embedding và giữ nguyên giao diện tìm kiếm. So sánh kết quả eval trước và sau, nhất là với câu dùng từ đồng nghĩa.

## Bài nâng cao đo latency tự động cần ghi thời điểm nào?

Ghi lúc người dùng ngừng nói và lúc bot bắt đầu nói cho từng lượt. Tính độ trễ, lưu vào transcript và thêm lệnh in trung bình và phân vị 90.

## Vì sao lab chọn framework Pipecat?

Pipecat giúp học viên chạy nhanh trong buổi học, dùng một API key OpenAI cho nhận dạng giọng nói, mô hình ngôn ngữ và đọc câu trả lời. Bạn có thể chỉnh tham số qua file .env.
