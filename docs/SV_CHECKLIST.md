# Việc SV còn phải tự làm trước khi nộp

Tổng thời gian ước tính: **khoảng 6 giờ 40 phút** làm việc (400 phút), chưa tính thời gian chờ nhóm khác review. Nên gửi tin nhắn nhờ review (mục 1) ngay, rồi làm các mục khác trong lúc chờ.

Danh sách lập ngày 2026-12-08 (phiên D) bằng cách quét mọi chỗ `[SV CẦN LÀM]` và `[SV xác nhận]` trong repo, cộng thêm các việc trong REVIEW_REPORT mục 5 không có nhãn. Số dòng có thể lệch vài dòng nếu file được sửa sau ngày này. Sắp theo mức ảnh hưởng điểm, từ cao xuống thấp.

## 1. Lab 7: Peer review (≥ 5 bình luận) — khoảng 50 phút

- [ ] Mời tài khoản GitHub của nhóm review làm collaborator (repo đang private): Settings → Collaborators → Add people. (5 phút)
- [ ] Gửi tin nhắn trong [PEER_REVIEW_REQUEST.txt](PEER_REVIEW_REQUEST.txt), điền link PR review và hạn chót. (5 phút)
- [ ] Điền link PR review vào [PEER_REVIEW_GUIDE.md](PEER_REVIEW_GUIDE.md) dòng 8. (2 phút)
- [ ] Khi có bình luận thật: điền bảng Phụ lục B trong [SAD.md](SAD.md) (dòng 327 trở đi), trả lời từng bình luận trên PR, sửa SAD theo góp ý hợp lý. (30 phút)
- [ ] Điền bảng "Lỗi peer phát hiện mà AI review bỏ sót" ([SAD.md](SAD.md) dòng 343), chỉ ghi lỗi mà Phụ lục A không nêu. (8 phút)

## 2. Lab 7: Minh chứng workflow đỏ/xanh — khoảng 20 phút

- [ ] Mở PR demo từ nhánh `demo/adr-missing-consequences` vào `main` (không merge). Chờ workflow chạy đỏ. (5 phút)
- [ ] Thêm mục `## Consequences` vào `adr/0007-demo-thieu-consequences.md` trên nhánh demo (hoặc nhờ agent làm), chờ chạy xanh. (5 phút)
- [ ] Chụp 2 ảnh trang chi tiết job (thấy tên repo, workflow `Docs Quality Check`, bước "Kiểm tra cấu trúc ADR" đỏ/xanh), lưu `docs/images/ci_fail.png`, `docs/images/ci_pass.png`, nhúng vào [SAD.md](SAD.md) dòng 241. (7 phút)
- [ ] Điền link PR, link 2 lần chạy và link lần chạy xanh trên `main` vào [SAD.md](SAD.md) dòng 236–239. (3 phút)

## 3. Lab 6: Phần thảo luận nhóm — khoảng 1 giờ 55 phút

- [ ] Điền họ tên vào bảng phân vai, [LAB6_EVALUATION_REPORT.md](../lab6/LAB6_EVALUATION_REPORT.md) dòng 12–19. (5 phút)
- [ ] Mục 7 bảng so sánh: điền "Chỉ nhóm phát hiện", "Chỉ AI phát hiện", "Cả hai" từ thảo luận thật (dòng 442–444). (30 phút)
- [ ] Ghi "nhóm có phát hiện độc lập không" ở 4 bảng phân tích (dòng 150, 162, 174, 186). (10 phút)
- [ ] Ghi các lá Utility Tree nhóm đã sửa so với kết quả AI của nhóm (dòng 136). (15 phút)
- [ ] Viết phần phản tư của nhóm, ≥ 1/2 trang tổng cộng (dòng 454). (30 phút)
- [ ] Chạy prompt liệt kê approaches trên công cụ AI của nhóm, ghi approach AI bỏ sót vào AI_LOG (dòng 77). (10 phút)
- [ ] Chạy lại 2 prompt red-team trong [ai_redteam_run.md](../lab6/ai_redteam_run.md) trên công cụ AI của nhóm (cuộc trò chuyện mới), bổ sung false positive vào mục 7 dòng 445. (15 phút)

## 4. Thông tin cá nhân (thiếu là không nộp được) — khoảng 10 phút

- [ ] Điền họ tên, MSSV: [README.md](../README.md) dòng 5, [SAD.md](SAD.md) dòng 4, [LAB1_REPORT.md](../lab1/LAB1_REPORT.md) dòng 4, [LAB2_DIAGRAMS.md](../lab2/LAB2_DIAGRAMS.md) dòng 4, [LAB3_DYNAMIC.md](../lab3/LAB3_DYNAMIC.md) dòng 4, [LAB4_RAG_DESIGN.md](../lab4/LAB4_RAG_DESIGN.md) dòng 4 (ghi `[HỌ TÊN, MSSV]`), [LAB6_EVALUATION_REPORT.md](../lab6/LAB6_EVALUATION_REPORT.md) dòng 4, [REVIEW_REPORT.md](../REVIEW_REPORT.md) dòng 110.

## 5. Lab 4: ADR và phần "bằng lời của mình" — khoảng 50 phút

- [ ] Thêm ít nhất 1 hệ quả tiêu cực **do nhóm tự phân tích**, ghi "(SV phân tích)", vào [ADR-0001](../adr/0001-chon-vector-store.md) dòng 56 và [ADR-0002](../adr/0002-co-che-phan-quyen-truy-xuat.md) dòng 43. (20 phút)
- [ ] Viết lại mục 2.6 (pre-filter vs post-filter) bằng lời của mình, [LAB4_RAG_DESIGN.md](../lab4/LAB4_RAG_DESIGN.md) dòng 147. (20 phút)
- [ ] Kiểm tra cột "Nguồn" của bảng drivers, [LAB4_RAG_DESIGN.md](../lab4/LAB4_RAG_DESIGN.md) dòng 59. (10 phút)

## 6. Lab 7: Executive Summary và SAD — khoảng 40 phút

- [ ] Sửa các giá trị G1–G6 của bảng chi phí bằng báo giá/đơn giá thật, tính lại phần B, ghi nguồn và ngày lấy giá ([SAD.md](SAD.md) dòng 33–44). (15 phút)
- [ ] Ghi nhận xét của nhóm về chỗ bản điều hành còn khó hiểu ([SAD.md](SAD.md) dòng 65). (10 phút)
- [ ] Thêm `<!-- SV sửa: ... -->` tại các câu nhóm tự sửa trong SAD ([SAD.md](SAD.md) dòng 7). Chỉ gắn ở câu nhóm thật sự sửa. (15 phút)

## 7. AI_LOG: xác nhận và phản tư — khoảng 30 phút

- [ ] Đọc và xác nhận (hoặc sửa) các ô `[SV xác nhận]` / `[SV CẦN LÀM]` trong [AI_LOG.md](../AI_LOG.md) các dòng 15–19, 28, 31, 44–48, 51–52, 59–60, 68–71. (20 phút)
- [ ] Bổ sung trải nghiệm riêng của nhóm vào phần phản tư ([AI_LOG.md](../AI_LOG.md) dòng 87). (10 phút)

## 8. Kiểm thử thật trên máy — khoảng 20 phút

- [ ] Bật Docker Desktop, build và chạy thử sandbox theo [LAB6_EVALUATION_REPORT.md](../lab6/LAB6_EVALUATION_REPORT.md) mục 6.2, dán output vào báo cáo; cập nhật RK-6 ([SAD.md](SAD.md) dòng 279). (20 phút)

## 9. Kiểm chứng nguồn — khoảng 45 phút

- [ ] Xác nhận tên API MLflow `set_registered_model_alias` ([SAD.md](SAD.md) dòng 197). (5 phút)
- [ ] Kiểm tra báo giá GPU cho giả định "GPU thứ hai vượt ngân sách" ([ADR-0005](../adr/0005-circuit-breaker-va-fallback-llm.md) dòng 25). (10 phút)
- [ ] Xác nhận thành phần golden set với giảng viên ([ADR-0006](../adr/0006-nguong-llmops-va-golden-set.md) dòng 43). (5 phút)
- [ ] Lab 5: ghi số trang giáo trình cho tên tactic (AI_LOG dòng 28); tự tính tay lại 2 dòng sheet `Kiểm tra thủ công` trong `lab5/capacity.xlsx`. (25 phút)

## 10. Đối chiếu đề — khoảng 20 phút

- [ ] Đối chiếu từng deliverable với `SAD-Lab-Manual-v3.pdf` ([REVIEW_REPORT.md](../REVIEW_REPORT.md) dòng 5, 111). Phiên C đã đối chiếu một lần; lần này chỉ cần soát lại các phần nhóm vừa điền. (20 phút)
