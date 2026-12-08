# ADR-0001: Chọn kho lưu trữ vector cho phân hệ RAG

<!-- Nguồn: AI nháp (Claude); SV đọc, kiểm chứng và bổ sung 1 hệ quả tiêu cực tự phân tích. -->

## Status

Accepted (2026-11-07)

## Context

Phân hệ Trợ lý tra cứu phác đồ cần một kho vector cho khoảng 5.000 tài liệu PDF nội bộ, gồm hai loại tài liệu có quyền đọc khác nhau (phác đồ chuyên môn chỉ dành cho bác sĩ, hướng dẫn dành cho bệnh nhân).

Các driver liên quan (xem bảng trong LAB4_RAG_DESIGN.md mục 1):

- Q-01: TTFT ≤ 1,5 s (p95) và truy xuất tài liệu ≤ 200 ms (p95) khi có 100 kết nối đồng thời (Lab 1, ASR-01).
- Q-02: phân quyền truy xuất theo vai trò, thực thi phía máy chủ.
- Q-04: có thể thay mô hình embedding.
- C-01: dữ liệu không rời mạng nội bộ bệnh viện (ràng buộc PII).
- C-03, C-04: ngân sách 15.000 USD và thời hạn 4 tháng.

Hạ tầng hiện có: PostgreSQL (Lab 2) và 1 GPU RTX 4090. Lab 2 đã đặt PostgreSQL và Qdrant ở Database Layer, truy cập qua RelationalDBConnector và VectorDBConnector.

Quyết định này phụ thuộc quyết định D2 (embedding chạy nội bộ, xem LAB4_RAG_DESIGN.md mục 2.2) và liên quan chặt tới ADR-0002 (cơ chế phân quyền).

## Decision

Dùng Qdrant tự triển khai bên trong mạng nội bộ bệnh viện làm VectorStore cho phân hệ RAG.

Phạm vi áp dụng:

- Một collection cho kho phác đồ và hướng dẫn, mỗi điểm mang metadata allowed_role (xem ADR-0002).
- Tạo payload index cho allowed_role trước khi nạp dữ liệu.
- Ứng dụng chỉ truy cập Qdrant qua VectorDBConnector, để có thể thay kho vector mà không sửa QueryOrchestrator.
- PostgreSQL tiếp tục lưu dữ liệu quan hệ (ví dụ AILog), không lưu vector của kho phác đồ.

## Alternatives Considered

pgvector trên PostgreSQL sẵn có: bị loại ở vòng này, không phải vì thiếu khả năng lọc (pgvector là SQL nên hỗ trợ WHERE). Lý do loại:

- Với chỉ mục xấp xỉ, bộ lọc mặc định được áp dụng sau khi quét chỉ mục nên truy vấn có thể trả ít hơn k kết quả. Từ pgvector 0.8.0 có iterative index scan để giảm vấn đề này, nhưng cần cấu hình và chưa được đo trên dữ liệu IMRS.
- Dùng chung PostgreSQL với dữ liệu quan hệ có thể gây tranh chấp tài nguyên (giả định, chưa đo).
- Lab 2 đã đặt Qdrant trong Database Layer, nên chọn Qdrant giữ nhất quán thiết kế.

Đây là lựa chọn gần ngang. Nhờ VectorDBConnector, quyết định có thể đảo lại nếu benchmark cho thấy pgvector đủ đáp ứng và giảm được chi phí vận hành.

Dịch vụ vector DB đám mây được quản lý: bị loại vì vi phạm ràng buộc C-01. Vector và metadata đi kèm (có thể chứa đoạn văn bản tài liệu) sẽ nằm ngoài mạng nội bộ bệnh viện.

## Consequences

Hệ quả tích cực:

- Dữ liệu ở lại trong mạng nội bộ, thỏa mãn C-01.
- Bộ lọc theo allowed_role được áp dụng ngay trong lúc tìm kiếm (filterable HNSW), phù hợp Q-02.
- Không phát sinh phí dịch vụ đám mây (chi phí phần cứng và nhân công vận hành vẫn có, chưa ước lượng).

Hệ quả tiêu cực và rủi ro:

- Thêm một dịch vụ cần cài đặt, sao lưu và giám sát trong quỹ thời gian 4 tháng, trong khi pgvector không đòi hỏi thêm dịch vụ. (AI đề xuất, SV đã đọc và giữ lại)
- Metadata allowed_role nằm ở Qdrant, còn chính sách quyền nằm ở AccessPolicy: hai nơi có thể lệch nhau, gây lộ hoặc ẩn nhầm tài liệu. (AI đề xuất, SV đã đọc và giữ lại)
- Nếu tạo payload index sau khi đã nạp dữ liệu thì phải dựng lại HNSW mới hưởng được bộ lọc tối ưu. (AI đề xuất, SV đã đọc và giữ lại)
- Đổi mô hình embedding đồng nghĩa phải tạo collection mới và nạp lại toàn bộ tài liệu. (AI đề xuất, SV đã đọc và giữ lại)
- Chưa có số đo hiệu năng trên dữ liệu IMRS, nên mức đáp ứng Q-01 vẫn là giả định. (AI đề xuất, SV đã đọc và giữ lại)
- Tự triển khai Qdrant tạo thêm gánh nặng vận hành và bảo mật hạ tầng: phải tự cài đặt, sao lưu, cập nhật bản vá, giám sát và tự lo phân quyền truy cập cho thêm một dịch vụ. (SV phân tích)

Việc cần làm tiếp theo:

- Benchmark trên dữ liệu giả lập (không dùng dữ liệu bệnh nhân thật).
- Cập nhật Layered View của Lab 2 nếu thêm AccessPolicy và AuditLogger.
- Ghi quyết định D2 (embedding) thành ADR riêng nếu giảng viên yêu cầu.
