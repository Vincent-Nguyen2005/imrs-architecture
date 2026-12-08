# ADR-0004: Guardrails cho hệ đa tác nhân

## Status

Accepted (2026-12-08)

## Context

Tính năng "Trợ lý hành chính lâm sàng đa tác nhân" (CAAN, Lab 6) gồm OrchestratorAgent (LLM) điều phối SummaryAgent, DrugInteractionAgent, SchedulingAgent và DataAnalysisAgent với CodeExecutionTool; trạng thái chung lưu ở Redis `task:<id>`. Đánh giá ATAM rút gọn ([Lab 6](../lab6/LAB6_EVALUATION_REPORT.md), mục 3 và 4) tìm ra 10 điểm yếu (a đến j), nhóm thành 5 risk theme. Nghiêm trọng nhất:

- Vòng lặp chỉ dừng khi LLM nói "hoàn thành" (a, g).
- Đặt lịch không cần bác sĩ xác nhận, không idempotency (b).
- Nội dung RAG được chèn nguyên văn vào prompt (c).
- Mã sinh ra chạy trên app server bằng service account backend (d).
- Redis không namespacing, ACL, TTL (e); không audit log (f); dùng chung GPU với RAG (h); không kiểm tra quyền theo bệnh nhân (i).
- Lỗi của DrugInteractionAgent được trả cho LLM tự diễn giải, có thể thành "không có tương tác thuốc" (j).

Driver bị đe dọa: Lab 1 ASR-01 (TTFT ≤ 1,5 s p95), ASR-02 (100% chặn, 0 rò rỉ, audit log ≤ 1 s), LC-01 (PII), BC-03 (kiểm toán cho đợt đánh giá chuẩn quốc tế). ADR-0003 chỉ để lại biên TTFT 80 ms.

## Decision

Kiểm soát hành vi tác nhân bằng mã điều phối và hạ tầng, không dựa vào lời dặn trong prompt:

1. **ExecutionGovernor** bao quanh Orchestrator: `MAX_STEPS = 20`, token budget 20.000 / tác vụ, tổng timeout 120 s, retry tối đa 3 lần với backoff 1 s, 2 s, 4 s; trạng thái `COMPLETED`, `FAILED` (có lý do), `CANCELLED`. LLM chỉ đề xuất tool call; Governor kiểm tra allow-list và JSON schema trước khi thực thi.
2. **HITL** cho mọi hành động ghi (đặt lịch, sửa bệnh án), chờ xác nhận tối đa 10 phút; kèm **idempotency key** cho mỗi hành động ghi.
3. **Sandbox Docker** cho CodeExecutionTool: user không phải root, `--network none`, `--read-only`, `--memory=256m`, `--cpus=0.5`, `--pids-limit=64`, `--cap-drop=ALL`, `--security-opt no-new-privileges`, timeout 30 s phía host ([lab6/sandbox/](../lab6/sandbox/)).
4. **Least privilege và kiểm tra quyền theo bệnh nhân**: AccessPolicy kiểm tra bác sĩ phụ trách bệnh nhân trước vòng lặp; `patient_id` do Governor truyền, không do LLM chọn; mỗi tool có tài khoản riêng.
5. **State namespacing**: khóa `session:<sid>:patient:<pid>:task:<tid>`, Redis ACL, TTL 1 giờ.
6. **Audit log** mọi tool call qua AuditLogger (Lab 4) trong ≤ 1 s.
7. **Nội dung truy xuất là dữ liệu không tin cậy**: delimiting/spotlighting, tool allow-list theo ngữ cảnh, output validation.
8. **Kết quả công cụ có cấu trúc và fail-safe**: DrugInteractionAgent trả JSON theo schema; trạng thái `ERROR` được hiển thị nguyên văn "chưa kiểm tra được tương tác thuốc", không đưa cho LLM diễn giải.
9. **Ưu tiên GPU** cho chat RAG trong BatchScheduler (*Prioritize Events*), giới hạn số tác vụ agent đồng thời.

Các giá trị 20 bước, 20.000 token, 120 s, 10 phút, 1 giờ là quyết định thiết kế, chưa đo; được chọn để tác vụ điển hình (dưới 10 bước) có dư gấp đôi.

## Alternatives Considered

- **Chỉ tăng cường prompt** (dặn LLM dừng, không làm theo chỉ dẫn trong tài liệu): loại vì LLM không tất định và prompt injection ghi đè được lời dặn; không kiểm toán được (Lab 6, mục 6.4).
- **Bỏ hẳn CodeExecutionTool, chỉ dùng báo cáo xét nghiệm dựng sẵn**: an toàn nhất cho S2, nhưng mất tính năng phân tích linh hoạt mà bác sĩ cần. Giữ làm phương án dự phòng nếu sandbox không qua được kiểm thử bảo mật.
- **Sandbox bằng gVisor hoặc microVM (Firecracker)**: cách ly mạnh hơn container thường, nhưng cần thêm hạ tầng và kỹ năng vận hành, không vừa thời hạn 4 tháng (Lab 1, BC-02). Xem xét lại sau giai đoạn thí điểm.
- **Agent tự động hoàn toàn, không HITL**: loại vì đặt lịch hoặc sửa bệnh án là hành động khó đảo ngược, ảnh hưởng an toàn người bệnh.

## Consequences

Tích cực:

- Vòng lặp luôn dừng có kiểm soát; script [execution_governor.py](../lab6/governor/execution_governor.py) cho thấy 5 kịch bản đều kết thúc ở trạng thái xác định.
- Thiệt hại tối đa khi LLM bị chiếm quyền bị giới hạn bởi allow-list, sandbox và HITL, không bởi việc mô hình có nghe lời hay không.
- Đáp ứng yêu cầu kiểm toán của ASR-02 và BC-03.

Tiêu cực và rủi ro:

- **Alert fatigue**: bác sĩ phải xác nhận nhiều lần, có thể bấm xác nhận theo thói quen, làm HITL mất tác dụng. Cần đo tỷ lệ xác nhận dưới 2 giây.
- **Độ trễ tăng**: khởi động container mỗi lần chạy mã và các bước kiểm tra schema làm tác vụ chậm hơn; tác vụ agent còn bị hạ ưu tiên GPU.
- **Tác vụ hợp lệ có thể bị cắt** khi vượt 20 bước hoặc 20.000 token.
- **Thêm thành phần cần vận hành** (Governor, image sandbox, Redis ACL) trong khi thời hạn chỉ 4 tháng.
- Delimiting/spotlighting **giảm** chứ không loại bỏ được prompt injection; phải dựa vào allow-list và HITL làm lớp sau.

Việc cần làm tiếp:

- Chạy thử sandbox và ghi kết quả (Lab 6, mục 6.2).
- Xây bộ kiểm thử injection (PDF giả lập chứa chỉ dẫn độc hại) đưa vào golden set của Lab 7.
- Hiệu chỉnh `MAX_STEPS` và token budget theo số liệu thực tế từ telemetry (Lab 7, mục LLMOps).
