"""Bảng test cho hàm lọc hàng sắp hết trên KiotViet, và công cụ đánh giá một bảng test."""

GROUPS = ["rỗng", "một phần tử", "có trùng", "đã xếp hoặc đảo ngược", "không tồn tại"]


def low_stock(stock, threshold):
    """Có sẵn. Bản đúng: list mã hàng có tồn nhỏ hơn threshold, theo mã tăng dần; stock là list (mã, tồn)."""
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v1(stock, threshold):
    """Có sẵn. Bản lỗi 1."""
    return sorted(code for code, quantity in stock if quantity <= threshold)


def low_stock_v2(stock, threshold):
    """Có sẵn. Bản lỗi 2."""
    return [code for code, quantity in stock if quantity < threshold]


def low_stock_v3(stock, threshold):
    """Có sẵn. Bản lỗi 3."""
    if min(quantity for code, quantity in stock) >= threshold:
        return []
    return sorted(code for code, quantity in stock if quantity < threshold)


def low_stock_v4(stock, threshold):
    """Có sẵn. Bản lỗi 4."""
    return sorted(code for code, quantity in stock if 0 < quantity < threshold)


BUGGY = [low_stock_v1, low_stock_v2, low_stock_v3, low_stock_v4]
WEAK = [(([("SP01", 2), ("SP02", 9)], 5), ["SP01"]), (([("SP01", 1), ("SP02", 3), ("SP03", 8)], 4), ["SP01", "SP02"])]

CASES = [
    (([], 5), []),  # rỗng; bắt bản lỗi 3 (ValueError khi stock rỗng)
    (([("SP01", 5)], 5), []),  # một phần tử, không tồn tại; bắt bản lỗi 1 (tồn == ngưỡng)
    (([("SP02", 0), ("SP01", 0)], 3), ["SP01", "SP02"]),  # có trùng, đã xếp hoặc đảo ngược; bắt bản lỗi 2 (không xếp mã) & 4 (bỏ qua tồn == 0)
    (([("SP01", 2), ("SP02", 2)], 5), ["SP01", "SP02"]),  # có trùng, đã xếp hoặc đảo ngược
    (([("SP01", 8), ("SP02", 10)], 5), []),  # đã xếp hoặc đảo ngược, không tồn tại
]


def groups_of(case):
    """Các nhóm biên mà một dòng ((stock, threshold), expected) thuộc về, theo thứ tự của GROUPS."""
    (stock, _), expected = case
    result = []
    if len(stock) == 0:
        result.append("rỗng")
    if len(stock) == 1:
        result.append("một phần tử")
    quantities = [quantity for _, quantity in stock]
    if len(quantities) != len(set(quantities)):
        result.append("có trùng")
    if len(stock) >= 2:
        codes = [code for code, _ in stock]
        if codes == sorted(codes) or codes == sorted(codes, reverse=True):
            result.append("đã xếp hoặc đảo ngược")
    if len(stock) > 0 and len(expected) == 0:
        result.append("không tồn tại")
    return result


def missing_groups(cases):
    """Các nhóm biên chưa có dòng nào trong bảng, theo thứ tự của GROUPS."""
    present = set()
    for case in cases:
        present.update(groups_of(case))
    return [group for group in GROUPS if group not in present]


def first_kill(cases, func):
    """Số thứ tự (từ 1) của dòng đầu tiên làm func trả khác kết quả mong đợi hoặc báo lỗi; không có thì None."""
    for idx, ((stock, threshold), expected) in enumerate(cases, start=1):
        try:
            actual = func(list(stock), threshold)
        except Exception:
            return idx
        if actual != expected:
            return idx
    return None


def table_report(cases, reference, buggy):
    """Các dòng đánh giá bảng test: bản đúng, nhóm còn thiếu, từng bản lỗi bị bắt ở dòng nào."""
    ref_kill = first_kill(cases, reference)
    ref_status = "đạt cả" if ref_kill is None else f"sai ở dòng {ref_kill}"
    lines = [f"{len(cases)} dòng, bản đúng: {ref_status}"]

    missing = missing_groups(cases)
    missing_str = ", ".join(missing) if missing else "không"
    lines.append(f"nhóm còn thiếu: {missing_str}")

    for idx, func in enumerate(buggy, start=1):
        kill = first_kill(cases, func)
        status = f"bị bắt ở dòng {kill}" if kill is not None else "LỌT"
        lines.append(f"bản lỗi {idx}: {status}")
    return lines


if __name__ == "__main__":
    print("Bảng của đồng nghiệp:")
    for line in table_report(WEAK, low_stock, BUGGY):
        print(" ", line)
    print("Bảng của bạn:")
    for line in table_report(CASES, low_stock, BUGGY):
        print(" ", line)