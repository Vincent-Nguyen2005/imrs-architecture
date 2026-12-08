# ADR-0002: Cơ chế phân quyền truy xuất tài liệu trong phân hệ RAG

<!-- Nguồn: AI nháp (Claude); SV đọc, kiểm chứng và bổ sung 1 hệ quả tiêu cực tự phân tích. -->

## Status

Accepted (2026-11-07)

## Context

Kho tài liệu có hai loại: phác đồ chuyên môn (chỉ bác sĩ) và hướng dẫn dành cho bệnh nhân. Người dùng không có thẩm quyền không được nhận nội dung ngoài quyền của mình, kể cả qua câu trả lời do LLM tổng hợp. Chiến thuật bảo mật áp dụng là Authorize Actors.

Driver liên quan: Q-02 (phân quyền theo vai trò), Q-03 (PII và nhật ký), F-03 (metadata allowed_role) và Kịch bản 2 (Security) của Lab 1.

Ba phương án được so sánh ở LAB4_RAG_DESIGN.md mục 2.3: lọc metadata trong truy vấn vector (pre-filter), lọc sau khi truy xuất (post-filter), và tách collection theo vai trò.

## Decision

Dùng pre-filter: mỗi truy vấn tới Qdrant bắt buộc kèm điều kiện allowed_role chứa vai trò của người hỏi.

- Vai trò do AccessPolicy xác định phía máy chủ từ phiên đã xác thực, không lấy từ tham số do client tự khai báo.
- VectorDBConnector bắt buộc có tham số vai trò, nên không có đường truy vấn nào bỏ qua bộ lọc.
- QueryOrchestrator kiểm tra lại allowed_role của từng đoạn kết quả trước khi đưa vào PromptBuilder. Đây là lớp kiểm tra thứ hai, không thay thế pre-filter.
- ResponseCache dùng khóa gồm vai trò và câu hỏi, để câu trả lời dành cho bác sĩ không bị trả cho bệnh nhân.

## Alternatives Considered

Post-filter (lấy top-k trên toàn kho rồi loại tài liệu trái quyền): bị loại làm cơ chế chính vì hai lý do.

- Đoạn tài liệu trái quyền đã rời kho vector và nằm trong bộ nhớ ứng dụng trước khi bị loại; một lỗi ở bước lọc là lộ dữ liệu.
- Số kết quả còn lại có thể ít hơn k, vì một phần top-k bị loại sau khi đã chọn.

Tách collection riêng theo vai trò: chưa chọn. Cách ly mạnh về cấu trúc và khả thi khi chỉ có hai vai trò, nhưng tài liệu dùng chung nhiều vai trò phải lưu trùng hoặc truy vấn nhiều collection, và mỗi vai trò mới đòi hỏi thêm collection. Tài liệu Qdrant về multitenancy khuyên giữ chung một collection và cách ly trong collection đó (ví dụ bằng payload) thay vì tạo collection riêng cho từng nhóm người dùng. Giữ làm phương án dự phòng nếu bệnh viện yêu cầu cách ly cứng hơn.

## Consequences

Hệ quả tích cực:

- Quyền được thực thi tại kho dữ liệu: đoạn trái quyền không được trả ra khỏi Qdrant.
- Thêm vai trò mới chỉ cần thêm giá trị allowed_role, không đổi cấu trúc collection.
- Cùng một collection nên giữ được thiết kế đơn giản của ADR-0001.

Hệ quả tiêu cực và rủi ro:

- An toàn phụ thuộc việc luôn gắn đúng bộ lọc. Nếu một đường truy vấn mới bỏ qua VectorDBConnector, bộ lọc không còn tác dụng. (AI đề xuất, SV đã đọc và giữ lại)
- Nhãn allowed_role sai lúc nạp tài liệu đồng nghĩa với sai quyền, và rất khó phát hiện sau đó. (AI đề xuất, SV đã đọc và giữ lại)
- Mô hình allowed_role phẳng theo vai trò chưa đủ nếu sau này cần quyền chi tiết hơn (theo khoa, theo bệnh nhân). (AI đề xuất, SV đã đọc và giữ lại)
- Pre-filter chỉ trả đủ k khi có ít nhất k tài liệu hợp lệ; nếu ít hơn, kết quả vẫn ít hơn k, nên cần ngưỡng tương đồng để không đưa tài liệu không liên quan vào prompt. (AI đề xuất, SV đã đọc và giữ lại)
- Cache theo vai trò cần cơ chế làm mới khi tài liệu hoặc quyền thay đổi. (AI đề xuất, SV đã đọc và giữ lại)
- Khi quyền của một tài liệu thay đổi, hệ thống phải quét và cập nhật lại metadata allowed_role trên toàn bộ các đoạn vector liên quan. (SV phân tích)

Việc cần làm tiếp theo:

- Kiểm thử bằng bộ truy vấn giả lập: tài khoản bệnh nhân không được nhận đoạn phác đồ chuyên môn.
- Chốt ngưỡng tương đồng bằng thực nghiệm, không đặt số ở giai đoạn thiết kế này.
