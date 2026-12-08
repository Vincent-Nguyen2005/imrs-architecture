# Việc sinh viên còn phải tự làm trước khi nộp (bài cá nhân)

Tổng thời gian ước tính: **khoảng 30 phút** cho phần bắt buộc.

Cập nhật ngày 2026-12-08 (phiên D). Số dòng có thể lệch vài dòng nếu file được sửa sau ngày này.

## Bắt buộc

- [ ] **Điền họ tên, MSSV** (khoảng 5 phút): [README.md](../README.md) dòng 5, [SAD.md](SAD.md) dòng 4, [LAB1_REPORT.md](../lab1/LAB1_REPORT.md) dòng 4, [LAB2_DIAGRAMS.md](../lab2/LAB2_DIAGRAMS.md) dòng 4, [LAB3_DYNAMIC.md](../lab3/LAB3_DYNAMIC.md) dòng 4, [LAB4_RAG_DESIGN.md](../lab4/LAB4_RAG_DESIGN.md) dòng 4, [LAB6_EVALUATION_REPORT.md](../lab6/LAB6_EVALUATION_REPORT.md) dòng 4.
- [ ] **Xác nhận bảng chi phí** (khoảng 10 phút): đọc các giá trị G1–G6 trong [SAD.md](SAD.md) dòng 33–44. Giữ nguyên nếu đồng ý; có báo giá thật thì sửa giá trị và tính lại phần B. Xong thì xóa nhãn `[SV xác nhận]` ở các dòng đã kiểm tra.
- [ ] **Đọc và xác nhận AI_LOG** (khoảng 15 phút): đọc các ô `[SV xác nhận]` / `[SV CẦN LÀM]` trong [AI_LOG.md](../AI_LOG.md) (các dòng 15–19, 29, 32, 45–53, 61–62, 70–73), sửa chỗ nào không đúng trải nghiệm của mình; bổ sung 1–2 câu trải nghiệm riêng ở dòng 92.

## Tùy chọn (không bắt buộc để nộp)

- [ ] Peer review khi có người: gửi tin nhắn trong [PEER_REVIEW_REQUEST.txt](PEER_REVIEW_REQUEST.txt) (điền hạn chót), rồi ghi bình luận thật vào Phụ lục B của [SAD.md](SAD.md) và trả lời trên [PR #2](https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/2).
- [ ] Chạy thử sandbox Docker theo [LAB6_EVALUATION_REPORT.md](../lab6/LAB6_EVALUATION_REPORT.md) mục 6.2 (đề ghi không yêu cầu cài Docker).
- [ ] Chạy lại 2 prompt red-team trong [ai_redteam_run.md](../lab6/ai_redteam_run.md) trên một công cụ AI khác để có kết quả độc lập.
- [ ] Kiểm chứng nguồn bổ sung: tên API MLflow ([SAD.md](SAD.md) dòng 197), báo giá GPU ([ADR-0005](../adr/0005-circuit-breaker-va-fallback-llm.md) dòng 25), golden set ([ADR-0006](../adr/0006-nguong-llmops-va-golden-set.md) dòng 43), cột Nguồn Lab 4 ([LAB4_RAG_DESIGN.md](../lab4/LAB4_RAG_DESIGN.md) dòng 58).

## Đã xong (phiên D)

- [x] ADR-0001, ADR-0002: mỗi ADR có 1 hệ quả tiêu cực SV tự phân tích.
- [x] Lab 4 mục 2.6: giải thích bằng lời của SV.
- [x] Lab 6: nhận định ban đầu của SV (mục 1.1), bảng so sánh SV–AI, phản tư.
- [x] Demo CI đỏ → xanh qua [PR #1](https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/1), có 2 ảnh chụp trong SAD mục 8.5.
- [x] PR review [PR #2](https://github.com/Vincent-Nguyen2005/imrs-architecture/pull/2) đã mở.
