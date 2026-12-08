# LAB 1 - ELICITING ARCHITECTURAL DRIVERS & WRITING CONCRETE ASR SCENARIOS

- Môn học: CMU-SE 403 - Kiến trúc và Thiết kế phần mềm
- Sinh viên/Nhóm: [SV CẦN LÀM: họ tên, MSSV]
- Hệ thống: Intelligent Medical Record System (IMRS)

<!-- Rà soát: bản cũ chỉ có 2 ràng buộc kỹ thuật, thiếu "không có đường ra Internet", thiếu cột Loại/Nguồn/Hệ quả kiến trúc, xếp PII vào Business mà không giải thích → đã bổ sung bảng 5 cột và tách PII thành 2 dòng. -->

## 1. System Context

Hệ thống mục tiêu là **Intelligent Medical Record System (IMRS)**, hệ thống bệnh án thông minh của bệnh viện.

Hệ thống cho phép bác sĩ:

- Tải lên các tệp bệnh án không cấu trúc như PDF và ảnh chụp đơn thuốc.
- Tự động trích xuất các thực thể y khoa (thuốc, chẩn đoán, liều dùng) bằng NER.
- Tra cứu phác đồ điều trị qua giao diện chat hỏi đáp tích hợp AI.

## 2. Constraints Analysis

### 2.1 Bảng ràng buộc

| Mã | Ràng buộc | Loại | Nguồn trong bối cảnh | Hệ quả kiến trúc |
| --- | --- | --- | --- | --- |
| TC-01 | Hệ thống chạy trên cụm máy chủ nội bộ của bệnh viện (on-premise) | Technical | Đề bài: hạ tầng triển khai là cụm máy chủ nội bộ | Không dùng dịch vụ PaaS/SaaS đám mây; mọi thành phần (LLM, vector DB, CSDL, hàng đợi) phải tự triển khai và tự vận hành |
| TC-02 | Chỉ có 1 GPU NVIDIA RTX 4090, 24GB VRAM | Technical | Đề bài: tài nguyên phần cứng hiện có | Giới hạn kích thước mô hình (cần mô hình cỡ vừa, quantization); GPU là tài nguyên dùng chung giữa LLM, NER và embedding nên phải lập lịch/gom lô; chỉ 1 GPU nên **không có GPU dự phòng**, cần mô hình backup chạy trên CPU |
| TC-03 | Không có đường ra Internet cho dữ liệu bệnh nhân | Technical (hệ quả của LC-01) | Suy ra từ yêu cầu dữ liệu không rời mạng bệnh viện | Không dùng LLM API hay embedding API đám mây; firewall chặn egress từ các nút IMRS; trọng số mô hình và gói cài đặt phải đưa vào bằng kênh ngoại tuyến đã duyệt |
| BC-01 | Ngân sách tối đa 15.000 USD | Business | Đề bài | Ưu tiên phần mềm mã nguồn mở (PostgreSQL, Qdrant, RabbitMQ, LLM mã nguồn mở); không mua thêm GPU thứ hai nếu không đủ ngân sách |
| BC-02 | Hoàn thành **và kiểm thử lâm sàng** trong 4 tháng | Business | Đề bài | Chọn công nghệ quen thuộc, kiến trúc đơn giản vừa đủ; phải dành thời gian cho kiểm thử lâm sàng nên phạm vi phát triển thực tế ngắn hơn 4 tháng |
| BC-03 | Phải kịp mốc đánh giá chuẩn quốc tế của bệnh viện | Business | Đề bài: tiến độ gắn với đợt đánh giá chuẩn quốc tế | Mốc cố định, không lùi được; cần tài liệu kiến trúc, nhật ký kiểm toán (audit log) đủ để trình hội đồng đánh giá |
| LC-01 | Tuân thủ luật an toàn dữ liệu y tế quốc gia về thông tin định danh cá nhân (PII) | Business (pháp lý) | Đề bài: dữ liệu y tế không được đưa ra ngoài mạng bệnh viện | Là ràng buộc pháp lý, không thương lượng được. Dẫn tới TC-03 và yêu cầu che PII (PIIRedactor), phân quyền truy cập, ghi audit log |

### 2.2 Giải thích cách phân loại

- **Technical** là ràng buộc về công nghệ và hạ tầng mà kiến trúc buộc phải chấp nhận: nơi triển khai (TC-01), phần cứng (TC-02), kết nối mạng (TC-03).
- **Business** là ràng buộc đến từ tổ chức: tiền (BC-01), thời gian (BC-02, BC-03) và nghĩa vụ pháp lý (LC-01).
- Ràng buộc PII có **bản chất kép**. Gốc của nó là nghĩa vụ pháp lý của bệnh viện (LC-01, thuộc Business), nhưng khi áp vào hệ thống thì trở thành một giới hạn kỹ thuật cụ thể: không có đường ra Internet cho dữ liệu (TC-03). Tách thành hai dòng giúp truy vết rõ: khi luật thay đổi thì xem lại LC-01, còn khi thiết kế mạng thì kiểm tra TC-03.

## 3. ASR Scenarios

Các con số trong mục này là **mục tiêu thiết kế do nhóm đặt ra** cho bối cảnh bệnh viện, không phải số đo. Chúng là nguồn duy nhất cho các con số hiệu năng, bảo mật và sẵn sàng ở Lab 4 đến Lab 7.

<!-- Rà soát: bản cũ có Response Measure chỉ 1 chỉ số (TTFT < 1.5 s, không nói percentile), ASR-02 và ASR-03 thiếu chỉ số định lượng về thời gian log, cảnh báo, phát hiện lỗi, tỷ lệ request thất bại → đã bổ sung nhiều chỉ số đo được. Giữ nguyên ngưỡng 1,5 s và 5 s của SV. -->

### 3.1 ASR-01 - Performance

| Thành phần | Nội dung |
| --- | --- |
| Source | Bác sĩ đã đăng nhập |
| Stimulus | Gửi một câu hỏi tra cứu phác đồ điều trị qua giao diện chat |
| Artifact | QueryOrchestrator, phân hệ truy xuất RAG (embedding + vector DB) và LLM chính trên GPU |
| Environment | Giờ cao điểm, vận hành bình thường, 100 kết nối đồng thời |
| Response | Hệ thống truy xuất các đoạn phác đồ liên quan, gửi ngữ cảnh cho LLM và bắt đầu stream câu trả lời về giao diện |
| Response Measure | (1) TTFT (Time To First Token) **≤ 1,5 s ở p95**; (2) thời gian truy xuất tài liệu (embedding câu hỏi + tìm kiếm vector có lọc quyền) **≤ 200 ms ở p95**; (3) tỷ lệ yêu cầu lỗi (HTTP 5xx hoặc timeout) **≤ 1%** |

### 3.2 ASR-02 - Security

| Thành phần | Nội dung |
| --- | --- |
| Source | Người dùng không có thẩm quyền (tài khoản hợp lệ nhưng không phụ trách bệnh nhân, hoặc kẻ tấn công nội bộ) |
| Stimulus | Gửi SQL Injection qua tham số tìm kiếm hoặc Prompt Injection trong câu hỏi chat nhằm lấy bệnh án của bệnh nhân khác |
| Artifact | API Gateway, QueryOrchestrator, RelationalDBConnector, VectorDBConnector, kho dữ liệu bệnh án |
| Environment | Hệ thống vận hành bình thường |
| Response | Phát hiện và chặn yêu cầu, trả thông báo lỗi chung không lộ chi tiết nội bộ, ghi audit log, cảnh báo quản trị viên |
| Response Measure | (1) **100%** yêu cầu tấn công trong bộ kiểm thử bảo mật bị chặn; (2) **0** bản ghi bệnh án trái phép bị trả về; (3) sự kiện được ghi vào audit log trong **≤ 1 s**; (4) quản trị viên nhận cảnh báo trong **≤ 5 phút** |

### 3.3 ASR-03 - Availability

| Thành phần | Nội dung |
| --- | --- |
| Source | Dịch vụ LLM nội bộ (Primary LLM Worker trên GPU) |
| Stimulus | LLM chính mất kết nối đột ngột (tiến trình treo, GPU lỗi, hết bộ nhớ) |
| Artifact | Lớp phục vụ mô hình (LLM Serving Gateway) và QueryOrchestrator |
| Environment | Đang xử lý tác vụ phân tích bệnh án trực tuyến, vận hành bình thường |
| Response | Phát hiện lỗi, tự động chuyển sang mô hình backup ngoại tuyến (chạy trên CPU, nội bộ), ứng dụng chính không sập, thông báo cho bác sĩ đang ở chế độ suy giảm, tự quay lại mô hình chính khi phục hồi |
| Response Measure | (1) phát hiện lỗi trong **≤ 3 s**; (2) chuyển sang backup hoàn tất trong **≤ 5 s** kể từ khi mất kết nối; (3) **0** lần sập ứng dụng chính; (4) tỷ lệ yêu cầu thất bại trong cửa sổ chuyển đổi **≤ 2%**, mỗi yêu cầu thất bại nhận thông báo lỗi rõ ràng; (5) **100%** phản hồi từ backup có thông báo "chế độ suy giảm"; (6) quay lại mô hình chính trong **≤ 60 s** sau khi mô hình chính phục hồi |

### 3.4 Bảng tóm tắt số liệu ASR (dùng cho Lab 4 đến Lab 7)

| Mã chỉ số | Giá trị | ASR |
| --- | --- | --- |
| M-PERF-1 | TTFT ≤ 1,5 s (p95), 100 kết nối đồng thời | ASR-01 |
| M-PERF-2 | Truy xuất tài liệu ≤ 200 ms (p95) | ASR-01 |
| M-PERF-3 | Tỷ lệ lỗi ≤ 1% | ASR-01 |
| M-SEC-1 | 100% tấn công bị chặn, 0 bản ghi rò rỉ | ASR-02 |
| M-SEC-2 | Audit log ≤ 1 s, cảnh báo admin ≤ 5 phút | ASR-02 |
| M-AVA-1 | Phát hiện ≤ 3 s, failover ≤ 5 s, 0 lần sập | ASR-03 |
| M-AVA-2 | Request lỗi khi chuyển ≤ 2%, 100% có cờ suy giảm, quay lại ≤ 60 s | ASR-03 |

## 4. Conclusion

Lab 1 xác định 7 ràng buộc kỹ thuật, kinh doanh và pháp lý của IMRS, cùng 3 kịch bản ASR (Performance, Security, Availability) theo cấu trúc 6 thành phần của CMU SEI. Mỗi kịch bản có Response Measure định lượng, làm căn cứ cho các quyết định kiến trúc ở các Lab sau.
