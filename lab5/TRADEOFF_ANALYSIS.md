# Phân tích đánh đổi Latency – Throughput (Lab 5, Nhiệm vụ 4)

Nguồn số liệu: bảng tính `capacity.xlsx` (công thức) và `simulation/sim_output.txt` (mô phỏng, seed 2026). Giả định đầu vào là của đề: 100 bác sĩ, mỗi người 1 câu hỏi / 30 s; `T(1)=0,4 s`, `T(4)=0,6 s`, `T(8)=0,9 s`; `MAX_WAIT_TIME=50 ms`. Mọi con số `T(B)` là giả định minh họa, chưa đo trên RTX 4090.

## 1. Kết quả theo công thức

Tải đến `λ = 100/30 = 3,333 req/s`. Thông lượng tối đa `μ(B) = B/T(B)` và hệ số sử dụng `ρ = λ/μ`:

| Lô | μ (req/s) | ρ | Nhận định |
| --- | --- | --- | --- |
| 1 | 2,500 | 1,333 | ρ > 1: hàng đợi tăng vô hạn, **không đáp ứng** |
| 4 | 6,667 | 0,500 | Đáp ứng |
| 8 | 8,889 | 0,375 | Đáp ứng |

Lô 1 bị loại ngay: GPU chỉ phục vụ 2,5 req/s trong khi có 3,33 req/s đến, nên hàng đợi dài thêm ~0,83 yêu cầu mỗi giây. Mô phỏng 1 giờ xác nhận độ trễ trung bình tăng tới hàng trăm giây và GPU bận 100%.

## 2. Điều công thức một mình không cho thấy

`μ = B/T(B)` giả định lô **luôn đầy**. Điều này không đúng ở tải này. Số yêu cầu kỳ vọng đến trong cửa sổ 50 ms là `λ×W = 0,167`, nên nếu chỉ dựa vào cửa sổ thì lô trung bình chỉ khoảng 1,17. Để gom đủ 4 yêu cầu cần `(4−1)/λ = 0,9 s`, đủ 8 yêu cầu cần `(8−1)/λ = 2,1 s`, đều dài hơn nhiều so với 50 ms. Lô lớn chỉ hình thành khi GPU đang bận và hàng đợi tự tích tụ.

Hệ quả: mô phỏng cho thấy lô trung bình thực tế ≈ 2,1 (B = 4) và ≈ 2,2 (B = 8), GPU bận **≈ 84%**, chứ không phải 50% hay 37,5% như ρ danh nghĩa. Nếu nội suy tuyến tính thời gian lô trung gian (cận lạc quan) thì GPU bận ≈ 80%; kết luận không đổi. Vì vậy ρ ở bảng tính nên đọc là **cận dưới lý tưởng** của mức sử dụng, và biên an toàn thực tế mỏng hơn nhiều so với vẻ ngoài. Tải của tính năng "tóm tắt bệnh án" dùng chung GPU chưa được tính, nên biên thật còn mỏng hơn nữa.

## 3. Chọn B = 4 hay B = 8

Ở tải thường, hai cấu hình gần như tương đương (B = 4: TB 0,852 s, p95 1,220 s; B = 8: TB 0,909 s, p95 1,411 s). Khác biệt xuất hiện khi tải tăng:

| Hệ số tải | B | Lô TB | GPU bận | TB (s) | p95 (s) |
| --- | --- | --- | --- | --- | --- |
| ×1,5 (5,00 req/s) | 4 | 3,07 | 94,3% | 1,041 | 1,674 |
| ×1,5 | 8 | 3,63 | 91,9% | 1,118 | 1,697 |
| ×2,0 (6,67 req/s) | 4 | 4,00 | 100% | **25,1** (không hội tụ) | **41,4** |
| ×2,0 | 8 | 5,61 | 95,5% | 1,351 | 1,953 |
| ×2,5 (8,33 req/s) | 4 | 4,00 | 100% | **471** (không hội tụ) | **878** |
| ×2,5 | 8 | 7,50 | 98,9% | 2,852 | 7,764 |

Với B = 4, `μ(4) = 6,667` bằng đúng λ ở ×2,0 (ρ = 1) nên mất ổn định; với B = 8, `μ(8) = 8,889` còn chịu được ×2,0 và gần ngưỡng ở ×2,5. Phải trả giá ~0,06 s (TB) và ~0,19 s (p95) ở tải thường. Con số 25 s và 471 s chỉ có nghĩa "hàng đợi không ổn định", không phải số đo tin cậy.

## 4. Sensitivity Point: `MAX_WAIT_TIME`

Tham số này là Sensitivity Point vì thay đổi nó theo cấp số mười làm lô trung bình, độ trễ và mức bận của GPU thay đổi rõ rệt:

| MAX_WAIT | Lô TB | GPU bận | TB (s) | p95 (s) |
| --- | --- | --- | --- | --- |
| 1 ms (B = 8, tải thường) | 1,96 | 89,6% | 0,836 | 1,320 |
| 50 ms | 2,20 | 83,8% | 0,909 | 1,411 |
| 500 ms | 4,13 | 57,5% | 1,351 | 2,000 |
| 1 ms (B = 8, tải ×2,0) | 5,19 | 99,7% | 1,309 | 1,913 |
| 50 ms | 5,61 | 95,5% | 1,351 | 1,953 |
| 500 ms | 7,46 | 80,1% | 1,494 | 2,165 |

- **Tăng lên 500 ms:** lô lớn hơn, GPU rảnh hơn (57,5% so với 83,8%), nhưng độ trễ trung bình tăng ≈ 0,44 s và p95 tăng ≈ 0,59 s ở tải thường. Với λ = 3,33 req/s thông lượng vốn đã đủ, nên phần được lợi chỉ là chỗ trống GPU, còn mọi bác sĩ đều chịu chậm hơn.
- **Giảm xuống 1 ms:** độ trễ tốt nhất (TB 0,836 s) nhưng GPU gần bão hòa (89,6% ở tải thường, 99,7% ở tải ×2,0), tức là dồn nhiều lô nhỏ kém hiệu quả và mất biên chịu tải. Lô vẫn lớn hơn 1 vì hàng đợi tích tụ khi GPU bận.

**Đây có phải Trade-off Point không?** Có. `MAX_WAIT_TIME` tác động ngược chiều lên hai thuộc tính: tăng nó làm **xấu độ trễ** nhưng **cải thiện hiệu quả sử dụng GPU/chi phí phần cứng và dư địa chịu tải**; giảm nó làm ngược lại. Lưu ý đề nêu cặp "Performance (độ trễ) và Performance (thông lượng)/chi phí phần cứng": cả hai cùng thuộc nhóm Performance/Cost nhưng đi ngược nhau, nên vẫn là điểm đánh đổi. Ở tải hiện tại, giá trị 50 ms đổi ≈ 0,07 s độ trễ trung bình lấy ≈ 6 điểm phần trăm dư địa GPU (so với 1 ms).

## 5. Kết luận

<!-- Rà soát: bản cũ kết luận B = 8 mà chưa so với TTFT của Lab 1. Đối chiếu TTFT ≤ 1,5 s (p95) và truy xuất ≤ 200 ms (Lab 1, ASR-01) cho thấy B = 8 vượt ngân sách (1,411 + 0,2 = 1,611 s) còn B = 4 đạt (1,220 + 0,2 = 1,420 s) → đổi kết luận sang B = 4. -->

Cấu hình đề xuất: **`MAX_BATCH_SIZE = 4`, `MAX_WAIT_TIME = 50 ms`**, hàng đợi có giới hạn. Lý do:

1. Loại B = 1 vì ρ = 1,33 > 1.
2. Ở tải cam kết của ASR-01 (100 kết nối, λ = 3,33 req/s), B = 4 giữ TTFT ước lượng trong 1,5 s (p95 1,220 s + 0,2 s truy xuất = 1,420 s), còn B = 8 cho 1,611 s, với giả định bậc thang bảo thủ. Với giả định nội suy tuyến tính (cận lạc quan) thì cả hai đều đạt (1,294 s và 1,313 s). Vậy B = 4 là cấu hình **đạt TTFT dưới cả hai giả định**, còn B = 8 chỉ đạt dưới giả định lạc quan. <!-- Rà soát 2: bản trước nói B = 4 là "cấu hình duy nhất" đạt, không đúng khi xét giả định nội suy. -->
3. B = 4 có headroom thông lượng 2x (μ = 6,67 so với λ = 3,33) và độ trễ thấp hơn B = 8.
4. 50 ms nằm giữa 1 ms (GPU gần bão hòa, lô gần 1) và 500 ms (p95 1,569 s, vượt TTFT khi cộng truy xuất).

Đánh đổi chấp nhận: B = 4 mất ổn định ở tải ×2,0, trong khi B = 8 chịu được. Tải ×2,0 nằm ngoài phạm vi ASR-01, nên rủi ro được kiểm soát bằng hàng đợi có giới hạn và giới hạn tần suất (trả 429/503 thay vì để hàng đợi tăng vô hạn). Nếu đo thực tế cho thấy tải thường xuyên vượt ×1,5, cần xem lại ADR-0003. Quyết định ghi ở `adr/0003-cau-hinh-dynamic-batching.md`.

## 6. Hạn chế cần nêu khi bảo vệ

1. `T(B)` là giả định của đề; thời gian lô 2–3 và 5–7 không có trong đề (mô phỏng dùng bậc thang bảo thủ, đối chiếu nội suy tuyến tính). Hai giả định cùng kết luận về ρ và về thứ tự p95 (B = 4 thấp hơn B = 8), nhưng khác nhau ở việc B = 8 có vượt TTFT hay không. Kết luận "B = 8 không đạt TTFT" phụ thuộc giả định, cần đo T(2..7) thật.
2. Tải được mô hình hóa là tiến trình Poisson; thực tế 100 bác sĩ có thể gửi theo đợt (burst) khắc nghiệt hơn.
3. "Độ trễ" là thời điểm lô hoàn tất, **không phải TTFT**; TTFT nhỏ hơn hoặc bằng giá trị này nên đây là cận trên bảo thủ. Đã so với TTFT ≤ 1,5 s (p95) của Lab 1 ở mục 5.
4. Chưa tính tính năng "tóm tắt bệnh án" và chưa kiểm tra VRAM 24 GB cho lô 4 (bộ nhớ KV cache).
