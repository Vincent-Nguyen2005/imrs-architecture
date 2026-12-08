# ADR-0003: Cấu hình dynamic batching cho LLM Serving Gateway

## Status

Accepted (2026-12-08)

## Context

LLM chính chạy trên 1 GPU RTX 4090 24GB, không có GPU dự phòng (Lab 1, TC-02). `BatchScheduler` trong LLM Serving Gateway gom các yêu cầu thành lô trước khi gửi xuống GPU (tactic *Schedule Resources*, Lab 5 mục 1). Hai tham số cần chọn: `MAX_BATCH_SIZE` và `MAX_WAIT_TIME`.

Driver:

- ASR-01 (Lab 1): 100 kết nối đồng thời, TTFT ≤ 1,5 s (p95), truy xuất tài liệu ≤ 200 ms (p95). Ngân sách còn lại cho phần LLM là 1,3 s.
- Giả định của đề Lab 5: mỗi bác sĩ gửi 1 câu hỏi / 30 s, nên λ = 100/30 = 3,333 req/s; T(1) = 0,4 s, T(4) = 0,6 s, T(8) = 0,9 s; cửa sổ gom ban đầu 50 ms.

Số liệu từ [lab5/capacity.xlsx](../lab5/capacity.xlsx) (sheet `Năng lực`, `Đối chiếu TTFT`) và mô phỏng [lab5/simulation/sim_output.txt](../lab5/simulation/sim_output.txt):

| B | μ = B/T (req/s) | ρ = λ/μ | p95 hoàn tất lô (mô phỏng) | + 0,2 s truy xuất | So với TTFT 1,5 s |
| --- | --- | --- | --- | --- | --- |
| 1 | 2,500 | 1,333 | không hội tụ | - | Không đạt (quá tải) |
| 4 | 6,667 | 0,500 | 1,220 s | 1,420 s | Đạt |
| 8 | 8,889 | 0,375 | 1,411 s | 1,611 s | Không đạt |

Bảng trên dùng giả định **bậc thang** (bảo thủ) cho thời gian lô 2–3 và 5–7, vì đề chỉ cho T(1), T(4), T(8). Với giả định **nội suy tuyến tính** (lạc quan, mô phỏng phần [D], sheet `Đối chiếu TTFT` dòng 13–14) thì p95 + truy xuất là 1,294 s (B = 4) và 1,313 s (B = 8): cả hai đều đạt. Như vậy B = 4 đạt TTFT dưới cả hai giả định, còn B = 8 chỉ đạt dưới giả định lạc quan.

## Decision

- `MAX_BATCH_SIZE = 4`.
- `MAX_WAIT_TIME = 50 ms`.
- Hàng đợi của `BatchScheduler` có giới hạn (*Bound Queue Sizes*). Khi đầy, gateway trả `429/503` kèm thông báo cho người dùng.
- `MetricsExporter` xuất kích thước lô thực tế, độ dài hàng đợi, p95 độ trễ để kiểm chứng quyết định này khi vận hành.

## Alternatives Considered

- **B = 1 (không gom lô):** loại vì ρ = 1,333 > 1. GPU chỉ phục vụ 2,5 req/s trong khi có 3,333 req/s đến, hàng đợi tăng vô hạn.
- **B = 8, MAX_WAIT 50 ms:** đây là phương án của bản nháp trước, vì chịu được tải ×2,0 (mô phỏng: TB 1,351 s, trong khi B = 4 không hội tụ). Loại vì ở chính tải cam kết của ASR-01, với giả định bảo thủ, p95 1,411 s + 0,2 s truy xuất = 1,611 s, vượt TTFT 1,5 s; với giả định lạc quan thì đạt nhưng vẫn chậm hơn B = 4. Nhóm ưu tiên cấu hình đạt TTFT bất kể giả định nào đúng, vì TTFT là cam kết với bác sĩ còn tải ×2,0 nằm ngoài phạm vi ASR-01. Đây là phương án dự phòng số một nếu đo thực tế cho thấy T(5..7) gần đường nội suy và tải tăng.
- **MAX_WAIT = 500 ms (B = 4):** lô đầy hơn (TB 3,23), GPU rảnh hơn (61,5% bận), nhưng p95 tăng lên 1,569 s, cộng truy xuất thì vượt TTFT. Loại.
- **MAX_WAIT = 1 ms (B = 4):** độ trễ thấp nhất (p95 1,187 s) nhưng GPU bận 89,5%, lô TB 1,91, gần lô 1. Khi tải tăng, thông lượng hiệu dụng tiến về 2,5 req/s < λ, nguy cơ quá tải. Loại vì mất biên an toàn.

## Consequences

Tích cực:

- Đạt TTFT của ASR-01 theo ước lượng bảo thủ (1,420 s ≤ 1,5 s), headroom thông lượng 2x (μ/λ = 6,667/3,333).
- Độ trễ trung bình thấp hơn B = 8 (0,852 s so với 0,909 s).

Tiêu cực và rủi ro:

- **Biên TTFT mỏng (chỉ 80 ms).** Mọi thứ cộng thêm vào đường đi (PIIRedactor chậm, prompt dài hơn, tính năng tóm tắt bệnh án dùng chung GPU) đều có thể làm vượt 1,5 s.
- **Không chịu được tải ×2,0.** Với λ = 6,67 req/s, μ(4) = 6,667 nên ρ = 1 và hàng đợi mất ổn định. Bound Queue Sizes biến tình huống này thành từ chối có kiểm soát (429/503), nghĩa là một phần bác sĩ sẽ bị từ chối thay vì chờ.
- **Mọi số liệu dựa trên T(B) giả định của đề**, chưa đo trên RTX 4090; GPU bận thực tế khoảng 84% (mô phỏng), cao hơn nhiều so với ρ = 0,5 danh nghĩa.
- Chưa kiểm tra VRAM 24 GB đủ cho KV cache của lô 4 với độ dài ngữ cảnh RAG.

Việc cần làm tiếp:

- Đo T(B) thật và chạy lại `capacity.xlsx` và `batching_sim.py`.
- Đặt cảnh báo khi p95 TTFT > 1,5 s hoặc độ dài hàng đợi tăng liên tục (Lab 7, mục LLMOps).
- Xem lại ADR này nếu tải thực tế thường xuyên vượt ×1,5 so với giả định, khi đó cân nhắc B = 8 kèm tối ưu đường truy xuất để lấy lại ngân sách TTFT.
