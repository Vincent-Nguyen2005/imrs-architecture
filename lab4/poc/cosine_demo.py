"""Demo Rule-Based Embedder cho Lab 4 (mở rộng tùy chọn).

- Chỉ dùng thư viện chuẩn Python 3.10+, không cần pip install.
- 5 tài liệu GIẢ LẬP (không phải nội dung y khoa thật), vector đặc trưng 5 chiều,
  chuẩn hóa L2, tính Cosine Similarity, lọc theo allowed_role.
- Mục đích: minh họa (1) Cosine so sánh hướng chứ không phải độ dài,
  (2) pre-filter luôn đủ k kết quả hợp lệ, post-filter có thể ít hơn k.
"""
import math

DIMS = ["tim mạch", "đái tháo đường", "kháng sinh", "trẻ em", "dinh dưỡng"]
KEYWORDS = [
    ["tim", "huyết áp"],
    ["đường huyết", "đái tháo đường", "insulin"],
    ["kháng sinh", "nhiễm khuẩn"],
    ["trẻ em", "nhi khoa"],
    ["dinh dưỡng", "chế độ ăn", "thực đơn"],
]

# allowed_role: tập vai trò được phép đọc tài liệu (dữ liệu giả lập)
DOCS = [
    {"id": "D1", "title": "Phác đồ tăng huyết áp (giả lập)",
     "text": "tim huyết áp theo dõi huyết áp tim", "allowed_role": {"bác sĩ"}},
    {"id": "D2", "title": "Phác đồ đái tháo đường (giả lập)",
     "text": "đái tháo đường đường huyết insulin đường huyết", "allowed_role": {"bác sĩ"}},
    {"id": "D3", "title": "Phác đồ kháng sinh (giả lập)",
     "text": "kháng sinh nhiễm khuẩn kháng sinh", "allowed_role": {"bác sĩ"}},
    {"id": "D4", "title": "Hướng dẫn dinh dưỡng cho người đường huyết cao (giả lập)",
     "text": "dinh dưỡng chế độ ăn thực đơn đường huyết", "allowed_role": {"bác sĩ", "bệnh nhân"}},
    {"id": "D5", "title": "Hướng dẫn chăm sóc trẻ em nhiễm khuẩn (giả lập)",
     "text": "trẻ em nhi khoa nhiễm khuẩn chế độ ăn", "allowed_role": {"bác sĩ", "bệnh nhân"}},
]


def raw_vector(text: str) -> list[float]:
    t = text.lower()
    return [float(sum(t.count(k) for k in kws)) for kws in KEYWORDS]


def l2_normalize(v: list[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v))
    return v if n == 0 else [x / n for x in v]


def embed(text: str) -> list[float]:
    return l2_normalize(raw_vector(text))


def cosine(a: list[float], b: list[float]) -> float:
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0  # không có đặc trưng nào khớp: quy ước độ tương đồng 0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


INDEX = [(d, embed(d["text"])) for d in DOCS]


def search_prefilter(q: str, role: str, k: int):
    """Lọc theo quyền TRƯỚC khi xếp hạng: chỉ xếp hạng tài liệu role được phép."""
    qv = embed(q)
    cands = [(cosine(qv, v), d) for d, v in INDEX if role in d["allowed_role"]]
    return sorted(cands, key=lambda x: -x[0])[:k]


def search_postfilter(q: str, role: str, k: int):
    """Lấy top-k trên TOÀN kho rồi mới loại tài liệu không đủ quyền."""
    qv = embed(q)
    top = sorted(((cosine(qv, v), d) for d, v in INDEX), key=lambda x: -x[0])[:k]
    return [(s, d) for s, d in top if role in d["allowed_role"]]


def show(label, rows):
    print(f"  {label}: {len(rows)} kết quả")
    for s, d in rows:
        print(f"    {d['id']}  cos={s:.3f}  {d['title']}")


if __name__ == "__main__":
    K = 3
    queries = [
        ("Bệnh nhân tăng huyết áp cần theo dõi tim thế nào", "bác sĩ"),
        ("chế độ ăn cho người đường huyết cao", "bệnh nhân"),
        ("dùng kháng sinh khi nhiễm khuẩn", "bệnh nhân"),
    ]
    for q, role in queries:
        print(f"Câu hỏi: {q!r} | vai trò: {role} | k={K}")
        show("pre-filter ", search_prefilter(q, role, K))
        show("post-filter", search_postfilter(q, role, K))
        print()

    # Cosine so sánh HƯỚNG, không phụ thuộc ĐỘ DÀI vector
    a = [1.0, 2.0, 0.0, 0.0, 0.0]
    b = [10.0, 20.0, 0.0, 0.0, 0.0]  # cùng hướng, dài gấp 10 lần
    c = [2.0, -1.0, 0.0, 0.0, 0.0]   # vuông góc với a
    print("cosine(a, 10a) =", round(cosine(a, b), 6))
    print("cosine(a, c)   =", round(cosine(a, c), 6))
    print("khoảng cách Euclid(a, 10a) =", round(math.dist(a, b), 3), "(rất lớn dù cùng hướng)")
