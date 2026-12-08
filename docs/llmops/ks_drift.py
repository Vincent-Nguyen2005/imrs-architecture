"""Phat hien data drift bang kiem dinh Kolmogorov-Smirnov (Lab 7, phu luc).

Du lieu GIA LAP: do dai cau hoi (so tu) cua bac si. Khong dung du lieu that.
- baseline: tuan dau (phan phoi tham chieu, luu tu golden set / telemetry)
- week_ok : tuan hien tai, cung phan phoi
- week_drift: tuan hien tai sau khi khoa Nhi bat dau dung (cau hoi dai hon)
"""
import random

from scipy.stats import ks_2samp

ALPHA = 0.01  # nguong y nghia (quyet dinh thiet ke, ADR-0005)
rng = random.Random(2026)


def lengths(mu: float, sigma: float, n: int) -> list[int]:
    return [max(3, int(rng.gauss(mu, sigma))) for _ in range(n)]


baseline = lengths(18, 6, 2000)
week_ok = lengths(18, 6, 500)
week_drift = lengths(27, 9, 500)

for name, sample in [("week_ok", week_ok), ("week_drift", week_drift)]:
    res = ks_2samp(baseline, sample)
    drift = res.pvalue < ALPHA
    print(f"{name:<11} D={res.statistic:.3f} p={res.pvalue:.2e} "
          f"=> {'DRIFT: canh bao + chay lai golden set' if drift else 'khong drift'}")
