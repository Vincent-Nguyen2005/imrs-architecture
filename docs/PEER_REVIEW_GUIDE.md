# Hướng dẫn peer review SAD IMRS (Lab 7)

Cảm ơn nhóm đã nhận review. Tài liệu này giúp nhóm review biết cần đọc gì, kiểm tra gì và bình luận ở đâu.

## 1. Liên kết

- Repo: <https://github.com/Vincent-Nguyen2005/imrs-architecture>. Repo đang để riêng tư (private): nhóm tác giả phải mời tài khoản GitHub của nhóm review làm collaborator (Settings → Collaborators → Add people) thì mới xem và bình luận được.
- Pull Request để bình luận: [SV CẦN LÀM: link PR review]. PR này so sánh toàn bộ repo với commit khởi tạo, nên **mọi dòng** của SAD, ADR và báo cáo Lab đều nằm trong tab Files changed và bình luận trực tiếp được. PR chỉ dùng để review, không merge.
- Tài liệu chính: [docs/SAD.md](SAD.md) (arc42, 12 mục + Executive Summary + Phụ lục A, B)
- ADR: thư mục [adr/](../adr/)
- Báo cáo nguồn: `lab1/` đến `lab6/`

## 2. Checklist review

Đánh dấu từng mục khi đọc. Mỗi mục chưa đạt nên thành một bình luận.

- [ ] **Đủ 12 mục arc42:** Introduction and Goals, Constraints, Context, Solution Strategy, Building Block, Runtime, Deployment, Cross-cutting, Decisions, Quality, Risks, Glossary. Mục nào thiếu hoặc chỉ có tiêu đề?
- [ ] **Truy vết ASR:** mỗi ASR (ASR-01, ASR-02, ASR-03) ở mục 9.1 có trỏ tới ít nhất một ADR và một sơ đồ không? Mở ADR và sơ đồ đó, xem có thật sự giải quyết ASR không.
- [ ] **Số liệu không có nguồn:** con số nào (độ trễ, ngưỡng, chi phí, tải) không ghi nguồn Lab/ADR, hoặc nguồn không chứa con số đó?
- [ ] **Tên thành phần mục 5 và mục 6:** tên trong Building Block View có khớp với tên trong Runtime View và trong sơ đồ không (ví dụ `QueryOrchestrator`, `VectorDBConnector`, `OrchestratorAgent`, `DrugInteractionAgent`)?
- [ ] **Executive Summary:** người không làm kỹ thuật đọc có hiểu không? Câu nào còn thuật ngữ khó? Bảng chi phí có giả định rõ không?
- [ ] **LLMOps (mục 8.4):** có ngưỡng cụ thể để chặn deploy, có cách rollback rõ ràng, có người phê duyệt không?

## 3. Cách bình luận trên Pull Request

1. Mở Pull Request ở mục 1, chọn tab **Files changed**.
2. Rê chuột vào dòng muốn góp ý, bấm dấu **+** màu xanh bên trái, viết bình luận, chọn **Add a review comment** (hoặc **Start a review** nếu muốn gửi nhiều bình luận một lần).
3. Khi xong, bấm **Review changes** (góc phải trên) → **Comment** → **Submit review**.
4. Muốn góp ý chung cho cả tài liệu (không gắn vào dòng nào), bình luận ở tab **Conversation** và ghi rõ tên file, số mục.

Yêu cầu:

- Tối thiểu **5 bình luận có giá trị** (chỉ ra vấn đề cụ thể, không chỉ "tốt", "ok").
- Đầu mỗi bình luận ghi **loại**: `[Lỗi]`, `[Đề xuất]` hoặc `[Câu hỏi]`.
- Ghi tên nhóm review ở bình luận đầu tiên.

Ví dụ định dạng (không phải bình luận thật):

```text
[Lỗi] Mục 6.2: tên "TranscriptionWorker" trong sơ đồ khác với tên ở mục 5.
```

Nhóm tác giả sẽ trả lời từng bình luận và ghi kết quả vào Phụ lục B của SAD.
