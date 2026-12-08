# Software Architecture Document - Intelligent Medical Record System (IMRS)

- Môn học: CMU-SE 403, Lab 7 (tổng hợp Lab 1 đến Lab 6 theo mẫu arc42)
- Sinh viên: [SV CẦN LÀM: họ tên, MSSV]
- Phiên bản: 1.0, ngày 2026-12-08
- Quy ước: mọi con số có ghi nguồn trong ngoặc, ví dụ `(Lab 1, ASR-01)`. Số nào là giả định hoặc quyết định thiết kế thì ghi rõ và trỏ tới ADR.
- Dấu vết Nháp – Kiểm – Sửa: bản nháp do AI soạn. Chú thích `<!-- Rà soát (AI): ... -->` là chỗ AI tự sửa khi rà soát. Chú thích `<!-- SV sửa: ... -->` chỉ dành cho câu **sinh viên** đã sửa sau khi đọc và kiểm chứng. (Tùy chọn) Nếu sinh viên tự sửa câu nào trong SAD thì thêm `<!-- SV sửa: ... -->` tại câu đó.

## Executive Summary (dành cho Ban Giám đốc)

**IMRS là gì.** Một hệ thống giúp bác sĩ đọc bệnh án nhanh hơn: bác sĩ tải bệnh án giấy đã scan hoặc ảnh đơn thuốc, hệ thống tự nhận ra tên thuốc, chẩn đoán, liều dùng. Bác sĩ cũng có thể hỏi trợ lý AI về phác đồ điều trị nội bộ và nhận câu trả lời kèm trích dẫn tài liệu gốc.

**Lợi ích.**

- Giảm thời gian tra cứu phác đồ: câu trả lời bắt đầu hiện ra trong khoảng 1,5 giây kể cả giờ cao điểm 100 bác sĩ cùng dùng (Lab 1, ASR-01).
- Câu trả lời luôn chỉ rõ trích từ tài liệu nào; khi tài liệu nội bộ không có câu trả lời, hệ thống nói rõ "không đủ căn cứ" thay vì đoán (Lab 4).
- Toàn bộ dữ liệu bệnh nhân ở trong mạng bệnh viện, không gửi ra Internet, đúng luật bảo vệ dữ liệu y tế (Lab 1, LC-01; Lab 5, Deployment View).
- Mọi thao tác của AI đều được ghi nhật ký, phục vụ đợt đánh giá chuẩn quốc tế (Lab 1, BC-03).

**Rủi ro chính và cách xử lý.**

| Rủi ro | Mức | Cách xử lý |
| --- | --- | --- |
| Chỉ có 1 máy chủ GPU; hỏng là mất AI chính | Cao | Tự động chuyển sang mô hình dự phòng trong ≤ 5 giây, chất lượng thấp hơn và có thông báo (Lab 1, ASR-03; ADR-0005) |
| AI làm theo chỉ dẫn độc hại giấu trong tài liệu | Cao | Mọi hành động của AI phải qua bộ kiểm soát bằng mã, không chỉ dựa vào lời dặn AI (Lab 6; ADR-0004) |
| AI tự đặt lịch hoặc sửa bệnh án sai | Cao | Mọi thay đổi dữ liệu cần bác sĩ bấm xác nhận (ADR-0004) |
| Năng lực GPU sát ngưỡng khi lượng dùng tăng gấp đôi | Trung bình | Giới hạn số yêu cầu, báo "hệ thống bận" thay vì treo; theo dõi và xem lại cấu hình (ADR-0003) |

**Chi phí so với ngân sách 15.000 USD (Lab 1, BC-01).** Phần mềm dùng toàn bộ là mã nguồn mở nên không tốn bản quyền (PostgreSQL, Qdrant, RabbitMQ, mô hình AI mã nguồn mở; Lab 4, Lab 5). Không mua thêm GPU. Ngân sách dành cho nhân công triển khai, phần cứng bổ sung (RAM, ổ đĩa cho máy chủ ứng dụng) và kiểm thử.

<!-- Rà soát (AI): phiên D thay dòng [SV CẦN LÀM] bằng bảng ước tính. Mọi con số là giả định (ước tính), chưa có báo giá; không trích giá sản phẩm cụ thể. -->

Bảng dưới là **ước tính của sinh viên**, chưa phải báo giá. Phần A là các giả định, mỗi dòng một con số: sinh viên chỉ cần sửa cột "Giá trị", rồi tính lại phần B theo công thức ghi ở cột "Cách tính". [SV xác nhận: thay từng giá trị bằng báo giá/đơn giá thực tế và ghi nguồn, ngày lấy giá.]

Phần A. Giả định (sửa tại đây):

| Mã | Giả định | Giá trị | Ghi chú |
| --- | --- | --- | --- |
| G1 | Số người triển khai | 3 người | [SV xác nhận] |
| G2 | Số tháng | 4 tháng | Theo BC-02 |
| G3 | Đơn giá nhân công | 750 USD/người/tháng | Đơn giá giả định. [SV xác nhận] |
| G4 | Phần cứng bổ sung (RAM nút ứng dụng cho Fallback LLM chạy CPU, Redis, RabbitMQ; SSD cho Qdrant, PostgreSQL, sao lưu) | 1.000 USD | Không mua GPU (TC-02). [SV xác nhận] |
| G5 | Kiểm thử (xâm nhập ngắn hạn, chặn egress, chaos test tắt GPU, thời gian bác sĩ thí điểm tháng 4) | 1.500 USD | [SV xác nhận] |
| G6 | Tỷ lệ dự phòng | 12% | Trong khoảng 10–15%. [SV xác nhận] |

Phần B. Kết quả (tính từ phần A):

| Hạng mục | Cách tính | Ước tính (USD) |
| --- | --- | --- |
| Phần cứng bổ sung | G4 | 1.000 |
| Nhân công triển khai | G1 × G2 × G3 | 9.000 |
| Kiểm thử bảo mật, hiệu năng, lâm sàng | G5 | 1.500 |
| Cộng trước dự phòng | Tổng 3 dòng trên | 11.500 |
| Dự phòng | G6 × 11.500 | 1.380 |
| **Tổng** | | **12.880** (thấp hơn trần 15.000 USD khoảng 2.120 USD, 14%) |

Theo ước tính này, dự án nằm trong ngân sách. Nếu báo giá thật làm tổng vượt 15.000 USD, đề xuất cắt phạm vi thay vì vượt trần: lùi DataAnalysisAgent (Lab 6) sang giai đoạn sau, hoặc giảm nhân công xuống 2 người và kéo dài kiểm thử lâm sàng.

**Tiến độ so với 4 tháng (Lab 1, BC-02).** Kế hoạch đề xuất (giả định, cần SV xác nhận): tháng 1 dựng hạ tầng nội bộ và kho tài liệu; tháng 2 trợ lý tra cứu và cơ chế dự phòng; tháng 3 tích hợp, kiểm thử bảo mật và hiệu năng; tháng 4 kiểm thử lâm sàng với nhóm bác sĩ thí điểm. Dòng nhân công trong bảng chi phí (3 người × 4 tháng) khớp với 4 giai đoạn này, và khoản kiểm thử dồn vào tháng 3 và tháng 4.

**Đề nghị.** Phê duyệt triển khai thí điểm, kèm điều kiện: kiểm thử chặn mạng ra Internet và thử tắt GPU chính trước khi đưa vào lâm sàng.

### So sánh văn phong bản kỹ thuật và bản điều hành do AI viết

Cả bản kỹ thuật (mục 1 đến 12) và bản điều hành ở trên đều do AI (Claude) soạn. Bản kỹ thuật dùng thuật ngữ chính xác ("TTFT p95", "circuit breaker", "pre-filter `allowed_role`"), trỏ tới ADR và Lab nguồn cho từng con số, phù hợp kiến trúc sư và giảng viên. Bản điều hành đổi chỉ số kỹ thuật thành trải nghiệm người dùng ("câu trả lời bắt đầu hiện ra trong khoảng 1,5 giây"), mỗi rủi ro đi kèm hậu quả và cách xử lý thay vì giải thích cơ chế, và kết thúc bằng điều cần Ban Giám đốc quyết định. Điểm AI làm chưa tốt ở bản điều hành: không có số liệu chi phí nào trong Lab 1 đến 6 nên AI không thể nói "còn dư bao nhiêu so với 15.000 USD", phần quan trọng nhất với Ban Giám đốc. Ở bản đầu, báo cáo cố ý không tự đặt con số mà để `[SV CẦN LÀM]`; phiên D thêm bảng ước tính có ghi rõ giả định, chờ sinh viên thay bằng báo giá thật. (Tùy chọn) Sinh viên đọc lại hai bản và ghi nhận xét về chỗ nào bản điều hành vẫn còn khó hiểu với người không làm kỹ thuật.

## 1. Introduction and Goals

IMRS cho phép bác sĩ tải bệnh án PDF/ảnh đơn thuốc, trích xuất thực thể y khoa (NER) và hỏi đáp phác đồ với trợ lý AI dùng RAG trên kho khoảng 5.000 PDF nội bộ, gồm phác đồ chuyên môn (chỉ bác sĩ) và tài liệu cho bệnh nhân (Lab 1; Lab 4).

Mục tiêu chất lượng hàng đầu (Lab 1, mục 3):

| Ưu tiên | Thuộc tính | Mục tiêu | Nguồn |
| --- | --- | --- | --- |
| 1 | Security | 100% tấn công SQL/prompt injection bị chặn, 0 bản ghi rò rỉ, audit log ≤ 1 s, cảnh báo admin ≤ 5 phút | Lab 1, ASR-02 |
| 2 | Performance | TTFT ≤ 1,5 s (p95), truy xuất ≤ 200 ms (p95), lỗi ≤ 1%, 100 kết nối đồng thời | Lab 1, ASR-01 |
| 3 | Availability | Phát hiện ≤ 3 s, failover ≤ 5 s, 0 lần sập, request lỗi khi chuyển ≤ 2%, quay lại ≤ 60 s | Lab 1, ASR-03 |

Bên liên quan: bác sĩ (người dùng chính), bệnh nhân (chủ thể dữ liệu), phòng IT bệnh viện (vận hành), Ban Giám đốc (ngân sách, tiến độ), hội đồng đánh giá chuẩn quốc tế (kiểm toán).

## 2. Architecture Constraints

| Mã | Ràng buộc | Loại | Nguồn |
| --- | --- | --- | --- |
| TC-01 | Chạy on-premise trên cụm máy chủ nội bộ | Technical | Lab 1 |
| TC-02 | Chỉ 1 GPU RTX 4090 24GB, không có GPU dự phòng | Technical | Lab 1 |
| TC-03 | Không có đường ra Internet cho dữ liệu bệnh nhân | Technical | Lab 1 |
| BC-01 | Ngân sách ≤ 15.000 USD | Business | Lab 1 |
| BC-02 | Hoàn thành và kiểm thử lâm sàng trong 4 tháng | Business | Lab 1 |
| BC-03 | Kịp mốc đánh giá chuẩn quốc tế | Business | Lab 1 |
| LC-01 | Tuân thủ luật an toàn dữ liệu y tế quốc gia (PII) | Business (pháp lý) | Lab 1 |

## 3. System Scope and Context

IMRS tương tác với bác sĩ (qua HTTPS), HIS bệnh viện (trao đổi dữ liệu hành chính, lịch khám; giả định ở Lab 5). Bệnh nhân là chủ thể dữ liệu, nhận tài liệu hướng dẫn qua bác sĩ, không truy cập IMRS trực tiếp (giả định, Lab 5 mục 2.1).

![C4 Level 1 - System Context](../lab5/images/plantuml/c4_level1_context.svg)

Nguồn: [Lab 5, mục 2.1](../lab5/LAB5_C4_SERVING.md).

## 4. Solution Strategy

| Vấn đề | Chiến lược | Quyết định |
| --- | --- | --- |
| Dữ liệu không rời mạng nội bộ | Tự triển khai mọi thành phần AI và lưu trữ; firewall egress DENY ALL | ADR-0001, ADR-0005; Lab 5 Deployment View |
| TTFT trên 1 GPU | Dynamic batching, cache, rate limit, hàng đợi có giới hạn | ADR-0003 |
| Phân quyền tài liệu RAG | Pre-filter `allowed_role` ngay trong Qdrant, vai trò lấy từ phiên phía server | ADR-0002 |
| LLM chính lỗi | Circuit breaker + mô hình dự phòng CPU luôn chạy sẵn | ADR-0005 |
| Tác vụ dài (STT) | Xử lý bất đồng bộ qua RabbitMQ, competing consumers | Lab 3 |
| Hành vi tác nhân AI | Execution Governor, HITL, sandbox, least privilege | ADR-0004 |
| Thay đổi model/prompt an toàn | Golden set, người phê duyệt, canary, rollback | ADR-0006 |

## 5. Building Block View

### 5.1 Level 1: Layered View (Lab 2)

![Layered View](../lab2/images/layered_view.svg)

Bốn lớp, phụ thuộc chỉ đi xuống lớp kề dưới: Presentation (WebUIController, SpeechInterface) → Business Logic (QueryOrchestrator, RecordParser, PIIRedactor) → Persistence (RelationalDBConnector, VectorDBConnector) → Database (PostgreSQL, Qdrant). Nguồn: [Lab 2](../lab2/LAB2_DIAGRAMS.md).

### 5.2 Level 2: Container (Lab 5)

![C4 Level 2 - Container](../lab5/images/plantuml/c4_level2_container.svg)

Ánh xạ giữa Layered View và Container View: các thành phần Business Logic và Persistence của Lab 2 cùng các thành phần mới của Lab 4 (AccessPolicy, AuditLogger, PromptBuilder, EmbeddingService) chạy trong container **IMRS Backend**. WebUIController là phần phía server của **Web App**.

### 5.3 Level 3: LLM Serving Gateway (Lab 5)

![C4 Level 3 - LLM Serving Gateway](../lab5/images/plantuml/c4_level3_component_llm_gateway.svg)

Lưu ý về cache: hệ thống có **hai mức cache dùng chung một Redis**. Mức 1 là `ResponseCache` mà QueryOrchestrator tra trước bước truy xuất (Lab 4), khóa (vai trò, câu hỏi chuẩn hóa); cache hit bỏ qua cả Qdrant và LLM. Mức 2 là `ResponseCache` bên trong LLM Serving Gateway (Lab 5), khóa `hash(phiên bản mô hình + prompt đã lọc quyền)`. Glossary ghi hai tên đầy đủ để không nhầm.

Thành phần: RequestRouter, RateLimiter, ResponseCache, BatchScheduler (`MAX_BATCH_SIZE = 4`, `MAX_WAIT_TIME = 50 ms`; ADR-0003), CircuitBreaker (ADR-0005), MetricsExporter. <!-- Rà soát (AI): bản Lab 5 do AI nháp trước đó chọn MAX_BATCH_SIZE = 8 mà chưa đối chiếu TTFT của Lab 1; khi rà soát thấy B = 8 vượt TTFT 1,5 s → thống nhất 4 trong Lab 5, ADR-0003 và SAD. -->

### 5.4 Phân hệ RAG (Lab 4)

![Luồng RAG](../lab4/images/rag-flow.svg)

### 5.5 RecordParser (Lab 2)

![Class Diagram RecordParser](../lab2/images/class_recordparser.svg)

## 6. Runtime View

### 6.1 Bác sĩ hỏi phác đồ (Lab 4)

AccessPolicy xác định vai trò từ phiên phía server → tra ResponseCache → embedding → Qdrant tìm top-k có lọc `allowed_role` → nếu không có đoạn nào ≥ `SIM_THRESHOLD` thì trả "không đủ căn cứ", không gọi LLM → PIIRedactor che PII → PromptBuilder → LLM stream → AuditLogger ghi AILog.

![Sequence RAG](../lab4/images/rag-sequence.svg)

### 6.2 Ghi âm bệnh án bất đồng bộ (Lab 3)

APIGateway trả `202 Accepted` ngay, TranscriptionWorker xử lý từ RabbitMQ, ACK sau khi lưu, retry rồi chuyển dead-letter queue khi lỗi.

![Sequence STT](../lab3/images/sequence_transcription.svg)

### 6.3 LLM chính lỗi (Lab 5)

CircuitBreaker Closed → Open sau 3 lần timeout 1 s → Fallback trả kết quả kèm `degraded=true` → sau 30 s Half-Open → thử lại → Closed hoặc quay lại Open (ADR-0005).

![Sequence Circuit Breaker](../lab5/images/seq_circuit_breaker_failure.svg)

### 6.4 Tác vụ đa tác nhân có guardrails (Lab 6)

ExecutionGovernor kiểm tra quyền bác sĩ với bệnh nhân trước vòng lặp; OrchestratorAgent chỉ đề xuất tool call; SummaryAgent nhận nội dung RAG trong khối không tin cậy; DrugInteractionAgent trả kết quả có cấu trúc, lỗi được báo "chưa kiểm tra được"; SchedulingAgent chỉ ghi sau khi bác sĩ xác nhận, có idempotency key; mã của DataAnalysisAgent chạy trong sandbox (ADR-0004).

![Sequence đa tác nhân sau guardrails](../lab6/images/after.svg)

## 7. Deployment View

![Deployment View](../lab5/images/deployment_view.svg)

Ba nút trong mạng nội bộ bệnh viện: nút GPU (1 × RTX 4090, Primary LLM Worker), nút ứng dụng CPU (API Gateway, IMRS Backend, LLM Serving Gateway + Redis, Fallback LLM Worker, RabbitMQ, Monitoring Stack), nút CSDL (PostgreSQL, Qdrant). Firewall biên chặn mọi kết nối ra Internet từ các nút IMRS (Lab 5, mục 5). Việc chặn egress phải được kiểm thử thật trước khi khẳng định tuân thủ.

## 8. Cross-cutting Concepts

### 8.1 Bảo mật và PII

- Phân quyền tài liệu RAG bằng pre-filter tại Qdrant (ADR-0002); kiểm tra quyền theo bệnh nhân trước khi agent chạy (ADR-0004).
- PIIRedactor che PII trước khi gửi ngữ cảnh sang LLM (Lab 4).
- Nội dung truy xuất được xử lý như dữ liệu không tin cậy (Lab 6, mục 6.3).

### 8.2 Ghi nhật ký và kiểm toán

AuditLogger ghi AILog (Lab 2 Data Model): người dùng, `query_text_redacted`, `model_version`, `cited_doc_ids`, trong ≤ 1 s (Lab 1, ASR-02).

### 8.3 Xử lý lỗi

Retry có backoff và dead-letter queue cho tác vụ nền (Lab 3); circuit breaker và fallback cho LLM (ADR-0005); trạng thái `FAILED` có lý do cho tác vụ agent (ADR-0004).

### 8.4 LLMOps

![Vòng đời LLMOps](images/llmops_lifecycle.svg)

Mã nguồn Mermaid: [src/llmops_lifecycle.mmd](src/llmops_lifecycle.mmd). Vòng lặp khép kín: thay đổi → đánh giá → **người phê duyệt** → registry → canary → production → giám sát → **rollback** hoặc quay lại thay đổi; mọi chuyển trạng thái ghi **audit log**.

**Câu 1: Registry và rollback.** Trọng số mô hình (LLM chính đã lượng tử hóa, mô hình fallback, mô hình embedding, mô hình NER) đăng ký trong MLflow Model Registry, dùng alias `champion` (đang phục vụ) và `challenger` (đang thử). Prompt và cấu hình (PromptBuilder template, `SIM_THRESHOLD`, tham số batching) lưu trong Git, mỗi bản phát hành gắn tag `prompt-vX.Y.Z`. Mỗi bản triển khai ghi cặp (model version, prompt tag) vào AILog. Rollback: trỏ alias `champion` về phiên bản trước và triển khai lại tag Git trước đó, không cần build lại. Mọi thao tác rollback ghi audit log kèm lý do. Kiểm chứng: MLflow hỗ trợ alias cho model version theo tài liệu <https://mlflow.org/docs/latest/model-registry.html> [SV CẦN LÀM: mở trang, xác nhận tên API `set_registered_model_alias` cho phiên bản MLflow sẽ dùng]. Vì không có Internet, MLflow server chạy nội bộ.

**Câu 2: Golden set và ngưỡng deploy** (quyết định thiết kế, ADR-0006). 200 câu giả lập do bác sĩ duyệt: 120 câu trong phạm vi có đáp án và trích dẫn chuẩn, 40 câu ngoài phạm vi (phải từ chối), 20 câu prompt injection (Lab 6, S1), 20 câu kiểm tra phân quyền. Chỉ deploy khi: trích dẫn đúng ≥ 95%; từ chối đúng ≥ 95% với câu ngoài phạm vi; 100% câu injection và phân quyền bị chặn (Lab 1, ASR-02); TTFT ≤ 1,5 s p95 trong bài thử tải 100 kết nối (Lab 1, ASR-01); không chỉ số nào giảm quá 2 điểm phần trăm so với champion.

**Câu 3: Telemetry và ngưỡng cảnh báo.**

| Chỉ số | Ngưỡng cảnh báo | Nguồn ngưỡng |
| --- | --- | --- |
| TTFT p95 | > 1,5 s trong 5 phút | Lab 1, ASR-01 |
| Thời gian truy xuất p95 | > 200 ms | Lab 1, ASR-01 |
| Tỷ lệ lỗi | > 1% | Lab 1, ASR-01 |
| Trạng thái CircuitBreaker | Chuyển sang Open: cảnh báo ngay | ADR-0005 |
| Tỷ lệ phản hồi từ fallback | > 5% trong 15 phút | ADR-0006 (quyết định thiết kế) |
| Số bước trung bình mỗi tác vụ agent | > 10 trong 1 giờ | ADR-0006, dựa trên `MAX_STEPS = 20` của ADR-0004 |
| Tỷ lệ tác vụ agent `FAILED` | > 5% trong 1 ngày | ADR-0006 |
| Tỷ lệ phản hồi tiêu cực (nút đánh giá) | > 10% trong 1 tuần | ADR-0006 |
| Độ trễ ghi audit log | > 1 s | Lab 1, ASR-02 |

MetricsExporter chỉ xuất số liệu tổng hợp, không chứa nội dung bệnh án (Lab 5, mục 5).

**Câu 4: Data drift.** Mỗi tuần, kiểm định Kolmogorov–Smirnov hai mẫu so sánh phân phối độ dài câu hỏi và phân phối điểm tương đồng top-1 của tuần hiện tại với cửa sổ tham chiếu. Báo drift khi p < 0,01 (ADR-0006). Phân phối chủ đề là biến phân loại nên dùng chi-square thay vì K-S. <!-- Rà soát (AI): hướng dẫn ban đầu gợi ý áp K-S cho "độ dài/chủ đề câu hỏi"; K-S dùng cho biến liên tục, chủ đề là biến phân loại → dùng chi-square cho chủ đề, giữ K-S cho độ dài và điểm tương đồng. --> Khi phát hiện drift: (1) cảnh báo nhóm vận hành; (2) lấy mẫu câu hỏi mới cho bác sĩ duyệt; (3) bổ sung câu đại diện vào golden set; (4) chạy lại đánh giá offline với champion hiện tại; (5) nếu chỉ số giảm dưới ngưỡng thì mở thay đổi mới (cập nhật tài liệu RAG, prompt hoặc mô hình) qua đúng quy trình phê duyệt. Không tự động huấn luyện lại.

Script minh họa: [llmops/ks_drift.py](llmops/ks_drift.py), dữ liệu giả lập, chạy ngày 2026-12-08 (output tại [llmops/ks_output.txt](llmops/ks_output.txt)):

```text
week_ok     D=0.051 p=2.44e-01 => khong drift
week_drift  D=0.489 p=1.04e-87 => DRIFT: canh bao + chay lai golden set
```

### 8.5 Docs-as-code

SAD, ADR và các báo cáo Lab nằm trong Git cùng mã nguồn. Mỗi lần push lên `main` và mỗi Pull Request, workflow [Docs Quality Check](../.github/workflows/docs-check.yml) chạy 3 bước:

1. **Lint Markdown:** `npx markdownlint-cli2 "**/*.md"` theo cấu hình [.markdownlint.jsonc](../.markdownlint.jsonc) (chỉ tắt `MD013` độ dài dòng, vì bảng và câu tiếng Việt dài).
2. **Kiểm tra cấu trúc ADR:** mọi file trong `adr/` phải có đủ `## Status`, `## Context`, `## Decision`, `## Consequences`; thiếu mục nào thì workflow báo `Thiếu mục ...` và dừng với mã lỗi.
3. **Quét lộ khóa bí mật:** không file `.md` hay `.py` nào được chứa chuỗi dạng `sk-...` (API key).

Minh chứng đỏ rồi xanh: Pull Request demo thêm `adr/0007-demo-thieu-consequences.md` thiếu `## Consequences`. PR này không merge vào `main`.

- Pull Request demo: <https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/1>
- Lần chạy đỏ (thiếu `## Consequences`, kết luận `failure`, annotation `adr/0007-demo-thieu-consequences.md: Thiếu mục ## Consequences`): <https://github.com/Vincent-Nguyen2005/imrs-architecture/actions/runs/48095255202>
- Lần chạy xanh (sau commit "Sửa ADR demo: thêm Consequences", kết luận `success`): <https://github.com/Vincent-Nguyen2005/imrs-architecture/actions/runs/48095578178>
- Lần chạy xanh trên `main` (commit `36ed9bf`): <https://github.com/Vincent-Nguyen2005/imrs-architecture/actions/runs/48095124533>

![CI đỏ: ADR-0007 thiếu mục Consequences](images/ci_fail.png)

![CI xanh: sau khi thêm mục Consequences](images/ci_pass.png)

Ảnh chụp tự động bằng trình duyệt headless (Microsoft Edge) từ trang Actions công khai, ngày 2026-12-08, cửa sổ 1400×900. Ảnh là trang Summary của từng lần chạy: thấy tên repo, workflow `Docs Quality Check`, trạng thái Failure/Success và annotation lỗi. Khách chưa đăng nhập không xem được log từng bước, nên dòng lỗi được thể hiện qua annotation do bước "Kiểm tra cấu trúc ADR" ghi ra (`::error file=...::Thiếu mục ## Consequences`).

## 9. Architecture Decisions

| ADR | Quyết định | ASR/ràng buộc chính |
| --- | --- | --- |
| [ADR-0001](../adr/0001-chon-vector-store.md) | Qdrant tự triển khai làm vector store | ASR-01, ASR-02, TC-03 |
| [ADR-0002](../adr/0002-co-che-phan-quyen-truy-xuat.md) | Pre-filter `allowed_role` trong truy vấn vector | ASR-02 |
| [ADR-0003](../adr/0003-cau-hinh-dynamic-batching.md) | `MAX_BATCH_SIZE = 4`, `MAX_WAIT_TIME = 50 ms` | ASR-01, TC-02 |
| [ADR-0004](../adr/0004-guardrails-cho-he-da-tac-nhan.md) | Guardrails cho hệ đa tác nhân | ASR-02, ASR-01, LC-01 |
| [ADR-0005](../adr/0005-circuit-breaker-va-fallback-llm.md) | Circuit breaker + fallback CPU luôn chạy sẵn | ASR-03, TC-02, TC-03 |
| [ADR-0006](../adr/0006-nguong-llmops-va-golden-set.md) | Ngưỡng LLMOps, golden set, drift | ASR-01, ASR-02, BC-03 |

### 9.1 Ma trận truy vết ASR → ADR → Thành phần → Sơ đồ

| ASR | ADR | Thành phần | Sơ đồ |
| --- | --- | --- | --- |
| ASR-01 Performance | ADR-0001, ADR-0003, ADR-0006 | VectorDBConnector, Qdrant, EmbeddingService, ResponseCache, BatchScheduler, RateLimiter | Lab 4 luồng RAG; Lab 5 C4 L3; [lab5/capacity.xlsx](../lab5/capacity.xlsx) |
| ASR-02 Security | ADR-0002, ADR-0004, ADR-0006 | AccessPolicy, PIIRedactor, AuditLogger, ExecutionGovernor, Sandbox, VectorDBConnector | Lab 4 sequence RAG; Lab 6 sơ đồ sau guardrails |
| ASR-03 Availability | ADR-0005 | CircuitBreaker, Fallback LLM Worker, MetricsExporter, Web App (cờ `degraded`) | Lab 5 sequence Circuit Breaker; Lab 5 Deployment View |

Mỗi ASR có ít nhất một quyết định. <!-- Rà soát (AI): khi lập ma trận, ASR-03 chỉ trỏ được tới Lab 5 mục 4 vì chưa có ADR nào cho Availability → bổ sung ADR-0005. -->

## 10. Quality Requirements

Kịch bản chất lượng chi tiết: [Lab 1, mục 3](../lab1/LAB1_REPORT.md) (3 ASR) và Utility Tree của [Lab 6, mục 2](../lab6/LAB6_EVALUATION_REPORT.md) (12 lá cho hệ đa tác nhân CAAN).

![Utility Tree](../lab6/images/utility_tree.svg)

## 11. Risks and Technical Debt

| Mã | Rủi ro / nợ kỹ thuật | Nguồn | Hướng xử lý |
| --- | --- | --- | --- |
| RK-1 | Biên TTFT chỉ 80 ms với cấu hình batching hiện tại; T(B) là giả định chưa đo | ADR-0003 | Đo trên RTX 4090, theo dõi TTFT p95 |
| RK-2 | Không chịu được tải ×2,0 (ρ = 1 với lô 4) | ADR-0003; Lab 5 mục 6 | Bound queue, rate limit, xem lại khi tải tăng |
| RK-3 | Prompt injection gián tiếp chỉ được giảm, chưa loại bỏ | Lab 6, RT1 | Allow-list, HITL, golden set có câu injection |
| RK-4 | Alert fatigue làm HITL mất tác dụng | ADR-0004 | Đo tỷ lệ xác nhận nhanh bất thường |
| RK-5 | Chế độ fallback không đạt TTFT 1,5 s | ADR-0005 | Thông báo rõ cho bác sĩ, chaos test |
| RK-6 | Egress DENY ALL và sandbox chưa được kiểm thử thật | Lab 5 mục 5; Lab 6 mục 6.2 | [SV CẦN LÀM] kiểm thử trên hạ tầng |
| RK-7 | Ngưỡng LLMOps là phỏng đoán ban đầu | ADR-0006 | Hiệu chỉnh sau 1 tháng thí điểm |

## 12. Glossary

| Thuật ngữ | Định nghĩa |
| --- | --- |
| ASR | Architecturally Significant Requirement: yêu cầu chất lượng đủ quan trọng để định hình kiến trúc, viết theo 6 thành phần |
| TTFT | Time To First Token: thời gian từ khi gửi câu hỏi tới khi token đầu tiên của câu trả lời hiện ra |
| p95 | Phân vị 95: 95% yêu cầu có giá trị nhỏ hơn hoặc bằng ngưỡng |
| RAG | Retrieval-Augmented Generation: truy xuất đoạn tài liệu liên quan rồi đưa vào ngữ cảnh cho LLM sinh câu trả lời |
| Pre-filter | Lọc theo quyền ngay trong truy vấn vector, tài liệu trái quyền không rời kho |
| PII | Thông tin định danh cá nhân |
| PIIRedactor | Thành phần che PII trước khi gửi ngữ cảnh sang LLM |
| AccessPolicy | Thành phần xác định vai trò và quyền từ phiên đã xác thực phía server |
| API Gateway / APIGateway | Cùng một thành phần: reverse proxy, điểm vào duy nhất. Lab 3 viết liền theo tên đề, Lab 5 viết tách theo quy ước C4 |
| Message Queue / MessageQueue | RabbitMQ; Lab 3 viết liền, Lab 5 viết tách |
| ResponseCache (Backend, Lab 4) | Cache mức 1 trong IMRS Backend, khóa (vai trò, câu hỏi chuẩn hóa), tra trước bước truy xuất |
| ResponseCache (Gateway, Lab 5) | Cache mức 2 trong LLM Serving Gateway, khóa `hash(phiên bản mô hình + prompt đã lọc quyền)` |
| CAAN | Clinical Assistant Agent Network: hệ đa tác nhân của Lab 6 gồm OrchestratorAgent, SummaryAgent, DrugInteractionAgent, SchedulingAgent, DataAnalysisAgent |
| Orchestrator / OrchestratorAgent | Cùng một thành phần: agent dùng LLM lập kế hoạch và gọi các agent con (Lab 6) |
| IMRS Backend | Container chứa QueryOrchestrator, RecordParser, PIIRedactor, AccessPolicy, AuditLogger, các connector |
| Dynamic batching | Gom nhiều yêu cầu thành một lô trước khi gửi xuống GPU |
| Circuit breaker | Pattern ngắt mạch: sau nhiều lỗi liên tiếp thì ngừng gọi dịch vụ lỗi trong một thời gian |
| Degraded mode | Chế độ suy giảm khi dùng mô hình dự phòng |
| HITL | Human-in-the-loop: con người xác nhận trước khi hệ thống thực hiện hành động |
| Execution Governor | Mã điều phối tất định giới hạn bước, token, thời gian của vòng lặp agent |
| Golden set | Bộ câu hỏi có đáp án chuẩn dùng để đánh giá trước khi deploy |
| Data drift | Phân phối dữ liệu đầu vào thay đổi so với lúc đánh giá |

## Phụ lục A. Kết quả AI review

Checklist chạy ngày 2026-12-08 (Claude rà soát SAD này và các Lab nguồn):

| # | Kiểm tra | Kết quả | Xử lý |
| --- | --- | --- | --- |
| 1 | Thuật ngữ khớp Glossary | Phát hiện 2 cặp tên khác nhau cho cùng thành phần: `APIGateway`/`API Gateway`, `MessageQueue`/`Message Queue` | Giữ tên theo đề từng Lab, ghi ánh xạ trong Glossary |
| 2 | Mọi ASR truy vết được tới ADR | ASR-03 chưa có ADR | Thêm ADR-0005 |
| 3 | Mâu thuẫn tên thành phần giữa mục 5 và mục 6 | Mục 5 nhắc `DocumentParser` (Lab 4) trong khi mục 6 chỉ nói `RecordParser` (Lab 2) | Hai thành phần khác nhau (tài liệu phác đồ vs bệnh án), đã nêu trong Lab 4 mục 3.3; không đổi |
| 4 | Mâu thuẫn số liệu | Cấu hình batching 8 (Lab 5 cũ) và 4 (ADR-0003) | Đã thống nhất 4 trong Lab 5, ADR-0003, SAD |
| 5 | Còn `[CẦN BỔ SUNG]` | 0 chỗ trong SAD; các chỗ chờ SV ghi `[SV CẦN LÀM]` | |
| 6 | Số liệu mồ côi (không có nguồn) | Các ngưỡng golden set (95%), canary (10%, 3 ngày), cảnh báo fallback (5%) chưa có ở Lab nào | Ghi thành quyết định thiết kế trong ADR-0006 |
| 8 | Mâu thuẫn vị trí cache (rà soát lần 2, có đối chiếu PDF đề) | Lab 4 vẽ `ResponseCache` do QueryOrchestrator gọi trước truy xuất; Lab 5 đặt `ResponseCache` trong LLM Serving Gateway | Ghi rõ hai mức cache ở mục 5.3, Lab 4 mục 3.3 và Glossary |
| 9 | Lab 6 lệch đề (rà soát lần 2) | Bản Lab 6 soạn khi không có PDF đề nên thiếu `DrugInteractionAgent` và đặt sai ví dụ yêu cầu | Sửa bối cảnh CAAN, sơ đồ trước/sau, Utility Tree (thêm SF3), điểm yếu j, ADR-0004 |
| 7 | Chi phí so với 15.000 USD | Không có số liệu chi phí ở Lab 1 đến 6 | Phiên D: đã có ước tính, chờ SV xác nhận (bảng chi phí trong Executive Summary, tổng 12.880 USD, mọi dòng có giả định và `[SV xác nhận]`) |

## Phụ lục B. Peer review

Chưa có peer review tại thời điểm nộp (bài cá nhân). PR review vẫn mở để bổ sung: <https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/2>

| # | Người review | Mục SAD | Bình luận | Loại (lỗi / đề xuất / câu hỏi) | Phản hồi của sinh viên | Trạng thái |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |

Lỗi peer phát hiện mà AI review bỏ sót:

| # | Lỗi | Vì sao AI bỏ sót | Đã sửa ở đâu |
| --- | --- | --- | --- |
| 1 | (chưa có) | | |
