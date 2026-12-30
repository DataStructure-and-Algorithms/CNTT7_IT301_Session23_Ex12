"""Phiếu phản biện tự động cho hàm "k mặt hàng bán chạy nhất" do trợ lý AI viết trên KiotViet."""
import random


def best_brute(sales, k):
    """Có sẵn. Bản đối chứng: k số lượng bán cao nhất, từ cao xuống thấp; k lớn hơn số mặt hàng thì trả tất cả."""
    return sorted(sales, reverse=True)[:k]


def ai_best_a(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản A."""
    sales.sort(reverse=True)
    return sales[:k]


def ai_best_b(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản B."""
    rest = list(sales)
    result = []
    for _ in range(k):
        best = max(rest)
        result.append(best)
        rest.remove(best)
    return result


def ai_best_c(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản C."""
    return sorted(sales)[-k:]


def ai_best_d(sales, k):
    """Có sẵn. Mã do trợ lý AI viết, bản D."""
    return sorted(sales, reverse=True)[:k]


def make_cases(seed, count):
    """Có sẵn. count bộ (sales, k): 0 đến 6 số từ 0 đến 9; k từ 0 đến số mặt hàng cộng 1."""
    rng = random.Random(seed)
    cases = []
    for _ in range(count):
        sales = [rng.randint(0, 9) for _ in range(rng.randint(0, 6))]
        cases.append((sales, rng.randint(0, len(sales) + 1)))
    return cases


TABLE = [(([], 0), []), (([7], 1), [7]), (([5, 5, 5], 2), [5, 5]), (([3, 9, 4], 2), [9, 4]), (([3, 9], 5), [9, 3]), (([3, 9], 0), [])]



def table_step(func, table):
    """Bước 2: list số thứ tự (từ 1) các dòng ((sales, k), expected) không đạt; hàm báo lỗi cũng là không đạt."""
    failures = []
    for row_number, ((sales, k), expected) in enumerate(table, start=1):
        # Mỗi lần gọi nhận bản sao để hàm đang kiểm tra không làm hỏng bảng.
        try:
            actual = func(list(sales), k)
        except Exception:
            failures.append(row_number)
            continue
        if actual != expected:
            failures.append(row_number)
    return failures


def compare_step(func, brute, cases):
    """Bước 3: số bộ (sales, k) làm func khác brute; func báo lỗi cũng tính là khác; mỗi hàm nhận bản sao."""
    wrong = 0
    for sales, k in cases:
        try:
            expected = brute(list(sales), k)
            actual = func(list(sales), k)
        except Exception:
            wrong += 1
            continue
        if actual != expected:
            wrong += 1
    return wrong


def side_effect_step(func, table):
    """List số thứ tự (từ 1) các dòng mà danh sách truyền vào bị đổi sau lời gọi; hàm báo lỗi vẫn được xét."""
    changed = []
    for row_number, ((sales, k), _) in enumerate(table, start=1):
        argument = list(sales)
        before = list(argument)
        try:
            func(argument, k)
        except Exception:
            # So sánh cả khi hàm thay đổi dữ liệu rồi mới phát sinh lỗi.
            pass
        if argument != before:
            changed.append(row_number)
    return changed


def decide(failed_rows, wrong, total, changed_rows):
    """Quyết định: "giữ" nếu cả ba bước đều sạch; "loại bỏ" nếu sai hơn nửa số bộ đối chiếu; còn lại "sửa"."""
    if wrong > total / 2:
        return "loại bỏ"
    if failed_rows or changed_rows:
        return "sửa"
    return "giữ"


def review(name, func, brute, table, cases):
    """Năm dòng của phiếu phản biện một hàm."""
    failed_rows = table_step(func, table)
    wrong = compare_step(func, brute, cases)
    changed_rows = side_effect_step(func, table)
    decision = decide(failed_rows, wrong, len(cases), changed_rows)

    passed = len(table) - len(failed_rows)
    table_line = f"  B2 test biên: {passed}/{len(table)} dòng đạt"
    if failed_rows:
        table_line += ", không đạt: dòng " + ", ".join(map(str, failed_rows))

    compare_line = f"  B3 đối chiếu: sai {wrong}/{len(cases)} bộ"
    if changed_rows:
        side_effect_line = "  tác dụng phụ: sửa dữ liệu ở dòng " + ", ".join(map(str, changed_rows))
    else:
        side_effect_line = "  tác dụng phụ: không"
    return [name, table_line, compare_line, side_effect_line, f"  quyết định: {decision}"]


if __name__ == "__main__":
    cases = make_cases(23, 200)
    for name, func in [("ai_best_a", ai_best_a), ("ai_best_b", ai_best_b), ("ai_best_c", ai_best_c), ("ai_best_d", ai_best_d)]:
        for line in review(name, func, best_brute, TABLE, cases):
            print(line)
