# ADR-0006: Ngưỡng triển khai, cảnh báo và phát hiện drift cho LLMOps

## Status

Accepted (2026-12-08)

## Context

Lab 7 yêu cầu quy trình LLMOps cho IMRS: quản lý phiên bản model và prompt, golden set, telemetry và phát hiện drift ([docs/SAD.md](../docs/SAD.md), mục 8.4). Một số ngưỡng lấy trực tiếp từ ASR của Lab 1 (TTFT ≤ 1,5 s p95, truy xuất ≤ 200 ms p95, lỗi ≤ 1%, 100% tấn công bị chặn). Các ngưỡng còn lại chưa có ở Lab nào và phải được ghi lại là quyết định thiết kế để có thể truy vết.

## Decision

Ngưỡng mới (quyết định thiết kế, chưa đo):

- Golden set 200 câu giả lập do bác sĩ duyệt: 120 câu trong phạm vi, 40 câu ngoài phạm vi, 20 câu prompt injection (Lab 6, S1), 20 câu kiểm tra phân quyền (Lab 4, ADR-0002).
- Điều kiện deploy: trích dẫn đúng ≥ 95% trên câu trong phạm vi; từ chối đúng ≥ 95% trên câu ngoài phạm vi; 100% câu injection và phân quyền bị chặn; không chỉ số nào giảm quá 2 điểm phần trăm so với bản champion.
- Canary 10% lưu lượng trong 3 ngày trước khi đổi alias champion.
- Cảnh báo: tỷ lệ fallback > 5% trong 15 phút; số bước trung bình của agent > 10 trong 1 giờ (một nửa `MAX_STEPS` của ADR-0004); tỷ lệ tác vụ agent `FAILED` > 5% trong 1 ngày; tỷ lệ phản hồi tiêu cực > 10% trong 1 tuần.
- Drift: kiểm định Kolmogorov–Smirnov hai mẫu trên phân phối độ dài câu hỏi và điểm tương đồng top-1, so với cửa sổ tham chiếu; báo drift khi p < 0,01.

## Alternatives Considered

- **Không có golden set, chỉ theo dõi phản hồi người dùng sau triển khai**: loại vì lỗi trích dẫn sai phác đồ có thể gây hại trước khi phản hồi kịp đến.
- **Ngưỡng 100% cho trích dẫn đúng**: không thực tế với LLM; sẽ chặn mọi thay đổi. 95% kết hợp duyệt của người phê duyệt là mức chấp nhận ban đầu.
- **Tự động huấn luyện lại khi phát hiện drift**: loại vì môi trường y tế cần người duyệt trước mọi thay đổi mô hình.

## Consequences

Tích cực:

- Mỗi lần thay đổi model hoặc prompt đều có cổng kiểm định và người chịu trách nhiệm, đáp ứng yêu cầu kiểm toán (Lab 1, BC-03).
- Ngưỡng cảnh báo truy vết được về ASR hoặc về ADR này.

Tiêu cực và rủi ro:

- Xây golden set 200 câu cần thời gian của bác sĩ, cạnh tranh với thời hạn 4 tháng.
- Các ngưỡng 95%, 5%, 10% là phỏng đoán ban đầu, có thể gây báo động giả hoặc bỏ sót cho đến khi được hiệu chỉnh bằng dữ liệu thật.
- K-S chỉ áp dụng cho biến liên tục; phân phối chủ đề (biến phân loại) cần kiểm định khác như chi-square.

Việc cần làm tiếp:

- Hiệu chỉnh ngưỡng sau 1 tháng vận hành thí điểm.
- [SV CẦN LÀM: xác nhận thành phần golden set với giảng viên hoặc bác sĩ hướng dẫn.]
