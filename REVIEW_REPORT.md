# Báo cáo rà soát và hoàn thiện Lab 1 đến Lab 7

- Ngày rà soát: 2026-12-08
- Người thực hiện: Claude Code (agent), theo prompt "Hoàn thành & rà soát Lab 1–7" do SV cung cấp
- Căn cứ: checklist và rubric trong prompt. **Không có file `SAD-Lab-Manual-v3.pdf`** trong repo hay máy (đã tìm), nên không đối chiếu được với PDF gốc. [SV CẦN LÀM: đối chiếu từng deliverable với PDF; nếu PDF khác prompt thì PDF thắng.]
- Điểm dưới đây là **ước tính** của agent theo rubric trong prompt, không phải điểm chính thức.

## 1. Kiểm kê

| Lab | Deliverable | File | Trạng thái trước | Trạng thái sau |
| --- | --- | --- | --- | --- |
| 1 | Báo cáo ràng buộc + 3 ASR | `lab1/LAB1_REPORT.md` | Có, thiếu ràng buộc, Response Measure 1 chỉ số | Đủ |
| 2 | 3 sơ đồ PlantUML + ảnh + legend + thuyết minh | `lab2/LAB2_DIAGRAMS.md`, `lab2/src/*.puml`, `lab2/images/*.png` | Sai công cụ (Mermaid), mũi tên đi lên, thiếu realization | Đủ |
| 3 | C&C, Sequence, phân tích độ trễ, legend | `lab3/LAB3_DYNAMIC.md`, `lab3/src`, `lab3/images` | Gần như chưa làm (14 dòng PlantUML không liên quan) | Đủ (làm mới) |
| 4 | Báo cáo RAG, context pack, 2 ADR, AI_LOG ≥ 5 | `lab4/LAB4_RAG_DESIGN.md`, `context-pack.md`, `adr/0001`, `adr/0002` | Báo cáo tốt; context-pack rỗng; AI_LOG rỗng; placeholder TTFT; link ADR hỏng | Đủ |
| 4 | PoC cosine (tùy chọn) | `lab4/poc/cosine_demo.py` | Có nhưng ở `lab4/extras/` | Đủ (đã chuyển) |
| 5 | Báo cáo C4 + tactics, bảng tính, ADR-0003, AI_LOG ≥ 5 | `lab5/LAB5_C4_SERVING.md`, `lab5/capacity.xlsx`, `adr/0003` | Báo cáo tốt; ADR-0003 rỗng; AI_LOG rỗng; PlantUML chưa biên dịch; bảng tính sai tên | Đủ |
| 6 | Báo cáo đánh giá, Dockerfile, ADR-0004, AI_LOG ≥ 6 | `lab6/LAB6_EVALUATION_REPORT.md`, `lab6/sandbox/Dockerfile`, `adr/0004` | Rỗng | Đủ phần agent làm được; còn phần nhóm |
| 7 | SAD, workflow, markdownlint config, AI_LOG tổng hợp + phản tư | `docs/SAD.md`, `.github/workflows/docs-check.yml`, `.markdownlint.jsonc`, `AI_LOG.md` | Rỗng (SAD, workflow, AI_LOG); thiếu `.markdownlint.jsonc` | Đủ phần agent làm được; còn ảnh đỏ/xanh, peer review |
| - | README | `README.md` | Rỗng | Đủ |

File cũ không thuộc deliverable (`out/lab2/...`, `lab2/images/Class.png`, `Data.png`, `Layered.png`) đã được **xóa ở lần rà soát 2** vì không còn được nhúng và dễ khiến người chấm tưởng Lab 2 vẫn dùng Mermaid.

## 2. Rà soát chi tiết từng Lab đã làm

### Lab 1

- Điểm ước tính trước: **63/100** (ràng buộc 12/20 · 6 thành phần 32/40 · Response Measure 11/30 · Markdown 8/10).
- Lỗi phát hiện:
  1. Thiếu ràng buộc kỹ thuật "không có đường ra Internet cho dữ liệu bệnh nhân".
  2. Thiếu mốc đánh giá chuẩn quốc tế như một ràng buộc riêng.
  3. PII xếp vào Business mà không giải thích bản chất kép; bảng thiếu cột Loại, Nguồn, Hệ quả kiến trúc; hệ quả "không có GPU dự phòng" chưa nêu.
  4. Response Measure mỗi ASR chỉ 1 chỉ số; TTFT không nêu percentile; ASR-02, ASR-03 thiếu thời gian log, cảnh báo, phát hiện lỗi, tỷ lệ request lỗi.
- Đã sửa: viết lại bảng ràng buộc 7 dòng 5 cột (TC-03, BC-03, tách LC-01/TC-03); mỗi ASR có 3 đến 6 chỉ số; thêm bảng tóm tắt M-PERF/M-SEC/M-AVA làm nguồn cho Lab 4–7. Giữ nguyên ngưỡng 1,5 s và 5 s của SV.
- Điểm ước tính sau: **96/100**.

### Lab 2

- Điểm ước tính trước: **50/100** (biên dịch 15/30 vì dùng Mermaid thay PlantUML · một chiều 8/30 · kiểu/visibility/bội số 18/30 · thuyết minh 9/10).
- Lỗi phát hiện:
  1. Cả 3 sơ đồ vẽ bằng Mermaid, đề yêu cầu PlantUML.
  2. Layered View dùng cặp mũi tên request/response nên có mũi tên đi lên (vi phạm phụ thuộc một chiều).
  3. Class Diagram không có interface, không có realization (legend yêu cầu định nghĩa), thiếu `EntityType`, `filterByConfidence`, `detectFileType`, `runNER`, không có `#`.
  4. Data Model gắn AILog với Patient thay vì người dùng/bác sĩ.
- Đã sửa: vẽ lại 3 sơ đồ bằng PlantUML (`lab2/src/`), render bằng PlantUML 1.2024.8, legend có association/dependency/realization/composition, giữ phần thuyết minh của SV và bổ sung đoạn interface NER.
- Điểm ước tính sau: **95/100**.

### Lab 3

- Điểm ước tính trước: **5/100**.
- Lỗi: chỉ có một đoạn PlantUML 2 lớp không thuộc yêu cầu Lab 3.
- Đã làm mới: C&C View có port và connector ghi giao thức (HTTP/REST, AMQP, SQL/TCP, file I/O), `TranscriptionWorker x N`; sequence có `autonumber`, activate/deactivate cân đối, sửa lỗi MQ deactivate trong mã mẫu, ACK sau khi lưu, polling, `alt` 3 nhánh (retry, DLQ); phân tích độ trễ dùng Little's Law, thread pool exhaustion, queue latency, back-pressure, eventual consistency; legend.
- Điểm ước tính sau: **94/100**.

### Lab 4

- Điểm ước tính trước: **70/100** (drivers 15/20 · so sánh 23/25 · sơ đồ 16/20 · ADR 16/20 · AI_LOG 0/15 vì file rỗng).
- Lỗi phát hiện:
  1. Q-01 để placeholder `[ĐIỀN TỪ LAB1_REPORT.md]`.
  2. Mục 1.3 ghi "driver AI bỏ sót: không phát hiện", thực tế bỏ sót BC-03 và driver cập nhật phác đồ.
  3. 9 mũi tên flowchart thiếu nhãn giao thức; nhánh "không tìm thấy" không nêu ngưỡng tương đồng.
  4. Link ADR-0002 hỏng (`truyxuat`).
  5. `context-pack.md` rỗng; AI_LOG rỗng; PoC sai đường dẫn.
- Đã sửa: điền số Lab 1; thêm F-05, C-05; thêm giao thức mọi mũi tên, `SIM_THRESHOLD`, render lại 2 ảnh; sửa link; viết context-pack; chuyển PoC, chạy lại khớp output.
- Điểm ước tính sau: **93/100** (+5 tùy chọn PoC). Bị trừ: mục 2.6 cần SV tự viết lại bằng lời; AI_LOG phiên A được dựng lại, không phải bản gốc.

### Lab 5

- Điểm ước tính trước: **68/100** (tactics 18/20 · C4 22/30 · sequence + deployment 13/15 · năng lực 15/20 · AI_LOG + ADR 0/15 vì cả hai rỗng).
- Lỗi phát hiện:
  1. ADR-0003 và AI_LOG là file rỗng dù báo cáo khẳng định có.
  2. Bản C4-PlantUML chưa từng biên dịch.
  3. Chọn lô 8 mà không đối chiếu TTFT; khi đối chiếu, lô 8 vượt 1,5 s (1,611 s), lô 4 đạt (1,420 s).
  4. Tham số circuit breaker để `[CẦN BỔ SUNG]`.
  5. Bảng tính không đúng tên `capacity.xlsx`, chưa có đối chiếu TTFT.
- Đã sửa: viết ADR-0003 (lô 4, 50 ms, có bảng số); biên dịch 3 file C4-PlantUML (0 lỗi) và nhúng ảnh; đổi kết luận ở Lab 5 và TRADEOFF_ANALYSIS; gán tham số breaker từ ASR-03; đổi tên bảng tính và thêm sheet `Đối chiếu TTFT` bằng công thức; thêm ADR-0005 cho ASR-03.
- Điểm ước tính sau: **94/100**. Bị trừ: tên tactic chưa đối chiếu giáo trình thật.
- Lưu ý bảng tính: ở lần rà soát 2, file đã được tính lại bằng LibreOffice (103 công thức, 0 lỗi), mở bằng bất kỳ trình xem nào cũng có giá trị.

## 3. Lab làm mới

### Lab 6 (làm mới hoàn toàn)

- Nội dung: 6 approaches; Utility Tree 11 lá (bảng + mindmap), có đủ 3 kịch bản bắt buộc; 4 bảng phân tích (H,H) + 3 câu hỏi khó; 9 điểm yếu (a đến i); 5 Risk Themes; Execution Governor (bảng + state machine + script chạy thật); Dockerfile non-root + lệnh `docker run` + bảng giải thích từng tham số; HITL, idempotency, least privilege, namespacing, audit log, xử lý nội dung không tin cậy; sơ đồ trước/sau; đoạn giải trình 388 từ (đếm bằng script); ADR-0004.
- Điểm ước tính hiện tại: **86/100** (Utility Tree 15 · phân tích 29 · guardrails 23 · so sánh người–AI 6/15 · báo cáo 13). Bị trừ do phần SV phải làm: kết quả thảo luận nhóm, phân vai, false positive thật từ lần chạy AI của nhóm, chạy thử sandbox. Sau khi SV hoàn thành ước tính **≥ 95**.

### Lab 7 (làm mới hoàn toàn)

- Nội dung: SAD đủ 12 mục arc42, mọi số có nguồn; Executive Summary; so sánh văn phong; ma trận truy vết ASR → ADR → thành phần → sơ đồ; LLMOps (lifecycle có người phê duyệt, rollback, audit log; trả lời 4 câu hỏi; script K-S chạy thật); ADR-0005, ADR-0006; `.markdownlint.jsonc`; workflow 3 bước; AI review (Phụ lục A); mẫu peer review (Phụ lục B); AI_LOG tổng hợp + phản tư.
- Điểm ước tính hiện tại: **80/100** (SAD 29 · LLMOps 19 · workflow 7/15 · nhiều đối tượng 13 · AI_LOG/phản tư/peer review 12/20). Bị trừ do phần SV phải làm: ảnh đỏ/xanh của GitHub Actions, link PR, ≥ 5 bình luận peer review, chi phí thực tế trong Executive Summary. Sau khi SV hoàn thành ước tính **≥ 93**.

## 4. Kiểm tra nhất quán toàn repo

| Kiểm tra | Kết quả |
| --- | --- |
| Tên thành phần Lab 2 → 7 | Khớp. Hai cặp viết khác (`APIGateway`/`API Gateway`, `MessageQueue`/`Message Queue`) do đề Lab 3 và quy ước C4, đã ghi ánh xạ trong Glossary của SAD. `DocumentParser` (Lab 4) khác `RecordParser` (Lab 2) có chủ đích |
| Số ASR Lab 1 | TTFT ≤ 1,5 s p95, truy xuất ≤ 200 ms, lỗi ≤ 1%, phát hiện ≤ 3 s, failover ≤ 5 s, audit log ≤ 1 s xuất hiện thống nhất ở context-pack, Lab 4, Lab 5, Lab 6, ADR-0001/0003/0005, SAD |
| Cấu hình batching | Thống nhất lô 4, 50 ms ở Lab 5, TRADEOFF_ANALYSIS, ADR-0003, SAD |
| Số liệu mồ côi | Các ngưỡng mới (Lab 6: 20 bước, 20.000 token, 120 s; Lab 7: 95%, 5%, 10%, canary) đều ghi là quyết định thiết kế trong ADR-0004/0006. Không có số chi phí nào được tự đặt |
| Render sơ đồ | PlantUML 1.2024.8: Lab 2 (3), Lab 3 (2), Lab 5 C4 (3), 0 lỗi. Mermaid CLI: Lab 4 (2), Lab 6 (4), Lab 7 (1), 0 lỗi; Lab 5 Mermaid đã render ở phiên trước. Đã mở và xem từng ảnh |
| markdownlint-cli2 (`MD013` tắt) | Pass, 0 lỗi (sau khi chuẩn hóa dòng phân cách bảng cho rule MD060 ở 8 file và sửa 1 lỗi MD036) |
| Kiểm tra cấu trúc ADR (cùng script với workflow) | Pass với 6 ADR; thử ADR demo thiếu `## Consequences` thì báo `::error ... Thiếu mục '## Consequences'`, exit 1 |
| Quét `sk-...` | Không phát hiện |
| Link tương đối trong `.md` | 0 link hỏng (kiểm tra bằng script) |
| Script | `cosine_demo.py`, `execution_governor.py`, `ks_drift.py` chạy được, output dán vào báo cáo |

## 5. Việc SV CẦN LÀM (không thể tự động hoặc không được giả lập)

- [ ] **Đối chiếu PDF Lab Manual v3** với từng deliverable (không có PDF trong phiên rà soát).
- [ ] **Điền thông tin cá nhân**: tìm `[SV CẦN LÀM: họ tên, MSSV]` trong README, Lab 1–7.
- [ ] **Xác nhận mọi mục `[SV xác nhận]` trong AI_LOG.md**, sửa nếu không đúng trải nghiệm của mình; bổ sung đoạn phản tư cá nhân.
- [ ] **Lab 4 mục 2.6**: viết lại đoạn giải thích pre-filter/post-filter bằng lời của mình (đề yêu cầu "bằng lời của mình").
- [ ] **Lab 4 cột "Nguồn"** và **ADR-0001, ADR-0002 mục hệ quả tiêu cực**: cột Nguồn và các hệ quả tiêu cực hiện do AI ghi. Đề yêu cầu ít nhất 1 hệ quả tiêu cực **do SV tự phân tích** trong mỗi ADR: thêm một ý của riêng nhóm và ghi rõ "(SV phân tích)".
- [ ] **Lab 5**: đối chiếu tên tactic với giáo trình ấn bản lớp dùng (ghi số trang); tự tính tay lại 2 dòng trong sheet `Kiểm tra thủ công` để có thể giải thích khi bị hỏi.
- [ ] **Lab 6, thảo luận nhóm**: điền bảng phân vai (mục 0), bảng 4 nhóm "chỉ nhóm / chỉ AI / cả hai / AI sai" (mục 7) và phần phản tư của nhóm. Chạy prompt phân tích trên công cụ AI của nhóm để lấy false positive thật, ghi vào AI_LOG.
- [ ] **Lab 6, chạy thử sandbox**: bật Docker Desktop, rồi:
  1. `docker build -t imrs-sandbox:1.0 lab6/sandbox`
  2. `echo 'import urllib.request; urllib.request.urlopen("http://example.com")' | sh lab6/sandbox/run_sandbox.sh` (kỳ vọng lỗi mạng)
  3. `echo 'print(open("/etc/shadow").read())' | sh lab6/sandbox/run_sandbox.sh` (kỳ vọng PermissionError)
  4. Dán output vào Lab 6 mục 6.2.
- [ ] **Lab 7, minh chứng workflow đỏ/xanh** (repo hiện chưa phải git repo, không có `gh`, nên agent không tạo được PR):
  1. Đưa thư mục lên GitHub (`git init`, `git add .`, `git commit`, `git remote add origin <url>`, `git push -u origin main`).
  2. Vào tab Actions, chờ `docs-check` chạy xanh trên `main`, chụp ảnh.
  3. `git checkout -b demo/adr-missing-consequences`; tạo `adr/0007-demo-thieu-consequences.md` có `## Status`, `## Context`, `## Decision` nhưng **không** có `## Consequences`; commit, push, mở Pull Request.
  4. Chụp ảnh workflow đỏ (bước "Kiểm tra cấu trúc ADR" báo `Thiếu mục '## Consequences'`).
  5. Thêm mục `## Consequences` vào file đó (hoặc xóa file), push lại, chụp ảnh xanh.
  6. Lưu ảnh vào `docs/images/`, nhúng vào SAD (cuối mục 8 hoặc một phụ lục mới), ghi link PR. Đóng PR mà không merge.
- [ ] **Lab 7, peer review**: mời nhóm khác viết ≥ 5 bình luận vào bảng Phụ lục B của SAD; điền bảng "lỗi peer phát hiện mà AI bỏ sót".
- [ ] **Lab 7, Executive Summary**: điền báo giá phần cứng và chi phí nhân công thực tế, xác nhận kế hoạch 4 tháng; kiểm tra tên API MLflow (`set_registered_model_alias`) cho phiên bản sẽ dùng; xác nhận golden set (ADR-0006) với giảng viên.
- [ ] **ADR-0005**: kiểm tra giả định "GPU thứ hai vượt ngân sách" bằng báo giá thực tế.
- [ ] **SAD**: đọc lại, thêm chú thích `<!-- SV sửa: ... -->` tại câu nhóm tự sửa (các chú thích hiện có là `Rà soát (AI)`, không phải của SV).

## 6. Rà soát lần 2 (2026-12-08, có đối chiếu PDF đề)

Lần rà soát 1 (phiên B) không có file PDF đề nên chấm theo checklist trong prompt. Lần 2 đối chiếu từng deliverable và rubric với PDF `SAD-Lab-Manual-v3.pdf`, sửa trực tiếp các lỗi sau:

| # | Lab | Lỗi | Đã sửa |
| --- | --- | --- | --- |
| 1 | 6 | Bối cảnh CAAN lệch đề: thiếu `DrugInteractionAgent`, ví dụ yêu cầu bị đổi thành "vẽ biểu đồ đường huyết", tên `OrchestratorAgent` không khớp | Viết lại bối cảnh theo đề; sơ đồ trước/sau (render lại); thêm lá SF3, điểm yếu j, guardrail "kết quả có cấu trúc, fail-safe"; cập nhật ADR-0004 và SAD |
| 2 | 5 | Tactic cache ghi sai tên ("Maintain Multiple Copies of Computations") | Đổi thành *Maintain Multiple Copies of Data* (đúng giáo trình và ví dụ của đề) |
| 3 | 5 | Báo cáo ghi hai giả định thời gian lô "cùng kết luận", nhưng với nội suy tuyến tính B = 8 vẫn đạt TTFT | Sửa Lab 5, TRADEOFF_ANALYSIS, ADR-0003: B = 4 được chọn vì đạt TTFT dưới **cả hai** giả định; thêm dòng đối chiếu vào bảng tính |
| 4 | 5 | `capacity.xlsx` không có giá trị tính sẵn | Tính lại bằng LibreOffice: 103 công thức, 0 lỗi |
| 5 | 5 | Báo cáo trình bày Mermaid như bản chính, trong khi đề yêu cầu C4-PlantUML | Ghi rõ ảnh C4-PlantUML là bản chính |
| 6 | 4 | V3 diễn đạt mạnh hơn nguồn Qdrant; V2 dẫn bản sao tài liệu | V3 "Đúng một phần"; V2 dẫn README gốc pgvector (đã mở và đối chiếu) |
| 7 | 4, 5, 7 | Hai `ResponseCache` khác vị trí, khác khóa giữa Lab 4 và Lab 5 | Ghi rõ hai mức cache ở Lab 4, SAD mục 5.3, Glossary |
| 8 | 7 | Workflow dùng action khác mẫu đề | Viết lại đúng mẫu đề (`Docs Quality Check`, `npx markdownlint-cli2`, cùng 3 bước), chạy thử cục bộ: lint 0 lỗi, ADR pass, không có `sk-` |
| 9 | 7 | SAD gắn nhãn `SV sửa` cho chỗ AI sửa; sơ đồ LLMOps chỉ có ảnh | Đổi nhãn thành `Rà soát (AI)`; nhúng mã Mermaid LLMOps để GitHub hiển thị |
| 10 | 2 | Liên kết Patient–AILog chưa được giải thích; còn ảnh Mermaid cũ | Thêm đoạn giải thích liên kết gián tiếp qua MedicalRecord; xóa ảnh cũ và thư mục `out/` |
| 11 | 1 | Câu "Bản cũ gộp..." nằm trong phần nội dung nộp | Xóa |

Các mục trên đã ghi vào AI_LOG (phiên C). Kiểm tra cuối: markdownlint 0 lỗi trên 18 file, mọi ADR có đủ 4 mục bắt buộc, không có chuỗi `sk-...`, 3 sơ đồ Lab 6 render lại không lỗi và đã xem ảnh.

### 6.1 Rà soát ảnh sơ đồ (bổ sung)

| # | Vấn đề | Đã sửa |
| --- | --- | --- |
| 1 | Ảnh PNG mờ khi phóng to (sơ đồ ngang như luồng RAG, LLMOps bị ép còn 1568 px ngang) | 12 sơ đồ Mermaid xuất lại thành SVG (vector), Markdown nhúng SVG |
| 2 | Trên GitHub mỗi sơ đồ Mermaid hiện 2 lần (khối `mermaid` tự vẽ + ảnh); sơ đồ C4 hiện 3 lần (thêm bản Mermaid song song với bản PlantUML) | Lab 5: bỏ bản C4 Mermaid, chỉ giữ C4-PlantUML (mã + 1 ảnh). Lab 4, 5, 6: mã Mermaid để trong khối `text`. SAD: bỏ khối mermaid LLMOps, giữ 1 ảnh |
| 3 | 12 file ảnh không được dùng ở đâu (bản trùng) | Đã xóa; xóa luôn `lab5/diagrams/alt_mermaid_c4_native/` và mã C4 Mermaid |
| 4 | Sơ đồ luồng RAG: nhãn bước 4 và 11 (ResponseCache) hơi đè nhau | Chưa sửa, ghi vào prompt phiên D |
| 5 | 8 sơ đồ PlantUML vẫn là PNG | Chưa có công cụ PlantUML trong phiên này; hướng dẫn ở `docs/PLANTUML_SVG.md` |

### 6.2 Rà soát ảnh sơ đồ (phiên D)

Mỗi ảnh được mở bằng Edge headless (chụp màn hình SVG ở 100%) và xem trực tiếp, không chỉ kiểm tra lệnh render chạy không lỗi. Tiêu chí: không có khung "Syntax error", tiếng Việt có dấu đúng, nhãn không đè nhau và không bị cắt, nội dung và tên thành phần khớp phần chữ, có legend ở nơi đề yêu cầu.

| Sơ đồ | File ảnh | Kết quả | Đã sửa gì |
| --- | --- | --- | --- |
| Layered View (Lab 2) | `lab2/images/layered_view.svg` | Đạt | PNG → SVG (PlantUML 1.2026.10). Legend ở Lab 2 mục 4 |
| Class RecordParser (Lab 2) | `lab2/images/class_recordparser.svg` | Đạt | PNG → SVG |
| Data Model (Lab 2) | `lab2/images/data_model.svg` | Đạt | PNG → SVG |
| C&C View (Lab 3) | `lab3/images/cc_view.svg` | Đạt | PNG → SVG. Legend ở Lab 3 mục 4 |
| Sequence ghi âm (Lab 3) | `lab3/images/sequence_transcription.svg` | Đạt | PNG → SVG |
| C4 L1 Context (Lab 5) | `lab5/images/plantuml/c4_level1_context.svg` | Đạt | PNG → SVG. Legend C4 có ô "▯" trước nhãn (có cả ở PNG cũ, do C4-PlantUML) |
| C4 L2 Container (Lab 5) | `lab5/images/plantuml/c4_level2_container.svg` | Đạt | PNG → SVG |
| C4 L3 LLM Gateway (Lab 5) | `lab5/images/plantuml/c4_level3_component_llm_gateway.svg` | Đạt | PNG → SVG |
| Luồng RAG (Lab 4) | `lab4/images/rag-flow.svg` | Lỗi → đã sửa | Nhãn bước 4 và 11 đè nhau: gộp thành mũi tên hai chiều "4/11. tra, lưu cache (khóa: vai trò + câu hỏi), RESP (Redis)"; sửa cả `.mmd` và mã trong Lab 4 |
| Sequence RAG (Lab 4) | `lab4/images/rag-sequence.svg` | Đạt | Xuất lại với phông cố định |
| Sequence Circuit Breaker (Lab 5) | `lab5/images/seq_circuit_breaker_failure.svg` | Đạt | Xuất lại với phông cố định |
| Deployment View (Lab 5) | `lab5/images/deployment_view.svg` | Lỗi → đã sửa | Chữ bị cắt ("Interne", "bác s"): xuất lại với phông Arial |
| Trước guardrails (Lab 6) | `lab6/images/before.svg` | Đạt | Xuất lại với phông cố định |
| Sau guardrails (Lab 6) | `lab6/images/after.svg` | Đạt | Xuất lại với phông cố định |
| Utility Tree (Lab 6) | `lab6/images/utility_tree.svg` | Lỗi → đã sửa | Chữ bị cắt ("Modifiabilit", "Reliabilit", "Auditabilit"): xuất lại với phông Arial |
| State machine Governor (Lab 6) | `lab6/images/governor_state.svg` | Lỗi → đã sửa | Hai cặp nhãn đè nhau ("tool lỗi tạm thời"/"thử lại thành công", "tool ghi"/"bác sĩ xác nhận"): xuất lại, bố cục mới không đè |
| Vòng đời LLMOps (Lab 7) | `docs/images/llmops_lifecycle.svg` | Lỗi → đã sửa | Chữ bị cắt ("từ chố", "triển kha", "K-!"): xuất lại với phông Arial |

Nguyên nhân chữ bị cắt: Mermaid đo độ rộng chữ bằng phông của máy render rồi ghi cố định vào SVG; xem trên máy có phông khác thì chữ tràn khung. Đã thêm `docs/src/mermaid-config.json` (phông Arial, Linux có Liberation Sans cùng số đo) và ghi lệnh `mmdc -c docs/src/mermaid-config.json` vào README.

Kiểm kê sau khi sửa (script quét mọi file `.md`): 0 khối `mermaid`, không file nào hiển thị một ảnh hai lần, 0 ảnh không được dùng, 0 link tương đối hỏng. Mã sơ đồ trong 16 khối của các file `.md` trùng khớp từng ký tự với file `.puml`/`.mmd` tương ứng.

## 7. Hoàn thiện Lab 7 (phiên D)

Ngày 2026-12-08, Claude Code (VS Code), theo hai prompt "Hoàn thiện Lab 7" và "Hoàn tất trước khi nộp" do SV cung cấp.

Đã làm:

- Đưa repo lên GitHub (`Vincent-Nguyen2005/imrs-architecture`, nhánh `main`), commit nối tiếp commit khởi tạo có sẵn, không force-push.
- 8 sơ đồ PlantUML xuất SVG; 9 sơ đồ Mermaid xuất lại với phông cố định; sửa nhãn đè ở luồng RAG và chữ bị cắt ở 4 sơ đồ (mục 6.2).
- SAD: bảng chi phí ước tính tách giả định G1–G6 (tổng 12.880 USD, chờ SV xác nhận); mục 8.5 Docs-as-code.
- Lab 6: lần chạy red-team bằng prompt đúng mẫu đề cho S1, R1 (`lab6/ai_redteam_run.md`), 5 false positive thật thay cho ví dụ minh họa ở mục 7; bảng phân vai dạng chỉ điền tên.
- `docs/PEER_REVIEW_GUIDE.md`, `docs/PEER_REVIEW_REQUEST.txt`, `docs/SV_CHECKLIST.md` (tổng khoảng 6 giờ 40 phút việc SV còn phải làm).
- Đẩy nhánh `demo/adr-missing-consequences` (ADR-0007 thiếu `## Consequences`, chỉ có trên nhánh demo) và nhánh `review-base` (trỏ commit khởi tạo, dùng làm base cho PR review để mọi dòng đều bình luận được).

Chưa làm được và lý do:

- **Chưa có PR và lần chạy đỏ/xanh**: `gh` chưa đăng nhập trên máy, nên agent không mở PR và không đọc được kết quả Actions. Agent không ghi "workflow đã chạy xanh" khi chưa thấy kết quả.
- **Chưa có ảnh CI**: repo thực tế để private (trang repo trả 404 khi chưa đăng nhập), trình duyệt headless không xem được trang Actions. Không chèn ảnh thay thế.
- **Phụ lục B (peer review)** vẫn trống: chưa có bình luận thật.

Link: repo <https://github.com/Vincent-Nguyen2005/imrs-architecture>. Link PR demo, PR review, lần chạy đỏ, lần chạy xanh: xem mục 8.

## 8. Phiên D – hoàn tất bài cá nhân

Ngày 2026-12-08. SV xác nhận bài làm cá nhân, `gh` đã đăng nhập, repo chuyển sang public.

Đã làm:

- Chuyển bài sang dạng cá nhân: bỏ bảng phân vai Lab 6, đổi "nhóm" thành "sinh viên" ở chỗ nói về người làm bài (không đổi trích dẫn đề và đội phát triển giả định trong bảng chi phí).
- Đưa phần SV tự viết vào bài, chỉ chép nguyên văn: Lab 4 mục 2.6; 1 hệ quả tiêu cực "(SV phân tích)" ở ADR-0001 và ADR-0002; Lab 6 mục 1.1 (nhận định trước khi hỏi AI) và câu phản tư. Bảng mục 7 Lab 6: Chỉ SV = không có; Cả hai = a, d; Chỉ AI = b, c, e, f, g, h, i, j; giữ 5 false positive thật.
- Demo workflow đỏ → xanh qua PR, chụp ảnh trang Actions công khai, nhúng vào SAD mục 8.5.
- Mở PR review (base `review-base`). Phụ lục B ghi trung thực "chưa có peer review tại thời điểm nộp"; không tạo bình luận.
- `docs/SV_CHECKLIST.md` còn 3 việc bắt buộc (khoảng 30 phút).

| Mục | Link |
| --- | --- |
| Repo | <https://github.com/Vincent-Nguyen2005/imrs-architecture> |
| PR demo (không merge) | <https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/1> |
| Run đỏ (`failure`, "Thiếu mục ## Consequences") | <https://github.com/Vincent-Nguyen2005/imrs-architecture/actions/runs/48095255202> |
| Run xanh trên PR demo (`success`) | <https://github.com/Vincent-Nguyen2005/imrs-architecture/actions/runs/48095578178> |
| Run xanh trên `main` (commit `36ed9bf`) | <https://github.com/Vincent-Nguyen2005/imrs-architecture/actions/runs/48095124533> |
| PR review (không merge) | <https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/2> |
