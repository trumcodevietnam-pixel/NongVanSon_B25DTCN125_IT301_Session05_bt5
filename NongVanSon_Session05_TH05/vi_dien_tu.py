"""Nghiệp vụ lịch sử giao dịch ví ZaloPay."""
import timeit

RECURSION_SAFE = 500
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. Định dạng số tiền theo kiểu Việt Nam."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Tính số dư bằng đệ quy theo chỉ số, không cắt list."""
    if i >= len(txs):
        return 0
    code, kind, amount = txs[i]
    value = amount if kind == "NAP" else -amount
    return value + net_rec(txs, i + 1)


def net_loop(txs):
    """Tính số dư bằng vòng lặp."""
    total = 0
    for code, kind, amount in txs:
        if kind == "NAP":
            total += amount
        else:
            total -= amount
    return total


def balance(txs):
    """Chọn cách tính an toàn theo số lượng giao dịch."""
    if len(txs) <= RECURSION_SAFE:
        return net_rec(txs), "đệ quy"
    return net_loop(txs), "vòng lặp"


def largest_spend(txs, i=0):
    """Tìm khoản CHI lớn nhất; bằng nhau giữ giao dịch xuất hiện trước."""
    if i >= len(txs):
        return None
    current = txs[i]
    best_rest = largest_spend(txs, i + 1)
    if current[1] != "CHI":
        return best_rest
    if best_rest is None or current[2] >= best_rest[2]:
        return current
    return best_rest


def add_tx(txs, kind_text, amount_text):
    """Thêm giao dịch mới. Báo ValueError với thông báo đúng yêu cầu."""
    kind = kind_text.strip().upper()
    if kind not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")
    try:
        amount = int(amount_text)
    except (TypeError, ValueError):
        raise ValueError("Số tiền phải là số nguyên dương")
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    current_balance = net_loop(txs)
    if kind == "CHI" and amount > current_balance:
        raise ValueError(f"Số dư không đủ: còn {money(current_balance)}")
    next_number = len(txs) + 1
    tx = [f"ZP{next_number:03d}", kind, amount]
    txs.append(tx)
    return tx


def benchmark(sizes, number=20):
    """Đo thời gian trung bình mỗi lần gọi bằng timeit, đơn vị ms."""
    rows = []
    for n in sizes:
        txs = make_big_txs(n)
        rec_time = timeit.timeit(lambda: net_rec(txs), number=number) * 1000 / number
        loop_time = timeit.timeit(lambda: net_loop(txs), number=number) * 1000 / number
        rows.append((n, rec_time, loop_time))
    return rows


def recursion_fails(n):
    """Kiểm tra bản đệ quy có vượt giới hạn ngăn xếp hay không."""
    try:
        net_rec(make_big_txs(n))
        return False
    except RecursionError:
        return True
