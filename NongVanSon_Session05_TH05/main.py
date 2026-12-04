"""Chương trình menu dòng lệnh lịch sử ví ZaloPay."""
from vi_dien_tu import (
    make_txs, make_big_txs, money, balance, largest_spend,
    add_tx, benchmark, recursion_fails,
)

SIZES = (200, 400, 800)


def show_menu():
    """In menu chính."""
    print()
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def summary(txs):
    """In số dư và khoản chi lớn nhất nếu lịch sử đủ ngắn."""
    total, method = balance(txs)
    print(f"Số dư: {money(total)} (tính bằng {method}, {len(txs)} giao dịch)")
    if len(txs) <= 500:
        biggest = largest_spend(txs)
        if biggest is None:
            print("Không có khoản chi.")
        else:
            print(f"Khoản chi lớn nhất: {biggest[0]} {money(biggest[2])}")


def benchmark_menu():
    """In bảng so sánh tốc độ hai cách tính."""
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for n, rec_ms, loop_ms in benchmark(SIZES):
        print(f"{n} | {rec_ms:.3f} | {loop_ms:.3f}")
    result = "gặp RecursionError" if recursion_fails(5000) else "không gặp RecursionError"
    print(f"Đệ quy với 5000 giao dịch: {result}")


def main():
    """Chạy menu cho đến khi người dùng chọn thoát."""
    txs = make_txs()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            summary(txs)
        elif choice == "2":
            kind = input("Loại (NAP/CHI): ")
            amount = input("Số tiền (đồng): ")
            try:
                tx = add_tx(txs, kind, amount)
                print(f"Đã ghi {tx[0]}. Số dư: {money(balance(txs)[0])}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            # Nạp lịch sử giả lập dài cùng sáu giao dịch mẫu.
            txs = make_txs() + make_big_txs(20000)
            print(f"Đã nạp lịch sử {len(txs)} giao dịch.")
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã đăng xuất ví. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
