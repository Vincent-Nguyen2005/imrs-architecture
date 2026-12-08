# Context Pack - IMRS (dùng làm bối cảnh cho prompt AI từ Lab 4 trở đi)

**Hệ thống.** Intelligent Medical Record System (IMRS) của bệnh viện: bác sĩ tải bệnh án PDF/ảnh đơn thuốc, hệ thống trích xuất thực thể y khoa (NER) và cung cấp chat hỏi đáp phác đồ có AI. Kiến trúc phân lớp (Lab 2): WebUIController, SpeechInterface → QueryOrchestrator, RecordParser, PIIRedactor → RelationalDBConnector, VectorDBConnector → PostgreSQL, Qdrant. Tác vụ nặng (STT) chạy bất đồng bộ qua RabbitMQ (Lab 3).

**Ràng buộc (Lab 1).**

- TC-01 on-premise; TC-02 chỉ 1 GPU RTX 4090 24GB, không có GPU dự phòng; TC-03 không có đường ra Internet cho dữ liệu bệnh nhân.
- BC-01 ngân sách ≤ 15.000 USD; BC-02 hoàn thành và kiểm thử lâm sàng trong 4 tháng; BC-03 kịp mốc đánh giá chuẩn quốc tế.
- LC-01 tuân thủ luật an toàn dữ liệu y tế quốc gia (PII).

**3 ASR rút gọn (Lab 1).**

- ASR-01 Performance: 100 kết nối đồng thời, TTFT ≤ 1,5 s (p95), truy xuất tài liệu ≤ 200 ms (p95), lỗi ≤ 1%.
- ASR-02 Security: SQL/prompt injection để lấy bệnh án người khác: 100% bị chặn, 0 bản ghi rò rỉ, audit log ≤ 1 s, cảnh báo admin ≤ 5 phút.
- ASR-03 Availability: LLM chính mất kết nối: phát hiện ≤ 3 s, chuyển sang backup nội bộ ≤ 5 s, 0 lần sập app, request lỗi khi chuyển ≤ 2%, 100% phản hồi có cờ suy giảm, quay lại ≤ 60 s.

**Tính năng mới (Lab 4): Trợ lý tra cứu phác đồ dùng RAG.** Kho khoảng 5.000 PDF nội bộ, 2 loại tài liệu: phác đồ chuyên môn (chỉ bác sĩ đọc) và tài liệu hướng dẫn cho bệnh nhân. Câu trả lời phải có trích dẫn nguồn; không đủ căn cứ thì từ chối thay vì bịa.

**Quy tắc cho AI.** Không đặt con số hiệu năng mới mâu thuẫn với ASR ở trên; số nào mới phải ghi là giả định/quyết định thiết kế. Chỉ dùng dữ liệu bệnh nhân giả lập.
