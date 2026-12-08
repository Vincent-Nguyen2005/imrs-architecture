# IMRS Architecture - CMU-SE 403 (SAD Lab 1 đến Lab 7)

Kiến trúc của **Intelligent Medical Record System (IMRS)**: bác sĩ tải bệnh án PDF/ảnh đơn thuốc, hệ thống trích xuất thực thể y khoa và cung cấp trợ lý hỏi đáp phác đồ dùng RAG, chạy hoàn toàn trong mạng nội bộ bệnh viện.

- Sinh viên/Nhóm: [SV CẦN LÀM: họ tên, MSSV, vai trò]
- Tài liệu tổng hợp: [docs/SAD.md](docs/SAD.md) (arc42, có Executive Summary)
- Báo cáo rà soát và việc còn lại: [REVIEW_REPORT.md](REVIEW_REPORT.md)

## Mục lục

| Lab | Nội dung | Deliverable |
| --- | --- | --- |
| 1 | Ràng buộc và 3 ASR | [lab1/LAB1_REPORT.md](lab1/LAB1_REPORT.md) |
| 2 | Layered View, Class Diagram, Data Model (PlantUML) | [lab2/LAB2_DIAGRAMS.md](lab2/LAB2_DIAGRAMS.md) |
| 3 | C&C View, Sequence Diagram, phân tích sync/async | [lab3/LAB3_DYNAMIC.md](lab3/LAB3_DYNAMIC.md) |
| 4 | Phân hệ RAG, drivers, so sánh D1–D3 | [lab4/LAB4_RAG_DESIGN.md](lab4/LAB4_RAG_DESIGN.md), [context-pack.md](context-pack.md) |
| 5 | Tactics, C4 L1–L3, Circuit Breaker, Deployment, năng lực | [lab5/LAB5_C4_SERVING.md](lab5/LAB5_C4_SERVING.md), [lab5/capacity.xlsx](lab5/capacity.xlsx) |
| 6 | ATAM rút gọn cho hệ đa tác nhân, guardrails | [lab6/LAB6_EVALUATION_REPORT.md](lab6/LAB6_EVALUATION_REPORT.md), [lab6/sandbox/Dockerfile](lab6/sandbox/Dockerfile) |
| 7 | SAD arc42, LLMOps, docs-as-code | [docs/SAD.md](docs/SAD.md), [.github/workflows/docs-check.yml](.github/workflows/docs-check.yml) |
| 4–7 | Nhật ký AI và phản tư | [AI_LOG.md](AI_LOG.md) |

## ADR

| ADR | Quyết định |
| --- | --- |
| [0001](adr/0001-chon-vector-store.md) | Chọn vector store (Qdrant tự triển khai) |
| [0002](adr/0002-co-che-phan-quyen-truy-xuat.md) | Cơ chế phân quyền truy xuất (pre-filter) |
| [0003](adr/0003-cau-hinh-dynamic-batching.md) | Cấu hình dynamic batching (lô 4, 50 ms) |
| [0004](adr/0004-guardrails-cho-he-da-tac-nhan.md) | Guardrails cho hệ đa tác nhân |
| [0005](adr/0005-circuit-breaker-va-fallback-llm.md) | Circuit breaker và fallback LLM (ASR-03) |
| [0006](adr/0006-nguong-llmops-va-golden-set.md) | Ngưỡng LLMOps, golden set, drift |

Ghi chú tên file: đề in tên ADR-0002 bị ngắt dòng thành "truyxuat". Repo dùng `0002-co-che-phan-quyen-truy-xuat.md` (có gạch nối) và mọi link đã trỏ đúng tên này.

## Ảnh sơ đồ

Quy tắc: mỗi sơ đồ chỉ hiển thị **một lần** trong mỗi tài liệu (SAD được dẫn lại ảnh của các Lab, mỗi ảnh một lần). Sơ đồ Mermaid dùng ảnh SVG (vector), xuất bằng `mmdc -c docs/src/mermaid-config.json` (cố định phông Arial để chữ không bị cắt khi xem ở máy khác); mã nguồn Mermaid để trong khối `text` để GitHub không vẽ lặp. Sơ đồ PlantUML (Lab 2, 3, 5) cũng dùng ảnh SVG, xuất bằng PlantUML 1.2026.10; cách xuất lại xem [docs/PLANTUML_SVG.md](docs/PLANTUML_SVG.md).

## Kiểm tra cục bộ

```sh
npx --yes markdownlint-cli2 "**/*.md"                      # dùng .markdownlint.jsonc (MD013 tắt)
java -jar plantuml.jar -charset UTF-8 -tsvg lab2/src/*.puml -o ../images # render PlantUML ra SVG
npx -p @mermaid-js/mermaid-cli mmdc -c docs/src/mermaid-config.json -i lab6/src/after.mmd -o lab6/images/after.svg -b white
PYTHONIOENCODING=utf-8 python lab4/poc/cosine_demo.py
python lab6/governor/execution_governor.py
python docs/llmops/ks_drift.py                              # cần scipy
```

Mọi dữ liệu bệnh nhân trong repo là dữ liệu giả lập.
