# LAB 5 – AI-Assisted Architecture Diagramming: Mô hình C4 và chiến thuật phục vụ mô hình LLM

- Sinh viên: Nguyễn Văn Huy – MSSV 1030
- Hệ thống: Intelligent Medical Record System (IMRS) – phân hệ **LLM Serving Gateway**
- Môn học: CMU-SE 403 – Kiến trúc và Thiết kế Phần mềm (tích hợp AI/ML)
- Công cụ AI dùng trong bài: Claude (xem `../AI_LOG.md`)
- Ngày soạn: 2026-11-07

> **Minh bạch (nguyên tắc bắt buộc của Lab 4–7):** toàn bộ bản nháp trong tài liệu này do AI sinh ra, sau đó được kiểm tra bằng công cụ (kiểm tra alias, render Mermaid, tính lại công thức, mô phỏng). Những chỗ **chưa kiểm chứng được** hoặc **là giả định** được đánh dấu `[GIẢ ĐỊNH]` hoặc `[CẦN BỔ SUNG]` và gom ở Mục 8. Người nộp bài phải tự đọc, đối chiếu giáo trình và ghi lại chỉnh sửa của mình vào `AI_LOG.md`.

## Mục lục

1. Ánh xạ chiến thuật (Tactics Mapping)
2. Bộ sơ đồ C4 (Level 1–3)
3. Bảng rà soát sơ đồ do AI sinh
4. Sequence Diagram kịch bản lỗi (Circuit Breaker)
5. Deployment View và ràng buộc PII
6. Ước lượng năng lực và phân tích đánh đổi (tóm tắt)
7. ADR và Nhật ký AI
8. Giả định, hạn chế và việc cần xác nhận
9. Đối chiếu tiêu chí chấm điểm

---

## 1. Ánh xạ chiến thuật (Tactics Mapping)

**ASR đầu vào** (từ Lab 1): **ASR-1 Performance** – bác sĩ gửi câu hỏi lúc cao điểm (100 kết nối đồng thời), hệ thống phải bắt đầu stream phản hồi (TTFT) trong **≤ 1,5 s ở p95**, phần truy xuất ≤ 200 ms (Lab 1, ASR-01, M-PERF-1/2). <!-- Rà soát: điền số TTFT từ Lab 1 thay cho placeholder [CẦN BỔ SUNG]. --> **ASR-3 Availability** – LLM chính mất kết nối thì phát hiện ≤ 3 s, chuyển sang mô hình dự phòng ≤ 5 s, 0 lần sập ứng dụng, quay lại ≤ 60 s (Lab 1, ASR-03). **ASR-2 Security** (PII) được nhắc ở cột tác động phụ khi có liên quan.

Tên chiến thuật theo danh mục của Bass, Clements & Kazman, *Software Architecture in Practice*.

| # | Chiến thuật | Nhóm | ASR phục vụ | Thành phần hiện thực | Tác động phụ (Trade-off) |
| --- | --- | --- | --- | --- | --- |
| 1 | Schedule Resources (Dynamic Batching) | Performance – Manage Resources | ASR-1: thông lượng giờ cao điểm | `BatchScheduler` | Mỗi yêu cầu chờ thêm tối đa `MAX_WAIT_TIME` để gom lô; với tải 3,33 req/s cửa sổ 50 ms hiếm khi gom đủ lô (Mục 6) |
| 2 | Introduce Concurrency | Performance – Manage Resources | ASR-1: nhiều yêu cầu/stream đồng thời | `RequestRouter`, `BatchScheduler` (asyncio) | Tăng độ phức tạp (đồng bộ hóa, tranh chấp tài nguyên GPU); khó tái lập lỗi |
| 3 | Bound Queue Sizes | Performance – Manage Resources | ASR-1: độ trễ không tăng vô hạn khi quá tải | `BatchScheduler` (hàng đợi có giới hạn) | Khi hàng đợi đầy phải từ chối yêu cầu (lỗi 429/503) và giao diện phải xử lý được |
| 4 | Limit Event Response (giới hạn tần suất) | Performance – Control Resource Demand | ASR-1: bảo vệ GPU khỏi một người dùng gây quá tải | `RateLimiter` (token bucket) | Có thể làm chậm/từ chối bác sĩ trong tình huống khẩn; cần chính sách ngoại lệ |
| 5 | Maintain Multiple Copies of Data (cache) | Performance – Manage Resources | ASR-1: bỏ qua suy luận lặp lại | `ResponseCache` (Redis) | Câu trả lời cũ khi mô hình/prompt/tài liệu đổi; **rủi ro PII (ASR-2)**: cache chứa nội dung y khoa nên khóa cache phải gồm `hash(phiên bản mô hình + prompt đã lọc quyền)`, có TTL và đặt cùng vùng tin cậy |
| 6 | Bound Execution Times | Performance – Control Resource Demand | ASR-1 và ASR-3: một yêu cầu không giữ GPU vô hạn | `RequestRouter`, `CircuitBreaker` (timeout theo yêu cầu) | Câu trả lời dài có thể bị cắt hoặc hủy |
| 7 | Monitor | Availability – Detect Faults | ASR-3: phát hiện suy giảm của LLM chính | `MetricsExporter` + `Monitoring Stack` | Chi phí thu thập số liệu; số liệu giám sát **không được chứa nội dung bệnh án** (PII) |
| 8 | Exception Detection | Availability – Detect Faults | ASR-3: phát hiện lỗi/timeout của LLM chính | `CircuitBreaker` | Ngưỡng `FAILURE_THRESHOLD` thấp gây chuyển sang dự phòng không cần thiết; cao thì phát hiện chậm |
| 9 | Retry | Availability – Recover from Faults (Preparation and Repair) | ASR-3: lỗi thoáng qua không làm mất yêu cầu | `CircuitBreaker` / `RequestRouter` (retry có backoff, `MAX_RETRY`) | Thêm tải lên worker đang gặp sự cố; tăng độ trễ của yêu cầu đó |
| 10 | Degradation (mô hình dự phòng) | Availability – Recover from Faults (Preparation and Repair) | ASR-3: vẫn phục vụ khi LLM chính lỗi | `CircuitBreaker` định tuyến sang `Fallback LLM Worker` (CPU) | Chất lượng và tốc độ trả lời giảm; **bắt buộc** gắn cờ `degraded` và thông báo cho bác sĩ |

### 1.1 Chỗ tên chiến thuật không khớp giáo trình (đã sửa trong bảng trên)

| Tên trong bản nháp AI / trong đề | Vấn đề | Cách xử lý |
| --- | --- | --- |
| "Dynamic Batching" | Là kỹ thuật cụ thể, **không phải** tên trong danh mục tactics | Ghi là hiện thực của *Schedule Resources* (đúng như dòng mẫu của đề) |
| "Circuit Breaker" | Là **pattern** (Nygard, *Release It!*), không phải tactic trong danh mục | Tách thành hai tactic: *Exception Detection* (phát hiện) và *Degradation* (phục hồi); `CircuitBreaker` là thành phần hiện thực cả hai |
| "Streaming phản hồi" | Cải thiện TTFT cảm nhận được nhưng không có tên trong danh mục | **Không** đưa vào bảng như một tactic; chỉ nhắc như kỹ thuật bổ trợ |
| "Heartbeat" (gợi ý của đề) | Là tactic hợp lệ nhưng chưa chọn | Không chọn vì yêu cầu thật và yêu cầu thử ở trạng thái Half-Open đã đủ phát hiện lỗi; Heartbeat sẽ thêm tải nền lên GPU. Có thể bổ sung sau nếu cần phát hiện lỗi khi không có lưu lượng |
| Giới hạn tần suất | Tên khác nhau giữa các ấn bản giáo trình (*Limit Event Response* ở ấn bản 3; ấn bản 4 gom thêm nhóm "manage work requests") | Dùng *Limit Event Response*; **SV đối chiếu theo ấn bản đang dùng** |
| Cache ghi là "Maintain Multiple Copies of Computations" (bản trước) | Trong giáo trình, *caching* thuộc **Maintain Multiple Copies of Data**; "Copies of Computations" là nhân bản tiến trình/máy chủ (server pool). Đề cũng ghi "Maintain Multiple Copies of Data" làm ví dụ | Đã đổi dòng 5 thành *Maintain Multiple Copies of Data* <!-- Rà soát 2 --> |
| "Redundant Spare" (trong đề) | Tên này khớp danh mục ấn bản 4; ấn bản 3 tách thành Active/Passive redundancy và Spare | Không dùng dòng riêng vì `Fallback LLM Worker` là mô hình **nhỏ hơn** (Degradation), không phải bản sao cùng năng lực |

> **Mức chắc chắn:** các tên trên được kiểm tra theo trí nhớ của AI về giáo trình, **chưa đối chiếu được với bản giấy/PDF** trong phiên làm việc (không có nguồn trực tuyến). Trạng thái: *Chưa đủ căn cứ* cho tới khi SV đối chiếu số trang giáo trình.

---

## 2. Bộ sơ đồ C4 (Level 1–3)

**Cách thể hiện:** đề yêu cầu C4-PlantUML, nên mỗi cấp độ được trình bày **một lần** bằng C4-PlantUML: mã nguồn ngay dưới đây (cũng lưu trong `diagrams/plantuml/`) và ảnh biên dịch bằng PlantUML 1.2024.8, 0 lỗi, có `SHOW_LEGEND()`. <!-- Rà soát 2: bản trước trình bày song song một bản Mermaid cùng nội dung, nên trên GitHub mỗi sơ đồ C4 hiện tới 3 lần (khối mermaid tự render + ảnh Mermaid + ảnh PlantUML). Đã bỏ bản Mermaid, chỉ giữ C4-PlantUML. -->

Bản nháp đầu từng thử cú pháp C4 gốc của Mermaid (`C4Container`) nhưng ảnh render dồn mọi khối vào một cột, nhãn chồng lên nhau (ghi nhận ở Mục 3). Bản đó không còn dùng.

**Chú giải (Legend):** mỗi ảnh có khung Legend do `SHOW_LEGEND()` sinh tự động. Quy ước thêm:

| Ký hiệu | Ý nghĩa |
| --- | --- |
| Person | Người dùng của hệ thống |
| Software System / Container / Component (xanh đậm → nhạt) | Hệ thống, container (ứng dụng hoặc kho dữ liệu chạy độc lập), thành phần bên trong container |
| Khối xám (`_Ext`) | Hệ thống hoặc người ngoài phạm vi IMRS |
| `ContainerDb` (hình trụ), `ContainerQueue` | Kho dữ liệu, hàng đợi thông điệp |
| Mũi tên có nhãn | Hành động, kèm `[giao thức]` ở dòng thứ hai |
| Khung nét đứt | Ranh giới hệ thống (`System_Boundary`) hoặc container (`Container_Boundary`) |
| `(giả định)` | Chi tiết đề không nêu, cần xác nhận |

### 2.1 Level 1 – System Context

```plantuml
@startuml
!include <C4/C4_Context>
title IMRS - System Context (C4 Level 1)
Person(doctor, "Bác sĩ", "Tra cứu phác đồ, tóm tắt bệnh án qua giao diện chat")
Person_Ext(patient, "Bệnh nhân", "Chủ thể dữ liệu; nhận tài liệu hướng dẫn qua bác sĩ. Không truy cập IMRS trực tiếp (giả định)")
System(imrs, "IMRS", "Trích xuất thực thể y khoa, Trợ lý tra cứu phác đồ (RAG), tóm tắt bệnh án; chạy hoàn toàn trong mạng nội bộ")
System_Ext(his, "HIS bệnh viện", "Hệ thống thông tin bệnh viện hiện có")
Rel(doctor, imrs, "Đặt câu hỏi, tải bệnh án, xem câu trả lời có trích dẫn", "HTTPS")
Rel(doctor, patient, "Khám, tư vấn, trao tài liệu hướng dẫn", "Trực tiếp")
Rel(imrs, his, "Trao đổi dữ liệu hành chính/lịch khám (giả định)", "HTTPS/REST")
SHOW_LEGEND()
@enduml
```

![C4 Level 1 - PlantUML](images/plantuml/c4_level1_context.svg)

Nguồn: [`diagrams/plantuml/c4_level1_context.puml`](diagrams/plantuml/c4_level1_context.puml)

### 2.2 Level 2 – Container

```plantuml
@startuml
!include <C4/C4_Container>
title IMRS - Container View (C4 Level 2)
Person(doctor, "Bác sĩ", "Người dùng chính")
System_Boundary(imrs, "IMRS") {
  Container(web, "Web App", "Trình duyệt, SPA", "Giao diện chat; hiển thị cờ degraded")
  Container(apigw, "API Gateway", "Reverse proxy", "Điểm vào duy nhất: TLS, xác thực")
  Container(backend, "IMRS Backend", "Python/FastAPI", "QueryOrchestrator, PIIRedactor, kiểm quyền phía máy chủ")
  Container(llmgw, "LLM Serving Gateway", "Python", "Định tuyến, giới hạn tần suất, cache, gom lô động, circuit breaker")
  Container(primary, "Primary LLM Worker", "GPU RTX 4090", "Mô hình chính")
  Container(fallback, "Fallback LLM Worker", "CPU", "Mô hình nhỏ dự phòng")
  ContainerDb(vec, "Vector Store", "Qdrant", "Vector + metadata allowed_role")
  ContainerDb(pg, "PostgreSQL", "PostgreSQL", "Bệnh án, AILog")
  ContainerQueue(mq, "Message Queue", "RabbitMQ", "Tác vụ nền bất đồng bộ (Lab 3)")
  Container(mon, "Monitoring Stack", "Công cụ chưa chọn - Lab 7", "Độ trễ, tỷ lệ fallback, cảnh báo")
}
System_Ext(his, "HIS bệnh viện", "Hệ thống thông tin bệnh viện hiện có")
Rel(doctor, web, "Sử dụng", "HTTPS")
Rel(web, apigw, "Gọi API", "HTTPS/REST")
Rel(apigw, backend, "Chuyển tiếp yêu cầu đã xác thực", "HTTP/REST")
Rel(backend, llmgw, "Gửi prompt đã qua PIIRedactor", "HTTP/REST, streaming")
Rel(llmgw, primary, "Suy luận theo lô, stream token", "HTTP/REST, streaming")
Rel(llmgw, fallback, "Suy luận khi Breaker Open", "HTTP/REST, streaming")
Rel(backend, vec, "Tìm top-k có lọc allowed_role", "HTTP/REST")
Rel(backend, pg, "Đọc/ghi bệnh án, AILog", "SQL/TCP")
Rel(backend, mq, "Đẩy tác vụ nền", "AMQP")
Rel(backend, his, "Trao đổi dữ liệu (giả định)", "HTTPS/REST")
Rel(mon, llmgw, "Thu thập /metrics (pull)", "HTTP")
SHOW_LEGEND()
@enduml
```

![C4 Level 2 - PlantUML](images/plantuml/c4_level2_container.svg)

Nguồn: [`diagrams/plantuml/c4_level2_container.puml`](diagrams/plantuml/c4_level2_container.puml)

Ghi chú thiết kế Level 2:

- Đề liệt kê 7 container (Web App, API Gateway, IMRS Backend, LLM Serving Gateway, Vector Store, PostgreSQL, Message Queue). **Thêm 3 phần tử có lý do:** `Primary LLM Worker` và `Fallback LLM Worker` (bắt buộc vì khung Level 3 của đề tham chiếu chúng) và `Monitoring Stack` (nơi nhận số liệu của `MetricsExporter` mà đề yêu cầu thêm).
- `Message Queue` phục vụ tác vụ nền bất đồng bộ của Lab 3 (STT). Consumer `TranscriptionWorker` của Lab 3 **không vẽ** vì ngoài phạm vi LLM serving; hàng đợi gom lô của LLM nằm **trong tiến trình** (`BatchScheduler`, asyncio queue) chứ không đi qua RabbitMQ.
- `Vector Store = Qdrant` theo Lab 2. Đã đối chiếu: [ADR-0001](../adr/0001-chon-vector-store.md) chọn Qdrant tự triển khai, khớp tên và giao thức ở đây.

### 2.3 Level 3 – Component của LLM Serving Gateway

```plantuml
@startuml
!include <C4/C4_Component>
title LLM Serving Gateway - Component View (C4 Level 3)
Container(backend, "IMRS Backend", "Python/FastAPI", "Điều phối nghiệp vụ và truy vấn RAG")
Container_Boundary(gw, "LLM Serving Gateway") {
  Component(router, "RequestRouter", "Python", "Định tuyến theo loại tác vụ; gắn cờ degraded vào phản hồi")
  Component(limiter, "RateLimiter", "Token bucket", "Giới hạn tần suất theo người dùng")
  Component(cache, "ResponseCache", "Redis", "Khóa = hash(phiên bản mô hình + prompt)")
  Component(batcher, "BatchScheduler", "asyncio queue", "Gom lô theo MAX_BATCH_SIZE / MAX_WAIT_TIME; hàng đợi có giới hạn")
  Component(breaker, "CircuitBreaker", "Python", "Closed / Open / Half-Open; chuyển sang mô hình dự phòng")
  Component(metrics, "MetricsExporter", "Python", "Độ trễ, kích thước lô, tỷ lệ fallback, trạng thái breaker")
}
Container(primary, "Primary LLM Worker", "GPU RTX 4090", "Mô hình chính")
Container(fallback, "Fallback LLM Worker", "CPU", "Mô hình nhỏ dự phòng")
Container(mon, "Monitoring Stack", "Công cụ chưa chọn - Lab 7", "Thu thập và cảnh báo")
Rel(backend, router, "Gửi yêu cầu suy luận", "HTTP/REST, streaming")
Rel(router, limiter, "Kiểm tra hạn mức", "Lời gọi hàm")
Rel(router, cache, "Tra cứu / ghi kết quả", "Redis protocol")
Rel(router, batcher, "Đưa yêu cầu vào hàng đợi", "asyncio queue")
Rel(batcher, breaker, "Gửi lô để suy luận", "Lời gọi hàm")
Rel(breaker, primary, "Closed/Half-Open: gọi mô hình chính", "HTTP/REST, streaming")
Rel(breaker, fallback, "Open: gọi mô hình dự phòng", "HTTP/REST, streaming")
Rel(router, metrics, "Ghi số liệu", "Lời gọi hàm")
Rel(batcher, metrics, "Ghi số liệu", "Lời gọi hàm")
Rel(breaker, metrics, "Ghi số liệu", "Lời gọi hàm")
Rel(mon, metrics, "Thu thập /metrics (pull)", "HTTP")
SHOW_LEGEND()
@enduml
```

![C4 Level 3 - PlantUML](images/plantuml/c4_level3_component_llm_gateway.svg)

Nguồn: [`diagrams/plantuml/c4_level3_component_llm_gateway.puml`](diagrams/plantuml/c4_level3_component_llm_gateway.puml)

Ghi chú thiết kế Level 3:

- Luồng một yêu cầu: `RequestRouter` → kiểm hạn mức (`RateLimiter`) → tra `ResponseCache` → nếu miss thì xếp vào `BatchScheduler` → gửi lô qua `CircuitBreaker` → worker chính hoặc dự phòng.
- `ResponseCache` đặt ở gateway **sau** khi Backend đã lọc quyền và qua `PIIRedactor`, nên khóa theo prompt hoàn chỉnh không làm lộ tài liệu hạn chế vai trò sang người khác.
- `Redis` thực tế là một tiến trình riêng; sơ đồ giữ nó như component theo khung đề và Deployment View đặt cùng nút (loopback). Đây là đơn giản hóa có chủ ý (xem Mục 3).

---

## 3. Bảng rà soát sơ đồ do AI sinh

Danh sách kiểm tra của đề (6 tiêu chí). Cột "Lỗi AI đã sửa" ghi **những vấn đề thật** đã gặp khi sinh và chỉnh sơ đồ trong phiên này. ✔ = đạt; ⚠ = đạt có điều kiện (xem ghi chú).

### Level 1

| # | Tiêu chí | Đạt? | Lỗi AI đã sửa / ghi chú |
| --- | --- | --- | --- |
| 1 | Phần tử có tên, loại, công nghệ, trách nhiệm | ✔ | Level 1 chỉ cần tên, loại, mô tả; đủ |
| 2 | Quan hệ có nhãn hành động và giao thức | ⚠ | Quan hệ IMRS–HIS (nội dung, giao thức `HTTPS/REST`) **không có trong đề** nên gắn `(giả định)`. Bệnh nhân: đề không nói có truy cập IMRS, nên **không vẽ** quan hệ bệnh nhân → IMRS |
| 3 | Không có phần tử "ma" | ✔ | Đúng 4 phần tử đề yêu cầu |
| 4 | Tên nhất quán giữa các Level và Lab 4 | ✔ | Đã đối chiếu `IMRS`, `HIS bệnh viện` với Level 2 |
| 5 | Đúng cấp độ trừu tượng | ✔ | Không có container/công nghệ |
| 6 | Có legend, không lỗi cú pháp | ✔ | Bản PlantUML có `SHOW_LEGEND()`, biên dịch 0 lỗi |

### Level 2

| # | Tiêu chí | Đạt? | Lỗi AI đã sửa / ghi chú |
| --- | --- | --- | --- |
| 1 | Phần tử có tên, loại, công nghệ, trách nhiệm | ✔ | Mỗi khối có tên, `[công nghệ]`, trách nhiệm. `Monitoring Stack` ghi "công cụ chưa chọn" thay vì tự đặt tên sản phẩm |
| 2 | Quan hệ có nhãn hành động và giao thức | ✔ | 11 quan hệ đều có nhãn và giao thức. Nhãn `HIS` vẫn là giả định |
| 3 | Không có phần tử "ma" | ⚠ | Có 3 phần tử **thêm so với danh sách của đề** (`Primary/Fallback LLM Worker`, `Monitoring Stack`), đều có lý do ở Mục 2.2. `TranscriptionWorker` của Lab 3 được **cố ý bỏ** |
| 4 | Tên nhất quán | ✔ | Khớp Level 1, Level 3, Lab 2 (`PostgreSQL`, `Qdrant`), Lab 3 (`API Gateway`, `Message Queue`/RabbitMQ), Lab 4 (`QueryOrchestrator`, `PIIRedactor`). Tên khớp giữa ba file PlantUML |
| 5 | Đúng cấp độ trừu tượng | ✔ | Không có component; tên thành phần chỉ xuất hiện trong phần mô tả của Backend |
| 6 | Có legend, không lỗi cú pháp | ✔ | **Lỗi đã sửa:** bản nháp `C4Container` của Mermaid dồn mọi khối vào một cột, nhãn chồng lên nhau, mô tả bị cắt → dùng C4-PlantUML theo đúng yêu cầu đề |

### Level 3

| # | Tiêu chí | Đạt? | Lỗi AI đã sửa / ghi chú |
| --- | --- | --- | --- |
| 1 | Phần tử có tên, loại, công nghệ, trách nhiệm | ✔ | 6 component đều có công nghệ lấy từ khung của đề (`Token bucket`, `Redis`, `asyncio queue`...) |
| 2 | Quan hệ có nhãn hành động và giao thức | ✔ | 11 quan hệ; quan hệ trong tiến trình ghi `[Lời gọi hàm]`, ra ngoài ghi `[HTTP/REST, streaming]`. Giao thức tới worker chọn HTTP/REST (đề chỉ nêu gRPC làm ví dụ); là quyết định thiết kế, có thể đổi sang gRPC |
| 3 | Không có phần tử "ma" | ✔ | Đủ 5 component của khung đề + `MetricsExporter` theo yêu cầu TODO |
| 4 | Tên nhất quán | ✔ | Tên component giữ nguyên khung đề; `Primary/Fallback LLM Worker` khớp Level 2 |
| 5 | Đúng cấp độ trừu tượng | ⚠ | `ResponseCache (Redis)` là một tiến trình riêng, đúng ra là container. **Giữ nguyên theo khung của đề** để đơn giản và ghi rõ ở đây; Deployment View đặt nó cùng nút với gateway |
| 6 | Có legend, không lỗi cú pháp | ✔ | Bản PlantUML có `SHOW_LEGEND()`, biên dịch 0 lỗi |

### Sequence Diagram và Deployment View

| Sơ đồ | Vấn đề AI đã gặp và đã sửa |
| --- | --- |
| Deployment View | **Lần vẽ đầu:** mũi tên `SQL/TCP` tới PostgreSQL đi xuyên qua khối Qdrant nên dễ hiểu nhầm đích → đã sắp lại bố cục (hướng dọc, nhóm nút) để mỗi mũi tên có đích riêng |
| Sequence Diagram | Phản hồi qua `BatchScheduler`/`RequestRouter` ở các vòng sau được rút gọn thành chú thích `(qua BS, RR)` để sơ đồ dễ đọc; vòng đầu vẽ đủ từng bước |

---

## 4. Sequence Diagram kịch bản lỗi (Circuit Breaker)

Kịch bản theo đề: LLM chính quá thời gian chờ nhiều lần → `CircuitBreaker` sang **Open** → yêu cầu chuyển sang Fallback Worker, phản hồi kèm cờ `degraded` → sau `OPEN_TIMEOUT` sang **Half-Open**, thử lại mô hình chính (thành công thì về **Closed**, thất bại thì về **Open**).

Mã nguồn Mermaid (để dưới dạng văn bản để GitHub không vẽ lặp; ảnh hiển thị ở ngay dưới):

```text
sequenceDiagram
  autonumber
  actor Doc as Bác sĩ
  participant BE as IMRS Backend
  participant RR as RequestRouter
  participant BS as BatchScheduler
  participant CB as CircuitBreaker
  participant PW as Primary LLM Worker
  participant FW as Fallback LLM Worker

  Note over CB: Trạng thái = CLOSED
  Doc->>BE: Gửi câu hỏi
  BE->>RR: POST /infer (streaming)
  RR->>BS: enqueue(request)
  BS->>CB: submit(batch)
  loop đến khi số lần lỗi liên tiếp = FAILURE_THRESHOLD
    CB->>PW: infer(batch)
    PW--xCB: không phản hồi (quá TIMEOUT)
    Note over CB: failure_count += 1 (retry có backoff, tối đa MAX_RETRY)
  end
  Note over CB: CLOSED -> OPEN (bắt đầu đếm OPEN_TIMEOUT)
  CB->>FW: infer(batch) [fallback]
  FW-->>CB: stream token
  CB-->>BS: kết quả + degraded=true
  BS-->>RR: kết quả + degraded=true
  RR-->>BE: stream + cờ degraded=true
  BE-->>Doc: Câu trả lời + thông báo "Đang dùng mô hình dự phòng, chất lượng có thể thấp hơn"

  Note over CB: Trạng thái = OPEN (fail fast)
  Doc->>BE: Câu hỏi tiếp theo
  BE->>RR: POST /infer
  RR->>BS: enqueue(request)
  BS->>CB: submit(batch)
  CB->>FW: infer(batch) [không gọi mô hình chính]
  FW-->>CB: stream token
  CB-->>BE: kết quả + degraded=true (qua BS, RR)
  BE-->>Doc: Câu trả lời + thông báo suy giảm

  Note over CB: Hết OPEN_TIMEOUT -> HALF-OPEN
  Doc->>BE: Câu hỏi tiếp theo
  BE->>RR: POST /infer
  RR->>BS: enqueue(request)
  BS->>CB: submit(batch)
  CB->>PW: infer(batch) [yêu cầu thử]
  alt Mô hình chính phản hồi thành công
    PW-->>CB: stream token
    Note over CB: HALF-OPEN -> CLOSED (reset failure_count)
    CB-->>BE: kết quả + degraded=false (qua BS, RR)
    BE-->>Doc: Câu trả lời bình thường, gỡ thông báo suy giảm
  else Mô hình chính vẫn lỗi
    PW--xCB: quá TIMEOUT
    Note over CB: HALF-OPEN -> OPEN (đặt lại OPEN_TIMEOUT)
    CB->>FW: infer(batch) [fallback]
    FW-->>CB: stream token
    CB-->>BE: kết quả + degraded=true (qua BS, RR)
    BE-->>Doc: Câu trả lời + thông báo suy giảm
  end
```

![Sequence – Circuit Breaker](images/seq_circuit_breaker_failure.svg)

**Kiểm tra theo yêu cầu của đề:**

| Yêu cầu | Thể hiện ở |
| --- | --- |
| Đủ ba trạng thái Closed / Open / Half-Open | Các ghi chú trạng thái ở bước đầu (Closed), sau vòng lỗi (Closed→Open), và Half-Open→Closed / Half-Open→Open ở nhánh `alt` |
| Thông báo cho người dùng khi suy giảm | Phản hồi tới bác sĩ có thông báo "Đang dùng mô hình dự phòng, chất lượng có thể thấp hơn"; khi phục hồi thì gỡ thông báo |
| Cờ `degraded` | Gắn ở `CircuitBreaker` và đi ngược qua `BatchScheduler`, `RequestRouter`, `IMRS Backend` |
| Fail fast ở trạng thái Open | Yêu cầu tiếp theo đi thẳng tới Fallback, không gọi mô hình chính |

### 4.1 Tham số breaker suy ra từ ASR-03 (Lab 1)

<!-- Rà soát: bản cũ để mọi tham số ở dạng tên với placeholder [CẦN BỔ SUNG] → đã gán giá trị thiết kế suy ra từ ASR-03. -->

| Tham số | Giá trị (quyết định thiết kế) | Suy ra từ |
| --- | --- | --- |
| `TIMEOUT` mỗi lời gọi LLM chính | 1 s | Lớn hơn T(4) = 0,6 s (giả định đề Lab 5) để không cắt nhầm lô bình thường; đủ nhỏ để 3 lần lỗi ≤ 3 s |
| `FAILURE_THRESHOLD` | 3 lỗi liên tiếp | 3 × `TIMEOUT` = 3 s, khớp "phát hiện ≤ 3 s" (M-AVA-1) |
| `MAX_RETRY` cho một yêu cầu | 1, backoff 100 ms | Yêu cầu lỗi được thử lại một lần (trên Fallback nếu breaker đã Open), giữ tỷ lệ lỗi khi chuyển ≤ 2% (M-AVA-2) |
| `OPEN_TIMEOUT` | 30 s | Sau 30 s thử Half-Open; nếu mô hình chính đã phục hồi thì quay lại trong ≤ 30 s + 1 yêu cầu thử, nằm trong "quay lại ≤ 60 s" (M-AVA-2) |
| Fallback LLM Worker | Luôn chạy sẵn (warm), không khởi động lúc lỗi | Để tổng thời gian chuyển ≤ 5 s (M-AVA-1) không phụ thuộc thời gian nạp mô hình |

Các giá trị này là quyết định thiết kế, phải kiểm chứng bằng thử nghiệm ngắt tiến trình LLM chính (chaos test) trên dữ liệu giả lập.

**Chưa mô hình hóa:** trường hợp **cả hai** worker cùng lỗi (hệ thống cần trạng thái `FAILED` và thông báo; thuộc Execution Governor của Lab 6) và việc lỗi xảy ra **giữa chừng khi đang stream** token.

---

## 5. Deployment View và ràng buộc PII

Mã nguồn Mermaid (để dưới dạng văn bản để GitHub không vẽ lặp; ảnh hiển thị ở ngay dưới):

```text
flowchart TB
  subgraph HOSP["Mạng nội bộ bệnh viện - dữ liệu bệnh nhân KHÔNG có đường ra Internet"]
    direction TB
    subgraph CLI["Trạm làm việc của bác sĩ"]
      WEB["Trình duyệt: Web App"]
    end
    subgraph APP["Nút máy chủ ứng dụng (CPU)"]
      direction LR
      APIGW["API Gateway"]
      BE["IMRS Backend"]
      GW["LLM Serving Gateway<br/>+ Redis ResponseCache<br/>(cùng nút, loopback)"]
      FB["Fallback LLM Worker<br/>(CPU)"]
      MQ["Message Queue<br/>RabbitMQ"]
      MON["Monitoring Stack"]
    end
    subgraph GPUN["Nút máy chủ GPU - 1 x RTX 4090 24GB"]
      PW["Primary LLM Worker"]
    end
    subgraph DBN["Nút cơ sở dữ liệu"]
      direction LR
      PG[("PostgreSQL")]
      QD[("Qdrant<br/>Vector Store")]
    end
    HIS["HIS bệnh viện"]
    FW{{"Firewall biên: egress DENY ALL<br/>cho các nút IMRS"}}
  end
  INET(("Internet"))
  WEB -->|"HTTPS"| APIGW
  APIGW -->|"HTTP/REST"| BE
  BE -->|"HTTP/REST, streaming"| GW
  GW -->|"HTTP/REST, streaming<br/>(chính)"| PW
  GW -->|"HTTP/REST, streaming<br/>(dự phòng)"| FB
  BE -->|"SQL/TCP"| PG
  BE -->|"HTTP/REST"| QD
  BE -->|"AMQP"| MQ
  BE -->|"HTTPS/REST (giả định)"| HIS
  MON -.->|"pull /metrics"| GW
  FW -.-x|"CHẶN: không có luồng dữ liệu ra ngoài"| INET
```

![Deployment View](images/deployment_view.svg)

Sơ đồ có đủ: nút máy chủ GPU (1 × RTX 4090 24 GB, chạy `Primary LLM Worker`), nút máy chủ ứng dụng (CPU), nút cơ sở dữ liệu, trạm làm việc của bác sĩ, HIS và vùng mạng nội bộ bệnh viện. Sơ đồ được vẽ trực tiếp bằng Mermaid, **không chỉnh thêm trong draw.io**.

### Sơ đồ triển khai thỏa ràng buộc PII như thế nào

Ràng buộc (Lab 1): dữ liệu y tế không được gửi ra ngoài mạng Internet của bệnh viện.

1. **Mọi thành phần xử lý dữ liệu nằm trong mạng nội bộ.** Backend, gateway, hai LLM worker, Qdrant, PostgreSQL, RabbitMQ và giám sát đều ở các nút trong LAN. Không có container nào gọi dịch vụ đám mây.
2. **Không có đường ra Internet.** Firewall biên chặn mọi kết nối đi ra từ các nút IMRS (`egress DENY ALL`); trong sơ đồ, mũi tên tới "Internet" bị chặn (`-x`).
3. **Cả hai mô hình đều chạy nội bộ.** `Primary LLM Worker` trên GPU và `Fallback LLM Worker` trên CPU đều là mô hình tự lưu trữ, nên ngay cả khi chuyển sang dự phòng, nội dung bệnh án cũng không rời mạng. Đây là lý do loại phương án "API đám mây" cho dự phòng và cho embedding (D2 của Lab 4).
4. **Cache và số liệu giám sát cũng ở trong LAN.** `Redis` chạy cùng nút gateway (loopback). `MetricsExporter` chỉ xuất số liệu tổng hợp (độ trễ, kích thước lô, tỷ lệ fallback, trạng thái breaker), **không chứa nội dung bệnh án**.
5. **Chuyển trọng số mô hình và gói cài đặt vào hệ thống** phải qua kênh ngoại tuyến đã được duyệt `[GIẢ ĐỊNH: không tải từ Internet trong lúc vận hành]`.

**Giới hạn của lập luận:** sơ đồ triển khai chỉ thể hiện *thiết kế*. Việc chặn egress phải được **kiểm thử thật** trên hạ tầng (ví dụ thử kết nối ra ngoài từ từng nút và kiểm tra bị từ chối) trước khi khẳng định đã tuân thủ.

---

## 6. Ước lượng năng lực và phân tích đánh đổi (tóm tắt)

Chi tiết: bảng tính [`capacity.xlsx`](capacity.xlsx) (toàn bộ kết quả là công thức Excel; rà soát đã chuyển file từ `capacity/IMRS_Lab5_CapacityEstimation.xlsx` về đúng tên deliverable và thêm sheet `Đối chiếu TTFT`), phân tích đầy đủ [`TRADEOFF_ANALYSIS.md`](TRADEOFF_ANALYSIS.md), mô phỏng [`simulation/batching_sim.py`](simulation/batching_sim.py) với kết quả [`sim_output.txt`](simulation/sim_output.txt).

Giả định (đề Lab 5): 100 bác sĩ, mỗi người 1 câu hỏi / 30 s; `T(1)=0,4 s`, `T(4)=0,6 s`, `T(8)=0,9 s`; `MAX_WAIT_TIME = 50 ms`.

Công thức: `λ = 100/30` ; `μ(B) = B / T(B)` ; `ρ(B) = λ / μ(B)`.

| Lô B | T(B) (s) | Tải đến λ (req/s) | Thông lượng tối đa μ (req/s) | Hệ số sử dụng ρ | Kết luận |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,4 | 3,3333 | 2,5000 | **1,3333** | **Quá tải**: ρ > 1, hàng đợi tăng vô hạn |
| 4 | 0,6 | 3,3333 | 6,6667 | 0,5000 | Đáp ứng |
| 8 | 0,9 | 3,3333 | 8,8889 | 0,3750 | Đáp ứng |

**Độ trễ ước lượng đơn giản** (cột G sheet `Năng lực`, giả định lô đầy, chưa tính thời gian xếp hàng): độ trễ ≈ `MAX_WAIT + T(B)` → lô 4 ≈ 0,05 + 0,6 = **0,65 s**, lô 8 ≈ 0,05 + 0,9 = **0,95 s**, lô 1 = 0,4 s nhưng không ổn định vì ρ > 1.

**Tự tính lại bằng tay** (sheet `Kiểm tra thủ công`, 7/7 khớp): B = 1: λ = 100/30 = 3,3333; μ = 1/0,4 = 2,5; ρ = 3,3333/2,5 = 1,3333 > 1. B = 8: μ = 8/0,9 = 8,8889; ρ = 3,3333/8,8889 = 0,375.

**Điều bảng tính đơn thuần che giấu (quan trọng):** `μ = B/T(B)` chỉ đạt khi lô **luôn đầy**. Ở tải 3,33 req/s, trong cửa sổ 50 ms chỉ có trung bình 0,167 yêu cầu đến thêm, nên lô thực tế khoảng 1,17 nếu chỉ dựa vào cửa sổ; muốn gom đủ 4 yêu cầu cần ~0,9 s, đủ 8 cần ~2,1 s. Mô phỏng 1 giờ (seed cố định, mô hình Poisson) cho thấy lô trung bình thực tế chỉ ≈ 2,1–2,2 và GPU bận **≈ 84%** chứ không phải 50% hay 37,5% như ρ danh nghĩa:

| Cấu hình (MAX_WAIT 50 ms) | Lô TB | GPU bận | Độ trễ hoàn tất TB | p95 |
| --- | --- | --- | --- | --- |
| B = 1 | 1,00 | 100% | không hội tụ (hàng đợi tăng) | không hội tụ |
| B = 4 | 2,10 | 84,4% | 0,852 s | 1,220 s |
| B = 8 | 2,20 | 83,8% | 0,909 s | 1,411 s |

**Đối chiếu với TTFT của Lab 1** (sheet `Đối chiếu TTFT`, cận trên bảo thủ: coi thời điểm lô hoàn tất là thời điểm có token đầu tiên, cộng thêm ngân sách truy xuất 200 ms):

| Cấu hình (tải ASR-01) | p95 hoàn tất lô | + truy xuất 0,2 s | TTFT mục tiêu | Kết quả |
| --- | --- | --- | --- | --- |
| B = 4, MAX_WAIT 50 ms | 1,220 s | 1,420 s | 1,5 s | **Đạt** |
| B = 8, MAX_WAIT 50 ms | 1,411 s | 1,611 s | 1,5 s | Không đạt |

**Độ vững của kết luận (quan trọng):** bảng trên dùng giả định **bậc thang** cho lô 2–3 và 5–7 (lô 5–7 tốn như lô 8 = 0,9 s), là giả định bảo thủ. Nếu nội suy tuyến tính thời gian lô (cận lạc quan, mô phỏng phần [D]) thì p95 của B = 4 là 1,094 s và của B = 8 là 1,113 s; cộng 0,2 s truy xuất được 1,294 s và 1,313 s, **cả hai đều đạt** TTFT 1,5 s. Vậy "B = 8 không đạt" chỉ đúng dưới giả định bảo thủ. Lý do chọn B = 4 vẫn đứng vững: B = 4 đạt TTFT dưới **cả hai** giả định và luôn có p95 thấp hơn B = 8; cái giá là B = 8 chịu tải đột biến ×2,0 tốt hơn nhiều. Khi đo được T(B) thật cho lô 2–7, phải xem lại lựa chọn này (ADR-0003). <!-- Rà soát 2: bản trước ghi "hai giả định cho cùng kết luận", không đúng với kết luận TTFT. -->

<!-- Rà soát: bản cũ chọn MAX_BATCH_SIZE = 8 dựa trên khả năng chịu tải ×2,0 nhưng chưa đối chiếu TTFT vì thiếu số Lab 1. Khi đối chiếu với TTFT ≤ 1,5 s (p95) và truy xuất ≤ 200 ms, B = 8 vượt ngân sách ở chính tải của ASR-01 → đổi sang B = 4. Khả năng chịu tải ×2,0 của B = 8 được giữ lại như phương án đã cân nhắc trong ADR-0003. -->

Cấu hình chọn: **`MAX_BATCH_SIZE = 4`, `MAX_WAIT_TIME = 50 ms`** (ADR-0003). Lý do: (1) ρ = 0,5, headroom thông lượng μ/λ = 2x; (2) là cấu hình duy nhất giữ TTFT ước lượng trong 1,5 s ở tải cam kết của ASR-01; (3) độ trễ thấp hơn B = 8 (TB 0,852 s so với 0,909 s). Cái giá: ở tải ×2,0 (ngoài phạm vi ASR-01), B = 4 mất ổn định còn B = 8 vẫn giữ TB 1,35 s. Rủi ro này được kiểm soát bằng *Bound Queue Sizes* và *Limit Event Response* (từ chối có kiểm soát thay vì hàng đợi tăng vô hạn), và ADR-0003 ghi rõ điều kiện xem xét lại.

**Phân tích tinh tế về kích thước lô hiệu dụng:** với λ ≈ 3,33 req/s, trung bình chỉ λ × 0,05 ≈ 0,17 yêu cầu đến trong cửa sổ 50 ms, nên lô hiếm khi đầy nhờ cửa sổ gom. Lô lớn chỉ hình thành khi GPU đang bận và yêu cầu tồn đọng. Vì vậy kích thước lô hiệu dụng phụ thuộc backlog: khi hàng đợi dài lên, lô tự lớn hơn và thông lượng tăng theo, nên hệ có xu hướng tự điều chỉnh, cho tới khi chạm `MAX_BATCH_SIZE` (khi đó μ(4) = 6,67 req/s là trần).

**Sensitivity Point `MAX_WAIT_TIME`:** có, và là **Trade-off Point** giữa độ trễ và thông lượng hiệu dụng/chi phí phần cứng (B = 4, tải thường, mô phỏng phần [B]): 1 ms → TB 0,808 s, GPU bận 89,5%, lô TB 1,91 (gần lô 1, thông lượng tiến về 2,5 req/s nếu backlog không đủ để gom, nguy cơ quá tải); 50 ms → 0,852 s, 84,4%; 500 ms → 1,005 s, 61,5%, lô TB 3,23 (lô đầy hơn nhưng mỗi yêu cầu có thể chờ thêm tới ~0,45 s so với 50 ms, p95 1,569 s + 0,2 s truy xuất vượt TTFT 1,5 s). Tăng cửa sổ giải phóng GPU nhưng làm chậm mọi yêu cầu.

**Giới hạn:** (1) con số T(B) là giả định minh họa của đề, chưa đo thực; (2) T cho lô 2–3, 5–7 không có trong đề (mô phỏng dùng giả định bậc thang bảo thủ và nội suy tuyến tính làm cận lạc quan; hai giả định cùng kết luận về ρ và về việc B = 4 có p95 thấp hơn, nhưng **khác nhau** ở câu hỏi B = 8 có vượt TTFT hay không, xem đoạn "Độ vững của kết luận"); (3) chưa tính tải của tính năng "tóm tắt bệnh án" dùng chung GPU, nên mọi hệ số sử dụng là **cận dưới**; (4) "độ trễ" ở đây là thời điểm lô hoàn tất, **không phải TTFT**; vì TTFT ≤ thời điểm hoàn tất nên đây là cận trên bảo thủ của TTFT nếu T(B) bao gồm cả sinh toàn bộ câu trả lời.

---

## 7. ADR và Nhật ký AI

- Quyết định circuit breaker và fallback (ASR-03) được ghi thành [`../adr/0005-circuit-breaker-va-fallback-llm.md`](../adr/0005-circuit-breaker-va-fallback-llm.md) trong lần rà soát Lab 7, vì trước đó ASR-03 chưa có ADR.
- ADR mới: [`../adr/0003-cau-hinh-dynamic-batching.md`](../adr/0003-cau-hinh-dynamic-batching.md) – cấu hình `MAX_BATCH_SIZE = 4`, `MAX_WAIT_TIME = 50 ms`, có căn cứ số liệu từ bảng tính, mô phỏng và TTFT của Lab 1.
- Nhật ký AI: [`../AI_LOG.md`](../AI_LOG.md) – mục Lab 5.

---

## 8. Giả định, hạn chế và việc cần xác nhận

| # | Nội dung | Loại | Hành động |
| --- | --- | --- | --- |
| 1 | Giá trị TTFT cam kết ở ASR Lab 1 | Đã xử lý | TTFT ≤ 1,5 s (p95), đã đối chiếu ở Mục 6 |
| 2 | Tên chiến thuật theo giáo trình (đặc biệt "Limit Event Response", "Redundant Spare") | Chưa đủ căn cứ | Đối chiếu giáo trình đang dùng |
| 3 | Bản C4-PlantUML | Đã xử lý | Biên dịch 0 lỗi, ảnh ở `images/plantuml/` |
| 4 | Quan hệ IMRS–HIS và việc bệnh nhân không truy cập trực tiếp | `[GIẢ ĐỊNH]` | Xác nhận với bối cảnh bài |
| 5 | `Vector Store = Qdrant` | Đã xử lý | Khớp ADR-0001 |
| 6 | Giao thức tới LLM worker là HTTP/REST streaming | Quyết định thiết kế | Có thể đổi sang gRPC |
| 7 | `FAILURE_THRESHOLD`, `MAX_RETRY`, `TIMEOUT`, `OPEN_TIMEOUT` | Quyết định thiết kế (Mục 4) | Kiểm chứng bằng chaos test; kích thước hàng đợi vẫn cần đo |
| 8 | `T(B)`, tải 100 bác sĩ, mô hình Poisson | Giả định minh họa | Đo thực trên RTX 4090 khi có điều kiện |
| 9 | Dung lượng VRAM 24 GB có đủ cho lô 4 (KV cache) hay không | Chưa kiểm chứng | Đo trên RTX 4090; nếu không đủ thì xem lại ADR-0003 |
| 10 | Tải của tính năng "tóm tắt bệnh án" chưa nằm trong ước lượng | Hạn chế | Bổ sung khi có số liệu |
| 11 | Egress DENY ALL chưa được kiểm thử trên hạ tầng thật | Chưa kiểm chứng | Kiểm thử mạng trước khi khẳng định tuân thủ PII |

---

## 9. Đối chiếu tiêu chí chấm điểm

| Tiêu chí (điểm) | Bằng chứng trong bài | Điểm cần lưu ý |
| --- | --- | --- |
| Ánh xạ chiến thuật đúng thuật ngữ, truy vết về ASR (20) | Mục 1: 10 dòng (đề yêu cầu ≥ 6), có nhóm, ASR, thành phần, tác động phụ; Mục 1.1 ghi chỗ tên không khớp | Tên chưa đối chiếu giáo trình thật |
| Bộ sơ đồ C4 đúng cấp độ, nhất quán, hiển thị được (30) | Mục 2–3: ba cấp, legend, bảng rà soát 6 tiêu chí × 3 sơ đồ; ảnh biên dịch từ C4-PlantUML (mỗi cấp độ một ảnh) | Không còn |
| Sequence Diagram kịch bản lỗi và Deployment View (15) | Mục 4–5: đủ 3 trạng thái, cờ `degraded`, thông báo người dùng; giải thích PII; tham số breaker suy ra từ ASR-03 | Tham số cần chaos test |
| Ước lượng năng lực và phân tích đánh đổi (20) | Mục 6, xlsx có công thức, tính tay 7 ô, `TRADEOFF_ANALYSIS.md`, mô phỏng | Số liệu T(B) là giả định của đề |
| Nhật ký AI và ADR (15) | `AI_LOG.md` (mục Lab 5), ADR-0003 có số liệu từ bảng tính | Cột "Đánh giá / kiểm chứng" cần SV xác nhận |
