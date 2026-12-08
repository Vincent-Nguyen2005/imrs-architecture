"""Mô phỏng sự kiện rời rạc (discrete-event) cho Dynamic Batching - Lab 5, Nhiệm vụ 4 (mở rộng tùy chọn).
Chỉ dùng thư viện chuẩn. Chạy: python3 batching_sim.py

Vì sao không dùng asyncio thời gian thực: mô phỏng 1 giờ vận hành bằng sleep thật là không khả thi,
nên dùng đồng hồ ảo (virtual clock). Kết quả lặp lại được nhờ seed cố định.

GIẢ ĐỊNH (lấy từ đề Lab 5 trừ khi ghi chú khác):
- 100 bác sĩ, mỗi người 1 câu hỏi / 30 s  => tải đến trung bình LAMBDA = 100/30 req/s.
  Mô hình hóa là tiến trình Poisson (GIẢ ĐỊNH của người làm bài, đề không nói).
- Thời gian GPU xử lý một lô: kích thước 1 -> 0.4 s; 4 -> 0.6 s; 8 -> 0.9 s (đề cho).
- Kích thước 2,3 và 5,6,7 KHÔNG có trong đề: lấy thời gian của mốc đề cho lớn hơn gần nhất
  (2,3 -> 0.6 ; 5,6,7 -> 0.9). Đây là ước lượng bảo thủ (thực tế có thể nhanh hơn).
  Phần [D] chạy lại với nội suy tuyến tính giữa các mốc (cận lạc quan) để có KHOẢNG giá trị.
- Chính sách gom lô: khi GPU rảnh và hàng đợi có yêu cầu:
    + đã có đủ MAX_BATCH yêu cầu -> chạy ngay;
    + chưa đủ -> chờ tối đa MAX_WAIT (tính từ mốc muộn hơn của: yêu cầu đầu tiên đến / GPU rảnh),
      rồi chạy với những yêu cầu đang có (hoặc chạy sớm nếu lô đầy).
- 'Độ trễ' = thời điểm lô hoàn tất - thời điểm yêu cầu đến (độ trễ hoàn tất lô).
  Đề không tách TTFT khỏi tổng thời gian lô, nên KHÔNG được đọc con số này là TTFT.
- Mô phỏng chỉ có 1 GPU và chỉ có tải 'trợ lý tra cứu'; tải của tính năng 'tóm tắt bệnh án' chưa được tính.
"""
import random
import statistics

LAMBDA = 100 / 30.0
T = {1: 0.4, 4: 0.6, 8: 0.9}


INTERP = False  # False = bảo thủ (bậc thang); True = nội suy tuyến tính giữa các mốc đề cho (cận lạc quan)


def service_time(n):
    if INTERP:
        if n <= 1:
            return T[1]
        if n <= 4:
            return T[1] + (T[4] - T[1]) * (n - 1) / 3.0
        if n <= 8:
            return T[4] + (T[8] - T[4]) * (n - 4) / 4.0
        raise ValueError(n)
    for k in (1, 4, 8):
        if n <= k:
            return T[k]
    raise ValueError(n)


def simulate(max_batch, max_wait, sim_seconds=3600.0, seed=2026, lam=LAMBDA):
    rnd = random.Random(seed)
    t, arrivals = 0.0, []
    while True:
        t += rnd.expovariate(lam)
        if t > sim_seconds:
            break
        arrivals.append(t)
    i, n = 0, len(arrivals)
    gpu_free = 0.0
    lat, sizes, busy = [], [], 0.0
    while i < n:
        start_ready = max(gpu_free, arrivals[i])        # có >=1 yêu cầu và GPU rảnh
        deadline = start_ready + max_wait               # hạn gom lô
        j = i
        while j < n and arrivals[j] <= start_ready:     # số yêu cầu đã có mặt
            j += 1
        if j - i >= max_batch:
            fire = start_ready
            size = max_batch
        else:
            while j < n and arrivals[j] <= deadline and (j - i) < max_batch:
                j += 1
            size = j - i
            fire = arrivals[j - 1] if size >= max_batch else deadline
            fire = max(fire, start_ready)
        done = fire + service_time(size)
        for k in range(i, i + size):
            lat.append(done - arrivals[k])
        sizes.append(size)
        busy += service_time(size)
        gpu_free = done
        i += size
    lat.sort()

    def pct(q):
        return lat[min(len(lat) - 1, int(q * len(lat)))]

    return dict(max_batch=max_batch, max_wait_ms=int(round(max_wait * 1000)), n=len(lat),
                avg_batch=statistics.mean(sizes), gpu_util=busy / max(gpu_free, sim_seconds),
                mean=statistics.mean(lat), p95=pct(0.95), p99=pct(0.99), max=lat[-1])


def row(r):
    return "%-2d | %6d ms | %5d | %8.2f | %7.1f%% | %8.3f | %7.3f | %7.3f | %7.3f" % (
        r['max_batch'], r['max_wait_ms'], r['n'], r['avg_batch'], 100 * r['gpu_util'],
        r['mean'], r['p95'], r['p99'], r['max'])


if __name__ == "__main__":
    hdr = "B  | MAX_WAIT | n_req | batch TB | GPU busy | mean (s) | p95 (s) | p99 (s) | max (s)"
    print("Tai: LAMBDA = %.4f req/s, mo phong 3600 s, seed=2026" % LAMBDA)
    print("\n[A] MAX_WAIT = 50 ms, MAX_BATCH thay doi")
    print(hdr)
    print("-" * len(hdr))
    for b in (1, 4, 8):
        print(row(simulate(b, 0.050)))
    print("\n[B] Do nhay MAX_WAIT_TIME (MAX_BATCH = 4)")
    print(hdr)
    print("-" * len(hdr))
    for w in (0.001, 0.050, 0.500):
        print(row(simulate(4, w)))
    print("\n[C] Chiu tai dot bien, MAX_WAIT = 50 ms")
    print(hdr)
    print("-" * len(hdr))
    for mult in (1.5, 2.0, 2.5):
        for b in (4, 8):
            r = simulate(b, 0.050, lam=LAMBDA * mult)
            print("x%.1f lam=%.2f req/s | %s" % (mult, LAMBDA * mult, row(r)))

    print("\n[D] Do nhay theo gia dinh thoi gian lo trung gian (MAX_WAIT = 50 ms)")
    print("    (bac thang = bao thu ; noi suy = can lac quan)")
    print(hdr)
    print("-" * len(hdr))
    for interp in (False, True):
        INTERP = interp
        for mult in (1.0, 2.0, 2.5):
            for b in (4, 8):
                r = simulate(b, 0.050, lam=LAMBDA * mult)
                print("%-9s x%.1f | %s" % ("noi suy" if interp else "bac thang", mult, row(r)))
    INTERP = False

    print("\n[E] Do nhay MAX_WAIT voi MAX_BATCH = 8 o tai binh thuong va tai x2.0 (bac thang)")
    print(hdr)
    print("-" * len(hdr))
    for mult in (1.0, 2.0):
        for w in (0.001, 0.050, 0.500):
            r = simulate(8, w, lam=LAMBDA * mult)
            print("x%.1f | %s" % (mult, row(r)))
