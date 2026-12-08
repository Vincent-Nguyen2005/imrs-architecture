# LAB 4: Phân tích và thiết kế phân hệ RAG, ghi quyết định kiến trúc bằng ADR

- Môn học: CMU-SE 403, Kiến trúc và Thiết kế phần mềm (tích hợp AI/ML)
- Sinh viên: [SV CẦN LÀM: họ tên, MSSV]
- Hệ thống: Intelligent Medical Record System (IMRS), tính năng Trợ lý tra cứu phác đồ
- Công cụ AI: Claude (nháp, kiểm chứng sơ bộ qua tìm kiếm web, render Mermaid bằng Mermaid CLI)
- Ngày lập: 2026-11-07

## 0. Minh bạch về phần AI và phần sinh viên

Báo cáo này do AI soạn nháp theo đúng cấu trúc đề bài. Theo nguyên tắc "con người quyết định", sinh viên phải đọc, kiểm chứng và chịu trách nhiệm về mọi nội dung nộp. Các điểm sau không thể do AI làm thay và được đánh dấu rõ trong báo cáo:

- Cột "Nguồn" của bảng drivers và các cột "Đánh giá của SV", "Chỉnh sửa" trong AI_LOG.md phải phản ánh đúng việc sinh viên đã làm.
- Mỗi ADR (ADR-0001, ADR-0002) có 1 hệ quả tiêu cực do sinh viên tự phân tích, đánh dấu "(SV phân tích)"; các hệ quả còn lại do AI đề xuất, sinh viên đã đọc và giữ lại.
- Các giá trị đo lường lấy từ [Lab 1, mục 3.4](../lab1/LAB1_REPORT.md): TTFT ≤ 1,5 s (p95), truy xuất ≤ 200 ms (p95), lỗi ≤ 1%. Báo cáo không tự đặt số mới.

<!-- Rà soát: bản cũ để placeholder [ĐIỀN TỪ LAB1_REPORT.md] cho ngưỡng TTFT dù Lab 1 đã có số → đã điền số từ Lab 1 (sau khi Lab 1 được bổ sung chỉ số). -->

Số liệu dùng trong báo cáo: lấy từ đề bài (khoảng 5.000 tài liệu PDF, 100 kết nối đồng thời, 1 GPU RTX 4090 24GB VRAM, ngân sách 15.000 USD, thời hạn 4 tháng) hoặc từ ASR của Lab 1.

## 1. Nhiệm vụ 1: Architectural Drivers của phân hệ RAG

### 1.1 Prompt đã dùng

```text
[VAI TRÒ] Bạn là kiến trúc sư phần mềm cho hệ thống y tế có tích hợp AI.
[BỐI CẢNH] <nội dung context-pack.md>
 Tính năng mới: Trợ lý tra cứu phác đồ dùng kiến trúc RAG trên kho 5.000 PDF nội bộ.
[NHIỆM VỤ] Liệt kê các Architectural Drivers của phân hệ RAG, chia 3 nhóm:
 yêu cầu chức năng chính, thuộc tính chất lượng (ASR), ràng buộc.
[ĐỊNH DẠNG] Bảng Markdown: | Mã | Nhóm | Mô tả | Liên quan ASR/ràng buộc nào của Lab 1 | Mức ưu tiên |
[TIÊU CHÍ] Không tự đặt ra con số hiệu năng mới; chỉ dùng số liệu có trong bối cảnh.
```

### 1.2 Bảng Architectural Drivers

| Mã | Nhóm | Mô tả | Liên quan Lab 1 | Ưu tiên | Nguồn |
| --- | --- | --- | --- | --- | --- |
| F-01 | Chức năng | Bác sĩ hỏi bằng ngôn ngữ tự nhiên; hệ thống tìm các đoạn phác đồ liên quan trong kho khoảng 5.000 PDF và LLM tổng hợp câu trả lời có trích dẫn nguồn | Bối cảnh Lab 1 (chat hỏi đáp phác đồ) | Cao | AI đề xuất – giữ nguyên |
| F-02 | Chức năng | Luồng nạp tri thức: tải tài liệu, trích xuất văn bản, chunking, embedding, lưu vector kèm metadata | Bối cảnh Lab 4 | Cao | AI đề xuất – giữ nguyên |
| F-03 | Chức năng | Kho có hai loại tài liệu (phác đồ chuyên môn chỉ bác sĩ; hướng dẫn cho bệnh nhân); mỗi đoạn mang metadata allowed_role | Kịch bản 2 (Security) | Cao | AI đề xuất – giữ nguyên |
| F-04 | Chức năng | Khi không tìm thấy tài liệu phù hợp, hệ thống thông báo rõ thay vì để LLM tự suy đoán | Không có trực tiếp trong Lab 1 | Trung bình | AI đề xuất – giữ nguyên |
| Q-01 | Performance | TTFT ≤ 1,5 s (p95) khi có 100 kết nối đồng thời; bước truy xuất (embedding + tìm kiếm vector có lọc quyền) ≤ 200 ms (p95) là một phần của ngân sách TTFT | ASR-01 (M-PERF-1, M-PERF-2) | Cao | AI đề xuất – SV sửa |
| Q-02 | Security | Phân quyền truy xuất tài liệu theo vai trò, thực thi phía máy chủ trước khi nội dung vào ngữ cảnh LLM (Authorize Actors) | Kịch bản 2 (Security) | Cao | AI đề xuất – giữ nguyên |
| Q-03 | Security | Che thông tin định danh (PII) trước khi gửi ngữ cảnh sang LLM; phát hiện, ngăn chặn và ghi nhật ký bảo mật các truy vấn trái phép | Kịch bản 2 và ràng buộc PII | Cao | AI đề xuất – giữ nguyên |
| Q-04 | Modifiability | Thay thế được mô hình embedding mà không sửa QueryOrchestrator; việc đổi mô hình chỉ ảnh hưởng EmbeddingService và chỉ mục vector | Không có ASR Modifiability ở Lab 1 | Trung bình | AI đề xuất – giữ nguyên |
| Q-05 | Availability | Khi LLM nội bộ mất kết nối, phân hệ RAG không làm sập ứng dụng chính và chuyển sang mô hình dự phòng | Kịch bản 3 (Availability) | Cao | AI đề xuất – giữ nguyên |
| Q-06 | Auditability | Ghi lại truy vấn, vai trò và nguồn trích dẫn để truy vết (bảng AILog ở Lab 2) | Kịch bản 2 (ghi nhật ký bảo mật) | Trung bình | AI đề xuất – giữ nguyên |
| C-01 | Ràng buộc | Dữ liệu y tế và nội dung tài liệu không được gửi ra ngoài mạng internet của bệnh viện (luật an toàn dữ liệu y tế quốc gia, PII) | Ràng buộc PII | Cao | AI đề xuất – giữ nguyên |
| C-02 | Ràng buộc | Một GPU RTX 4090 (24GB VRAM) là tài nguyên hữu hạn, phục vụ LLM và có thể cả embedding nội bộ | Ràng buộc kỹ thuật (GPU) | Cao | AI đề xuất – giữ nguyên |
| C-03 | Ràng buộc | Ngân sách dự án tối đa 15.000 USD | Ràng buộc kinh doanh | Cao | AI đề xuất – giữ nguyên |
| C-04 | Ràng buộc | Hoàn thành và kiểm thử lâm sàng trong 4 tháng | BC-02 | Cao | AI đề xuất – giữ nguyên |
| F-05 | Chức năng | Phác đồ được cập nhật định kỳ: khi có phiên bản mới, đoạn của phiên bản cũ phải bị gỡ khỏi chỉ mục để LLM không trích dẫn phác đồ hết hiệu lực | Không có trực tiếp ở Lab 1; suy ra từ an toàn người bệnh | Cao | SV bổ sung |
| C-05 | Ràng buộc | Kịp mốc đánh giá chuẩn quốc tế: cần nhật ký truy vấn và nguồn trích dẫn đủ để trình hội đồng | BC-03 | Trung bình | SV bổ sung |

<!-- Rà soát: thêm F-05, C-05 (driver AI bỏ sót), điền số Q-01 từ Lab 1, đổi cột Nguồn của Q-01. -->

Lưu ý khi nộp: cột "Nguồn" được cập nhật trong lần rà soát này (Q-01 có số từ Lab 1; F-05, C-05 bổ sung) [SV xác nhận]. Sinh viên phải đổi theo thực tế: dòng nào sinh viên sửa thì ghi "AI đề xuất – SV sửa", dòng sinh viên tự thêm thì ghi "SV bổ sung". Mức ưu tiên là đề xuất của AI, cần sinh viên hiệu chỉnh theo bối cảnh bệnh viện.

### 1.3 Đối chiếu từng dòng với Lab 1

Driver AI bỏ sót (phát hiện khi đối chiếu với LAB1_REPORT.md đã rà soát):

- **F-05 cập nhật/thu hồi phác đồ cũ**: AI chỉ mô tả luồng nạp tài liệu một chiều, không nghĩ tới việc phác đồ hết hiệu lực vẫn nằm trong chỉ mục. Trong bệnh viện, trích dẫn phác đồ cũ là rủi ro an toàn người bệnh.
- **C-05 mốc đánh giá chuẩn quốc tế (BC-03)**: Lab 1 có ràng buộc này nhưng bảng của AI chỉ ánh xạ 4 ràng buộc (C-01 đến C-04), bỏ qua BC-03.
- Bản nháp đầu của AI để ngưỡng TTFT ở dạng placeholder thay vì đọc Lab 1, nên Q-01 không kiểm chứng được.

Driver AI tự suy diễn, không có căn cứ trực tiếp trong Lab 1 (sinh viên cần xác nhận hoặc bỏ):

- F-04: xuất phát từ danh sách kiểm tra Sequence Diagram của Lab 4 (nhánh không tìm thấy tài liệu), không phải từ Lab 1.
- Q-04: xuất phát từ yêu cầu bắt buộc của Nhiệm vụ 1 Lab 4. Lab 1 không có ASR Modifiability.
- Q-06: suy ra từ cụm "ghi nhật ký bảo mật" ở Kịch bản 2 và bảng AILog của Lab 2.
- C-02, vế "có thể cả embedding nội bộ": đây là suy luận từ quyết định D2, không phải dữ kiện Lab 1.

Driver diễn đạt sai hoặc lệch: không phát hiện sai nghĩa. Lưu ý thuật ngữ: Lab 1 viết "mô hình backup ngoại tuyến", Lab 5 viết "mô hình dự phòng nhỏ hơn". Báo cáo dùng "mô hình dự phòng" cho nhất quán; sinh viên xác nhận.

Số liệu tự đặt: không có. Mọi ngưỡng lấy từ Lab 1, mục 3.4.

## 2. Nhiệm vụ 2: So sánh phương án thiết kế và kiểm chứng

Các ký hiệu [V1] đến [V7] trỏ tới bảng kiểm chứng ở mục 2.4. Ô ghi "giả định" hoặc "chưa đo" nghĩa là chưa có số đo trên dữ liệu IMRS.

### 2.1 D1: Kho lưu trữ vector

| Tiêu chí (driver) | Qdrant tự triển khai | pgvector trên PostgreSQL sẵn có | Vector DB đám mây (managed) |
| --- | --- | --- | --- |
| Độ trễ (Q-01) | Điều kiện lọc được áp dụng trong lúc duyệt đồ thị HNSW [V1]. Chưa đo trên IMRS | Có chỉ mục HNSW và IVFFlat; với chỉ mục xấp xỉ, lọc áp dụng sau khi quét chỉ mục, cần bật iterative scan (từ 0.8.0) để đủ kết quả [V2]. Chưa đo trên IMRS | Không đánh giá vì vi phạm C-01 |
| Bảo mật, phân quyền (Q-02, Q-03) | Lọc theo payload allowed_role trong truy vấn; có mô hình phân vùng theo payload [V3]. Dữ liệu ở lại mạng nội bộ | Lọc bằng WHERE trong SQL [V7]; nằm cùng CSDL với dữ liệu quan hệ. Việc kết hợp cơ chế phân quyền của PostgreSQL với tìm kiếm vector chưa được kiểm chứng [V6] | Vector và metadata đi kèm nằm ngoài mạng nội bộ |
| Chi phí (C-03) | Có bản mã nguồn mở tự triển khai; không phí dịch vụ nhưng cần máy chủ và công vận hành (giả định, chưa ước lượng) | Không thêm dịch vụ mới; dùng PostgreSQL sẵn có | Phí phụ thuộc nhà cung cấp, chưa có báo giá |
| Độ phức tạp vận hành (C-04) | Thêm một dịch vụ cần cài đặt, sao lưu, giám sát | Thấp nhất vì PostgreSQL đã có (Lab 2); nhưng dùng chung tài nguyên với CSDL quan hệ (giả định, chưa đo) | Nhà cung cấp vận hành, nhưng phương án đã bị loại |
| Khả năng thay thế embedding (Q-04) | Số chiều và độ đo cấu hình theo collection; đổi mô hình cần collection mới và nạp lại | Số chiều khai báo ở cột vector; đổi mô hình cần đổi cột và nạp lại | Tương tự, nhưng phụ thuộc nhà cung cấp |
| Phù hợp ràng buộc (C-01) | Đạt | Đạt | Không đạt |
| Nhất quán với Lab 2 | Có: Qdrant đã nằm ở Database Layer | Có: PostgreSQL ở Database Layer, nhưng không dùng cho vector | Không có trong Lab 2 |

Chọn: Qdrant tự triển khai (xem adr/0001-chon-vector-store.md). pgvector là đối thủ ngang ngửa và không bị loại vì thiếu khả năng lọc; quyết định có thể đảo lại nhờ VectorDBConnector.

### 2.2 D2: Dịch vụ embedding

| Tiêu chí (driver) | Mô hình embedding mã nguồn mở đa ngôn ngữ chạy nội bộ | API embedding của nhà cung cấp đám mây |
| --- | --- | --- |
| Độ trễ (Q-01) | Không có độ trễ mạng ra ngoài, nhưng chiếm tài nguyên GPU hoặc CPU nội bộ cạnh tranh với LLM (giả định, chưa đo) | Phụ thuộc đường truyền ra Internet; không đánh giá vì vi phạm C-01 |
| Bảo mật (Q-03) | Đoạn tài liệu và câu hỏi ở lại trong mạng nội bộ | Mọi đoạn tài liệu và câu hỏi của bác sĩ (có thể chứa thông tin bệnh nhân) bị gửi ra ngoài |
| Chi phí (C-03) | Dùng phần cứng sẵn có; không trả phí theo lượt gọi (giả định) | Thường tính phí theo lượng sử dụng, chưa có báo giá (giả định) |
| Độ phức tạp vận hành (C-04) | Phải tự tải, chạy và cập nhật mô hình | Đơn giản hơn |
| Khả năng thay thế (Q-04) | Đổi mô hình làm vector cũ không còn so sánh được, phải nạp lại toàn bộ chỉ mục; có thể ẩn sau EmbeddingService | Tương tự, và còn phụ thuộc việc nhà cung cấp duy trì mô hình |
| Phù hợp ràng buộc (C-01) | Đạt | Không đạt |

Chọn: mô hình embedding mã nguồn mở đa ngôn ngữ chạy nội bộ, đặt sau EmbeddingService. Việc chọn mô hình cụ thể (ví dụ các họ BGE-M3 hoặc multilingual-e5; tên chỉ để minh họa, chưa kiểm chứng) cần sinh viên kiểm tra khả năng hỗ trợ tiếng Việt và giấy phép trên model card trước khi chốt.

### 2.3 D3: Cơ chế phân quyền truy xuất

| Tiêu chí (driver) | Pre-filter (lọc trong truy vấn vector) | Post-filter (lọc sau khi truy xuất) | Collection riêng theo vai trò |
| --- | --- | --- | --- |
| Độ trễ (Q-01) | Lọc ngay trong lúc tìm kiếm [V1] | Truy vấn nhanh, nhưng muốn đủ k phải lấy dư (tăng k), tăng khối lượng trả về | Tìm trên tập nhỏ hơn; tài liệu dùng chung phải lưu trùng hoặc truy vấn nhiều collection |
| Bảo mật, Authorize Actors (Q-02) | Quyền thực thi tại kho dữ liệu; đoạn trái quyền không rời Qdrant. Rủi ro còn lại: truy vấn quên gắn bộ lọc | Đoạn trái quyền đã rời kho vào bộ nhớ ứng dụng trước khi bị loại | Cách ly mạnh nhất về cấu trúc |
| Chi phí và vận hành (C-03, C-04) | Một collection, cần payload index cho allowed_role, nên tạo trước khi nạp [V4] | Đơn giản nhất | Nhiều collection; tài liệu Qdrant khuyên giữ chung một collection và cách ly bằng payload thay vì tách collection [V3] |
| Khả năng mở rộng vai trò | Thêm vai trò mới là thêm giá trị metadata | Tương tự pre-filter | Mỗi vai trò mới cần collection mới và nạp lại hoặc nhân bản tài liệu dùng chung |
| Phù hợp ràng buộc (C-01) | Đạt | Đạt về dữ liệu nội bộ, yếu về bảo mật | Đạt khi số vai trò nhỏ |

Chọn: pre-filter, kèm lớp kiểm tra thứ hai ở QueryOrchestrator (xem adr/0002-co-che-phan-quyen-truy-xuat.md).

### 2.4 Kiểm chứng khẳng định của AI bằng tài liệu chính thức

Ngày kiểm chứng: 2026-11-07. Kiểm chứng sơ bộ do AI thực hiện qua tìm kiếm web. Sinh viên phải tự mở từng nguồn để xác nhận trước khi nộp.

| # | Khẳng định | Kết luận | Nguồn đối chiếu | Ghi chú |
| --- | --- | --- | --- | --- |
| V1 | Qdrant áp dụng điều kiện lọc ngay trong lúc duyệt đồ thị HNSW (filterable HNSW), không phải pre-filter hay post-filter thuần | Đúng | [Qdrant Overview](https://qdrant.tech/documentation/overview/), [Qdrant: Filtering in Vector Search](https://qdrant.tech/articles/vector-search-filtering/) | Tài liệu nêu payload index mở rộng đồ thị HNSW để lọc trong một lượt duyệt |
| V2 | Với chỉ mục xấp xỉ của pgvector, bộ lọc được áp dụng sau khi quét chỉ mục nên có thể trả ít kết quả hơn mong đợi; từ 0.8.0 có iterative index scan | Đúng | [README chính thức pgvector](https://github.com/pgvector/pgvector), mục "Filtering" và "Iterative Index Scans" | README ghi bộ lọc được áp dụng *sau* khi quét chỉ mục; ví dụ điều kiện khớp 10% hàng, HNSW với `hnsw.ef_search` mặc định 40 thì trung bình chỉ còn khoảng 4 hàng. Mục "Iterative Index Scans" ghi tính năng có từ bản 0.8.0. <!-- Rà soát 2: bản trước dẫn bản sao tài liệu (pgedge) và blog; đã đổi sang README gốc sau khi đối chiếu ngày 2026-12-08. --> |
| V3 | Qdrant khuyến nghị một collection với phân vùng theo payload cho đa số trường hợp, không nên tạo hàng trăm hoặc hàng nghìn collection | Đúng một phần | [Qdrant: Configure Multitenancy](https://qdrant.tech/documentation/manage-data/multitenancy/) | Tài liệu khuyên giữ mọi tenant trong **một collection** thay vì mỗi tenant một collection, rồi đưa ra nhiều cách cách ly trong collection đó; phân vùng theo payload là một cách (hợp với nhiều tenant nhỏ), không được gọi là mặc định cho "đa số trường hợp". Kết luận dùng cho D3 không đổi: ưu tiên một collection + lọc payload. <!-- Rà soát 2: khẳng định cũ diễn đạt mạnh hơn nguồn. --> |
| V4 | Payload index nên tạo trước khi nạp dữ liệu; nếu tạo sau phải dựng lại HNSW mới có đầy đủ lợi ích lọc | Đúng | [Qdrant: Indexing](https://qdrant.tech/documentation/manage-data/indexing/) | Ảnh hưởng quy trình Ingestion |
| V5 | "Qdrant nhanh hơn pgvector trên dữ liệu IMRS" | Chưa đủ căn cứ | Không có benchmark trên dữ liệu IMRS | Đã loại khỏi bảng so sánh, không dùng làm căn cứ quyết định |
| V6 | "Có thể dùng cơ chế phân quyền của PostgreSQL thay cho bộ lọc allowed_role khi tìm kiếm vector bằng pgvector" | Chưa đủ căn cứ | Chưa tìm được nguồn trong lần kiểm chứng này | Không dùng làm căn cứ quyết định |
| V7 | "pgvector không hỗ trợ lọc theo metadata" (nhận định sai thường gặp, cần tránh) | Sai | [pgvector: Filtering](https://docs.pgedge.com/pgvector/v0-8-5/filtering/) | pgvector là SQL nên dùng được WHERE; vấn đề nằm ở thời điểm áp dụng bộ lọc so với quét chỉ mục. Đây là kiểm tra một nhận định phổ biến, không phải lỗi AI thực sự mắc trong lần này |

### 2.5 Kiểm tra phương án vi phạm ràng buộc PII

| Phương án | Vi phạm C-01? | Lý do |
| --- | --- | --- |
| D1: vector DB đám mây (managed) | Có | Vector và metadata đi kèm (có thể chứa đoạn văn bản tài liệu) lưu ngoài mạng nội bộ; câu truy vấn cũng đi ra ngoài |
| D2: API embedding đám mây | Có | Gửi đoạn tài liệu và câu hỏi của bác sĩ ra ngoài mạng bệnh viện |
| Các phương án còn lại | Không | Toàn bộ xử lý trong mạng nội bộ |

Trong lần sinh này, AI tự nhận diện được cả hai phương án vi phạm, nên không ghi nhận hạn chế ở điểm này. Sinh viên nên chạy lại cùng prompt trên một công cụ AI thứ hai và ghi kết quả thực tế vào AI_LOG.md; nếu công cụ đó bỏ sót thì đó mới là hạn chế cần ghi lại.

### 2.6 Giải thích pre-filter an toàn hơn post-filter

**Giải thích của sinh viên:**

Lọc quyền ngay trong kho vector (pre-filter) an toàn hơn vì nó ngăn chặn hoàn toàn dữ liệu trái phép: đoạn tài liệu mà người dùng không có quyền xem không bao giờ được lấy ra khỏi kho, nên không thể lọt vào prompt gửi LLM. Đây đúng là tinh thần của chiến thuật Authorize Actors.

Lọc sau (post-filter) có thể trả về ít hơn k kết quả vì hệ thống chỉ lấy đúng k đoạn văn có độ tương đồng cao nhất trên toàn bộ dữ liệu trước, rồi mới loại bỏ những đoạn mà người dùng không có quyền xem. Các đoạn bị loại không được bù bằng đoạn khác, nên số kết quả còn lại có thể ít hơn k.

**Phân tích chi tiết (AI soạn nháp, SV đã đọc và đồng ý):**

Chiến thuật Authorize Actors yêu cầu mỗi tác nhân chỉ chạm tới dữ liệu mà họ có quyền. Với pre-filter, điều kiện allowed_role được gửi cùng truy vấn và áp dụng ngay bên trong kho vector, nên đoạn tài liệu trái quyền không bao giờ rời Qdrant và không thể lọt vào prompt gửi LLM. Với post-filter, kho vector tìm top-k trên toàn bộ tài liệu, kể cả phác đồ chỉ dành cho bác sĩ; nội dung đó đã nằm trong bộ nhớ ứng dụng trước khi bước lọc chạy. Nếu bước lọc có lỗi, bị bỏ sót ở một đường mã mới, hoặc nội dung bị ghi vào log hay cache, dữ liệu trái quyền sẽ lộ. Pre-filter giảm bề mặt rủi ro này vì quyền được thực thi tại nơi dữ liệu nằm.

Post-filter có thể trả ít hơn k kết quả vì thứ tự thực hiện: nó chọn đúng k đoạn gần nhất trên toàn kho trước, rồi mới loại những đoạn trái quyền. Ví dụ minh họa (không phải số liệu hệ thống): k = 3, bệnh nhân hỏi một câu mà 2 trong 3 đoạn gần nhất là phác đồ chỉ dành cho bác sĩ; sau khi loại chỉ còn 1 đoạn, dù trong kho vẫn có các đoạn hướng dẫn hợp lệ xếp thứ 4, thứ 5. Với pgvector còn một cơ chế tương tự ở tầng chỉ mục: chỉ mục xấp xỉ trả về một số ứng viên cố định rồi WHERE mới loại bớt [V2]. Mục 5 có một script nhỏ chạy thật để minh họa hiện tượng này.

## 3. Nhiệm vụ 3: Sơ đồ kiến trúc RAG (diagram-as-code)

Cả hai sơ đồ đã được render thành công bằng Mermaid CLI (không lỗi cú pháp). Sinh viên vẫn cần dán mã vào mermaid.live để kiểm tra theo đề bài và có thể xuất lại ảnh từ đó.

### 3.1 Sơ đồ luồng RAG đã hoàn thiện

Mã nguồn Mermaid (để dưới dạng văn bản để GitHub không vẽ lặp; ảnh hiển thị ở ngay dưới):

```text
flowchart LR
  subgraph Ingestion["Luồng nạp tri thức (Ingestion)"]
    A["Tài liệu PDF phác đồ"] -->|"1. tải lên, HTTPS/REST"| B["DocumentParser"]
    B -->|"2. văn bản thô, in-process"| C["Chunker"]
    C -->|"3. các đoạn văn bản, in-process"| D["EmbeddingService"]
    D -->|"4. vector + metadata allowed_role, doc_id, version, in-process"| VC["VectorDBConnector"]
    VC -->|"5. upsert, HTTP/REST hoặc gRPC"| E[("Qdrant - VectorStore")]
  end
  subgraph Query["Luồng truy vấn (Query)"]
    U["Bác sĩ"] -->|"1. câu hỏi, HTTPS/REST"| W["WebUIController"]
    W -->|"2. câu hỏi + session token, in-process"| Q["QueryOrchestrator"]
    Q -->|"3. xác định vai trò từ phiên phía server, in-process"| AP["AccessPolicy"]
    Q <-->|"4/11. tra, lưu cache (khóa: vai trò + câu hỏi), RESP (Redis)"| RC["ResponseCache"]
    Q -->|"5. sinh vector câu hỏi, HTTP/REST nội bộ"| D
    Q -->|"6. top-k, filter allowed_role, in-process"| VC
    Q -->|"7. đoạn có điểm >= SIM_THRESHOLD, in-process"| R["PIIRedactor"]
    R -->|"8. ngữ cảnh đã che PII, in-process"| P["PromptBuilder"]
    P -->|"9. prompt, HTTP/REST streaming"| L["LLM nội bộ"]
    L -->|"10. token stream, HTTP/REST streaming"| Q
    Q -->|"12. ghi nhật ký truy vấn, in-process"| AL["AuditLogger"]
    AL -->|"13. INSERT AILog, SQL/TCP"| PG[("PostgreSQL - AILog")]
    Q -->|"14. câu trả lời + trích dẫn, HTTPS/REST streaming"| W
  end
```

Ảnh hiển thị: ![Sơ đồ luồng RAG](images/rag-flow.svg)

Ghi chú đọc sơ đồ:

- Mọi truy cập Qdrant đi qua VectorDBConnector (Persistence Layer của Lab 2).
- AccessPolicy xác định vai trò từ phiên đã xác thực phía máy chủ; bộ lọc allowed_role ở bước 6 dùng vai trò này, không dùng vai trò client tự khai báo.
- PIIRedactor nằm trước PromptBuilder và LLM.
- Giao thức Qdrant ghi "HTTP/REST hoặc gRPC": tài liệu Qdrant cho biết có cả hai giao diện; chọn cụ thể khi triển khai (việc còn mở).

### 3.2 Sequence Diagram: bác sĩ hỏi, truy xuất có lọc quyền, trả lời có trích dẫn

Mã nguồn Mermaid (để dưới dạng văn bản để GitHub không vẽ lặp; ảnh hiển thị ở ngay dưới):

```text
sequenceDiagram
  autonumber
  actor Doc as Bác sĩ
  participant W as WebUIController
  participant O as QueryOrchestrator
  participant AP as AccessPolicy
  participant RC as ResponseCache
  participant ES as EmbeddingService
  participant VC as VectorDBConnector
  participant QD as Qdrant
  participant PR as PIIRedactor
  participant PB as PromptBuilder
  participant L as LLM nội bộ
  participant AL as AuditLogger

  Doc->>W: Gửi câu hỏi (HTTPS/REST, kèm phiên đăng nhập)
  W->>O: askQuestion(câu hỏi, sessionToken)
  O->>AP: resolveRole(sessionToken)
  AP-->>O: vai trò xác định phía máy chủ
  alt Phiên không hợp lệ hoặc không có quyền
    O->>AL: logEvent(DENIED)
    O-->>W: 401/403 từ chối
    W-->>Doc: Thông báo bị từ chối
  else Phiên hợp lệ
    O->>RC: get(vai trò, câu hỏi)
    RC-->>O: cache hit hoặc miss
    alt Cache miss
      O->>ES: embed(câu hỏi) qua HTTP/REST nội bộ
      ES-->>O: vector câu hỏi
      O->>VC: search(vector, k, filter allowed_role chứa vai trò)
      VC->>QD: truy vấn kèm filter (HTTP/REST hoặc gRPC)
      QD-->>VC: các đoạn gần nhất đã qua lọc quyền
      VC-->>O: danh sách đoạn + metadata nguồn
      alt Có đoạn với điểm >= SIM_THRESHOLD
        O->>PR: redact(các đoạn, câu hỏi)
        PR-->>O: ngữ cảnh đã che PII
        O->>PB: build(ngữ cảnh, câu hỏi)
        PB-->>O: prompt yêu cầu trích dẫn nguồn
        O->>L: generate(prompt) qua HTTP/REST streaming
        L-->>O: câu trả lời (stream)
        O->>RC: put(vai trò, câu hỏi, câu trả lời)
      else Rỗng hoặc mọi đoạn < SIM_THRESHOLD
        Note over O: Không gọi LLM, trả "Không đủ căn cứ trong tài liệu nội bộ"
      end
    else Cache hit
      Note over O: Dùng câu trả lời + trích dẫn đã lưu cho cùng vai trò, không gọi Qdrant và LLM
    end
    O->>AL: logQuery(người dùng, vai trò, nguồn trích dẫn)
    O-->>W: câu trả lời kèm trích dẫn hoặc thông báo không đủ căn cứ
    W-->>Doc: Hiển thị kết quả
  end
```

Ảnh hiển thị: ![Sequence Diagram](images/rag-sequence.svg)

Sơ đồ phân biệt lời gọi (`->>`, mũi tên liền) và thông điệp trả về (`-->>`, mũi tên nét đứt), có nhánh từ chối quyền, nhánh cache hit, nhánh không đủ căn cứ (không gọi LLM). "Không đủ căn cứ" nghĩa là danh sách kết quả rỗng hoặc mọi đoạn có điểm tương đồng dưới ngưỡng `SIM_THRESHOLD`; hệ thống trả "Không đủ căn cứ trong tài liệu nội bộ" thay vì để LLM tự suy đoán. Giá trị `SIM_THRESHOLD` là tham số cấu hình, hiệu chỉnh bằng thực nghiệm trên bộ câu hỏi giả lập; báo cáo không đặt số.

### 3.3 Danh sách lỗi đã phát hiện và sửa

Thiếu sót của sơ đồ khung trong đề bài (đã sửa trong sơ đồ 3.1):

| # | Thiếu sót | Cách sửa |
| --- | --- | --- |
| 1 | EmbeddingService xuất hiện thành hai nút (D và D2) dù là một dịch vụ | Hợp nhất thành một nút dùng chung cho hai luồng |
| 2 | Nút VectorStore được nối thẳng, bỏ qua VectorDBConnector của Lab 2 | Thêm VectorDBConnector; Qdrant chỉ truy cập qua connector |
| 3 | Chưa có bước kiểm tra quyền phía máy chủ | Thêm AccessPolicy; vai trò lấy từ phiên đã xác thực |
| 4 | Chưa có PIIRedactor trước khi gửi ngữ cảnh sang LLM | Thêm PIIRedactor giữa truy xuất và PromptBuilder |
| 5 | Nhiều mũi tên thiếu nhãn (ví dụ LLM về QueryOrchestrator) | Thêm nhãn thao tác và giao thức cho mọi mũi tên |
| 6 | TODO yêu cầu AuditLogger và ResponseCache | Đã thêm; khóa ResponseCache gồm vai trò và câu hỏi để không trả nhầm nội dung giữa các vai trò |

Lỗi phát hiện khi rà soát sơ đồ do AI sinh:

| # | Lỗi | Cách sửa |
| --- | --- | --- |
| 7 | Sequence Diagram bản đầu chỉ có nhánh cache miss, thiếu nhánh cache hit tường minh | Thêm nhánh else Cache hit và render lại |
| 8 | (Rà soát) Các mũi tên nội bộ chỉ có nhãn hành động, thiếu giao thức (ví dụ "2. câu hỏi + phiên đăng nhập", "7. đoạn truy xuất được"); yêu cầu là nhãn giao thức trên **mọi** mũi tên | Thêm giao thức cho từng mũi tên: lời gọi trong tiến trình ghi `in-process`, gọi dịch vụ ghi `HTTP/REST`, Redis ghi `RESP` |
| 9 | (Rà soát) Nhánh "không tìm thấy" không nêu điều kiện ngưỡng tương đồng, nên LLM có thể vẫn được gọi với đoạn có cos gần 0 | Đổi điều kiện thành "rỗng hoặc dưới `SIM_THRESHOLD`" và trả thông báo "không đủ căn cứ" |
| 10 | (Rà soát) ResponseCache không có trong luồng ghi kết quả của flowchart | Thêm mũi tên ghi cache sau khi nhận câu trả lời |

Điểm cần sinh viên xác nhận: các thành phần AccessPolicy, AuditLogger, ResponseCache chưa có trong Layered View của Lab 2; cần bổ sung vào Lab 2 hoặc ghi chú là thành phần mới của Lab 4. Tên DocumentParser (tài liệu phác đồ) khác RecordParser (bệnh án) của Lab 2 vì xử lý hai loại đầu vào khác nhau.

Về ResponseCache: ở sơ đồ này cache được QueryOrchestrator tra **trước** bước truy xuất, khóa (vai trò, câu hỏi), nên cache hit bỏ qua cả Qdrant lẫn LLM. Lab 5 cũng có một `ResponseCache` bên trong LLM Serving Gateway, khóa `hash(phiên bản mô hình + prompt)`. Đây là hai mức cache khác nhau dùng chung một Redis; SAD (mục 5.3 và Glossary) ghi rõ để tránh hiểu nhầm là một thành phần. <!-- Rà soát 2: mâu thuẫn vị trí ResponseCache giữa Lab 4 và Lab 5 phát hiện khi đối chiếu chéo. -->

### 3.4 Danh sách kiểm tra sơ đồ

| # | Tiêu chí | Đạt? | Bằng chứng |
| --- | --- | --- | --- |
| 1 | Tên thành phần nhất quán với Lab 2 và 3 | Đạt một phần | WebUIController, QueryOrchestrator, PIIRedactor, VectorDBConnector, PostgreSQL, Qdrant khớp Lab 2. AccessPolicy, AuditLogger, ResponseCache là thành phần mới (xem lưu ý ở 3.3) |
| 2 | PIIRedactor trước LLM; kiểm tra quyền phía máy chủ | Đạt | Flowchart bước 3 và 7 đến 9; Sequence bước AccessPolicy trước khi truy vấn |
| 3 | Mọi mũi tên có nhãn hành động và giao thức; không có thành phần thừa | Đạt | Sau rà soát, mọi mũi tên flowchart có cả hành động và giao thức. Các thành phần thêm đều từ TODO của đề hoặc khung sơ đồ |
| 4 | Sequence phân biệt đồng bộ và trả về; có nhánh không tìm thấy tài liệu | Đạt | Mũi tên liền và nét đứt; nhánh alt Không tìm thấy tài liệu phù hợp |

## 4. Nhiệm vụ 4: ADR

- [ADR-0001: Chọn kho lưu trữ vector](../adr/0001-chon-vector-store.md), quyết định D1.
- [ADR-0002: Cơ chế phân quyền truy xuất](../adr/0002-co-che-phan-quyen-truy-xuat.md), quyết định D3.

Cả hai theo mẫu Michael Nygard mở rộng theo đề bài (Status, Context, Decision, Alternatives Considered, Consequences), có lý do loại từng phương án và mục hệ quả tiêu cực. Mỗi ADR có 1 hệ quả tiêu cực do sinh viên tự phân tích (ghi "(SV phân tích)"), các hệ quả khác do AI đề xuất và sinh viên đã đọc, giữ lại.

## 5. Mở rộng tùy chọn: kiểm chứng khái niệm trên laptop

Script: [poc/cosine_demo.py](poc/cosine_demo.py), chỉ dùng thư viện chuẩn Python, 5 tài liệu giả lập, vector đặc trưng 5 chiều chuẩn hóa L2, Cosine Similarity và lọc theo allowed_role. Kết quả dưới đây là đầu ra thật khi chạy script (Python 3.12), lưu tại [poc/demo_output.txt](poc/demo_output.txt). Chạy lại ngày 2026-12-08 bằng `PYTHONIOENCODING=utf-8 python poc/cosine_demo.py`, kết quả khớp từng dòng:

```text
Câu hỏi: 'Bệnh nhân tăng huyết áp cần theo dõi tim thế nào' | vai trò: bác sĩ | k=3
  pre-filter : 3 kết quả
    D1  cos=1.000  Phác đồ tăng huyết áp (giả lập)
    D2  cos=0.000  Phác đồ đái tháo đường (giả lập)
    D3  cos=0.000  Phác đồ kháng sinh (giả lập)
  post-filter: 3 kết quả
    D1  cos=1.000  Phác đồ tăng huyết áp (giả lập)
    D2  cos=0.000  Phác đồ đái tháo đường (giả lập)
    D3  cos=0.000  Phác đồ kháng sinh (giả lập)

Câu hỏi: 'chế độ ăn cho người đường huyết cao' | vai trò: bệnh nhân | k=3
  pre-filter : 2 kết quả
    D4  cos=0.894  Hướng dẫn dinh dưỡng cho người đường huyết cao (giả lập)
    D5  cos=0.289  Hướng dẫn chăm sóc trẻ em nhiễm khuẩn (giả lập)
  post-filter: 2 kết quả
    D4  cos=0.894  Hướng dẫn dinh dưỡng cho người đường huyết cao (giả lập)
    D5  cos=0.289  Hướng dẫn chăm sóc trẻ em nhiễm khuẩn (giả lập)

Câu hỏi: 'dùng kháng sinh khi nhiễm khuẩn' | vai trò: bệnh nhân | k=3
  pre-filter : 2 kết quả
    D5  cos=0.408  Hướng dẫn chăm sóc trẻ em nhiễm khuẩn (giả lập)
    D4  cos=0.000  Hướng dẫn dinh dưỡng cho người đường huyết cao (giả lập)
  post-filter: 1 kết quả
    D5  cos=0.408  Hướng dẫn chăm sóc trẻ em nhiễm khuẩn (giả lập)

cosine(a, 10a) = 1.0
cosine(a, c)   = 0.0
khoảng cách Euclid(a, 10a) = 20.125 (rất lớn dù cùng hướng)
```

Nhận xét từ kết quả:

- Câu hỏi thứ 3 (vai trò bệnh nhân, k = 3): pre-filter trả 2 kết quả, post-filter chỉ trả 1, đúng như giải thích ở mục 2.6.
- Với vai trò bệnh nhân, kho giả lập chỉ có 2 tài liệu hợp lệ nên pre-filter cũng chỉ trả tối đa 2 kết quả: pre-filter chỉ đảm bảo đủ k khi có ít nhất k ứng viên hợp lệ.
- Một số kết quả có cos = 0.000 (không khớp từ khóa nào). Hệ thống thật cần ngưỡng tương đồng để không đưa các đoạn như vậy vào prompt.
- Cosine so sánh hướng chứ không phải độ dài: vector a và 10a có cosine bằng 1 dù khoảng cách Euclid rất lớn, vì cosine bằng tích vô hướng chia cho tích hai độ dài nên độ dài bị triệt tiêu. Do vậy chuẩn hóa L2 không làm thay đổi xếp hạng theo Cosine.
- Sinh viên cần đọc hiểu từng dòng và tự giải thích lại để được tính điểm cộng.

## 6. Danh sách nộp

- lab4/LAB4_RAG_DESIGN.md (tệp này)
- adr/0001-chon-vector-store.md và adr/0002-co-che-phan-quyen-truy-xuat.md
- AI_LOG.md (mục Lab 4, tối thiểu 5 dòng)
- context-pack.md
- poc/cosine_demo.py (tùy chọn)
