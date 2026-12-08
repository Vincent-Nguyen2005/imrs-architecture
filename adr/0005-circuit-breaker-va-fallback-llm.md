# ADR-0005: Circuit Breaker và mô hình dự phòng cho LLM Serving Gateway

## Status

Accepted (2026-12-08)

## Context

Chỉ có 1 GPU RTX 4090, không có GPU dự phòng (Lab 1, TC-02). Dữ liệu không được ra Internet (Lab 1, TC-03, LC-01), nên không thể chuyển sang LLM API đám mây khi mô hình chính lỗi. ASR-03 (Lab 1) yêu cầu: phát hiện lỗi ≤ 3 s, chuyển sang backup ≤ 5 s, 0 lần sập ứng dụng chính, request lỗi trong cửa sổ chuyển ≤ 2%, 100% phản hồi từ backup có thông báo suy giảm, quay lại mô hình chính ≤ 60 s sau khi phục hồi.

Lab 5 (mục 1, mục 4) đã chọn tactic *Exception Detection*, *Retry*, *Degradation* và mô hình hóa CircuitBreaker 3 trạng thái. Quyết định này trước đây chỉ nằm trong báo cáo Lab 5, chưa có ADR, nên ma trận truy vết của Lab 7 thiếu quyết định cho ASR-03.

## Decision

- `CircuitBreaker` trong LLM Serving Gateway với 3 trạng thái Closed / Open / Half-Open.
- `TIMEOUT` = 1 s mỗi lời gọi LLM chính, `FAILURE_THRESHOLD` = 3 lỗi liên tiếp (phát hiện ≤ 3 s), `MAX_RETRY` = 1 với backoff 100 ms, `OPEN_TIMEOUT` = 30 s.
- `Fallback LLM Worker` là mô hình nhỏ hơn chạy trên CPU của nút ứng dụng, **luôn chạy sẵn** để chuyển đổi không phụ thuộc thời gian nạp mô hình.
- Mọi phản hồi từ fallback mang cờ `degraded=true`; Web App hiển thị "Đang dùng mô hình dự phòng, chất lượng có thể thấp hơn".

Các giá trị trên là quyết định thiết kế suy ra từ ASR-03 (bảng ở Lab 5, mục 4).

## Alternatives Considered

- **LLM API đám mây làm dự phòng**: loại vì vi phạm TC-03 và LC-01 (dữ liệu bệnh án rời mạng bệnh viện).
- **GPU thứ hai chạy bản sao mô hình chính (active/passive redundancy)**: chất lượng không giảm khi lỗi, nhưng vượt ngân sách 15.000 USD (BC-01) theo giả định nhóm [SV CẦN LÀM: kiểm tra báo giá GPU tại thời điểm nộp].
- **Chỉ retry, không fallback**: không đạt ASR-03 khi GPU hỏng kéo dài; ứng dụng không phục vụ được câu hỏi nào.
- **Khởi động fallback khi cần (cold standby)**: tiết kiệm RAM nhưng thời gian nạp mô hình trên CPU có thể vượt 5 s; loại.

## Consequences

Tích cực:

- Ứng dụng tiếp tục phục vụ khi GPU lỗi, dữ liệu vẫn ở trong mạng nội bộ.
- Fail fast ở trạng thái Open, không để yêu cầu xếp hàng chờ mô hình chính đã chết.

Tiêu cực và rủi ro:

- Chất lượng câu trả lời của mô hình nhỏ trên CPU thấp hơn và chậm hơn; TTFT ở chế độ suy giảm **không** đạt 1,5 s và không thuộc phạm vi ASR-01. Bác sĩ phải được thông báo rõ.
- Fallback luôn chạy sẵn chiếm RAM và CPU của nút ứng dụng, cạnh tranh với Backend và sandbox (Lab 6).
- `TIMEOUT` = 1 s chỉ dư 0,4 s so với T(4) = 0,6 s (giả định đề Lab 5); nếu thời gian lô thực tế dài hơn, breaker có thể mở nhầm.
- Lỗi xảy ra giữa lúc đang stream token chưa được xử lý (Lab 5, mục 4).

Việc cần làm tiếp:

- Chaos test: tắt tiến trình Primary LLM Worker khi đang có tải giả lập, đo thời gian phát hiện, chuyển đổi và tỷ lệ request lỗi so với ASR-03.
- Chọn và đánh giá mô hình fallback cụ thể trên golden set (ADR-0006).
