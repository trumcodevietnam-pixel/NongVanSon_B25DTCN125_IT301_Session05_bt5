# Phân tích và thiết kế — ZaloPay Wallet History CLI

## 1. Input / Output và xử lý ngoại lệ

| Chức năng | Input | Output khi thành công | Edge case / thông báo |
|---|---|---|---|
| 1. Xem số dư | Danh sách giao dịch `[[mã, loại, tiền], ...]` | `Số dư: <tiền> (tính bằng <đệ quy hoặc vòng lặp>, <n> giao dịch)`; nếu n ≤ 500 in thêm khoản CHI lớn nhất | Danh sách rỗng có số dư 0; không có CHI in `Không có khoản chi.`; trên 500 giao dịch bỏ qua tìm khoản chi lớn nhất để tránh đệ quy sâu |
| 2. Nạp / chi | Loại NAP/CHI và số tiền | Sinh mã ZP tiếp theo, thêm giao dịch, in số dư mới | Loại sai: `Loại phải là NAP hoặc CHI`; tiền không phải số nguyên dương: `Số tiền phải là số nguyên dương`; chi vượt số dư: `Số dư không đủ: còn <tiền>`; chi bằng số dư được chấp nhận |
| 3. Nạp lịch sử dài | Không cần input | Nạp 20.000 giao dịch giả lập cùng 6 giao dịch mẫu, tổng 20.006 giao dịch | Dữ liệu dài dùng vòng lặp khi tính số dư, không gọi đệ quy |
| 4. Đo hiệu năng | n = 200, 400, 800 | Bảng thời gian ms và kiểm tra 5.000 giao dịch | `recursion_fails(5000)` trả True nếu bắt được `RecursionError` |
| 5. Thoát | Lựa chọn 5 | `Đã đăng xuất ví. Tạm biệt!` | Lựa chọn khác 1–5 in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; tiếp tục menu |

## 2. Luồng chương trình

1. Khởi tạo lịch sử bằng `make_txs()`.
2. In menu và nhận lựa chọn trong vòng lặp.
3. Chọn 1: gọi `balance(txs)`. Nếu lịch sử không quá `RECURSION_SAFE = 500`, dùng `net_rec`; nếu dài hơn, dùng `net_loop`. Khi lịch sử ngắn, gọi `largest_spend`.
4. Chọn 2: nhận loại và số tiền; `add_tx` chuẩn hóa loại, kiểm tra tiền, kiểm tra số dư rồi mới thêm giao dịch. Bắt `ValueError` ở menu để chương trình không dừng.
5. Chọn 3: nạp lịch sử giả lập dài gồm 20.000 giao dịch và 6 giao dịch mẫu.
6. Chọn 4: đo `net_rec` và `net_loop` bằng `timeit` với 200, 400, 800; thử đệ quy 5.000 giao dịch.
7. Chọn 5: in lời chào và kết thúc.

## 3. Call stack của `net_rec`

Ví dụ 3 giao dịch, `net_rec(txs, 0)` gọi lần lượt chỉ số 1, 2, 3. Khi tới i = 3, điều kiện cơ sở đúng và trả 0; các lời gọi trước lần lượt cộng giao dịch của mình khi quay lui.

```text
net_rec(txs, 0)  ← khung 1
  net_rec(txs, 1)  ← khung 2
    net_rec(txs, 2)  ← khung 3
      net_rec(txs, 3)  ← khung 4 (điều kiện dừng: trả 0)
```

Với n giao dịch, có tối đa n + 1 khung `net_rec` cùng tồn tại (tính cả khung ở điều kiện dừng). Mỗi khung giữ chỉ số và biến cục bộ nên bộ nhớ ngăn xếp phụ là O(n). Thời gian O(n).

Máy chạy bài này có `sys.getrecursionlimit() = 1000`. Với 5.000 giao dịch, số lời gọi lồng nhau vượt giới hạn nên Python ném `RecursionError: maximum recursion depth exceeded`. Giới hạn thực tế có thể thấp hơn hoặc khác theo môi trường và các lời gọi đang có trên stack.

## 4. Đo đệ quy và vòng lặp

Máy đo trong môi trường thực thi hiện tại, Python 3.13.5; thời gian là trung bình mỗi lần gọi, đo bằng `timeit` (ms). Kết quả có thể khác theo CPU và tải máy.

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---:|---:|---:|
| 200 | 0.042 | 0.008 |
| 400 | 0.076 | 0.013 |
| 800 | 0.179 | 0.025 |

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | O(n), nhưng gọi hàm nhiều lần nên có chi phí lớn hơn | O(n), thường nhanh hơn do không tạo nhiều frame hàm |
| Bộ nhớ phụ | O(n) do ngăn xếp lời gọi | O(1), chỉ giữ biến tổng và biến vòng lặp |
| An toàn lịch sử dài | Có giới hạn độ sâu, dễ gặp `RecursionError` | Không phụ thuộc độ sâu đệ quy, phù hợp lịch sử rất dài |

Không tăng `sys.setrecursionlimit()` để né lỗi vì giới hạn cao làm tăng nguy cơ tràn stack/native stack, có thể làm tiến trình Python bị crash thay vì nhận ngoại lệ có thể xử lý. Yêu cầu bài toán là giữ bản đệ quy cho dữ liệu ngắn và tự chuyển sang vòng lặp cho dữ liệu dài.

## 5. Độ phức tạp

- `net_rec`: thời gian O(n), bộ nhớ phụ O(n).
- `net_loop`: thời gian O(n), bộ nhớ phụ O(1).
- `largest_spend`: thời gian O(n), bộ nhớ phụ O(n) do đệ quy.
- `balance`: O(n) thời gian; O(n) bộ nhớ phụ ở nhánh đệ quy, O(1) ở nhánh vòng lặp.
- `add_tx`: tính số dư bằng vòng lặp O(n), thêm cuối list trung bình O(1).
- `benchmark`: đo riêng từng kích thước; không thay đổi lịch sử.
