# Phân tích và thiết kế: thứ tự lấy hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `priority_rank(label)` | `label`: chuỗi (`str`) biểu diễn mức ưu tiên | `int`: `0` (`Hỏa tốc`), `1` (`Nhanh`), `2` (`Tiêu chuẩn`) | Bẫy 1 (`" hỏa tốc "`, `"NHANH"`): `0`, `1`. Bẫy 2 (`"Siêu tốc"`, `""`, khác `str`): `-1` |
| `time_to_minutes(text)` | `text`: chuỗi (`str`) dạng `"HH:MM"` | `int`: số phút từ `00:00` (`0` đến `1439`) | Bẫy 2 (`"24:00"`, `"8:05"`, `"07:60"`, `"ab:cd"`, `""`): `-1` |
| `dispatch_order(orders)` | `orders`: `list` các tuple `(code, label, time)` | `list[str]`: các dòng đơn hợp lệ đã xếp (`mã \| mức \| giờ`), theo sau là các dòng `"Bỏ qua ..."` theo thứ tự nhận | Bẫy 1: chuẩn hóa tên mức. Bẫy 2: tách đơn sai sang `"Bỏ qua ..."`, kiểm tra mức trước giờ. Bẫy 3: cùng mức & giờ xếp theo `code` tăng dần. Bẫy 4: không sửa `orders`; `orders == []` trả về `["Không có đơn"]`. Bẫy 5: 5.003 đơn xong dưới 1 giây |

## 2. Dữ liệu dùng để so sánh hai đơn

Mỗi đơn hợp lệ được biểu diễn bằng một **tuple 4 phần tử**:

`(rank, minutes, code, line)`

Trong đó:
- `rank`: `0` (`Hỏa tốc`), `1` (`Nhanh`), `2` (`Tiêu chuẩn`) — quy tắc 1.
- `minutes`: số phút từ `00:00` — quy tắc 2.
- `code`: mã đơn hàng (`str`) — quy tắc 3.
- `line`: chuỗi kết quả đã định dạng sẵn `f"{code} | {LABELS[rank]} | {raw_time}"`.

Vì Python so sánh tuple theo thứ tự từ điển (từng phần tử từ trái sang phải), hai đơn `a` và `b` chỉ cần **một phép so sánh** `a > b` là đã xét đủ cả 3 quy tắc (`rank` trước, rồi `minutes`, rồi `code`).

Mã giả:
```text
tạo tuple key_item = (rank, minutes, code, line)
khi so sánh: nếu item_j > key_item thì dịch item_j sang phải
```

## 3. Chọn thuật toán

Xét dữ liệu Bẫy 5: `n = 5.003` phần tử, trong đó 5.000 phần tử đầu đã xếp sẵn và 3 phần tử nhỏ nhất nằm ở cuối.

| Thuật toán | Số phép so sánh ước lượng (Bẫy 5) | Nhận xét |
|---|---|---|
| Selection sort | ~12.512.500 (`n(n-1)/2`) | Luôn duyệt toàn bộ phần còn lại ở mọi bước, chậm `O(n^2)`. |
| Bubble sort (có cờ dừng sớm) | ~12.500.000 | Mỗi lượt chỉ đẩy được phần tử nhỏ nhất ở cuối sang trái **1 vị trí**, nên cần tới ~5.000 lượt mới đưa được 3 đơn Hỏa tốc lên đầu. Cờ dừng sớm không giúp giảm số lượt. |
| Insertion sort | ~20.000 | 4.999 phần tử đầu chỉ tốn 1 phép so sánh/phần tử (~5.000); 3 phần tử cuối mỗi phần tử dịch qua ~5.000 vị trí (~15.000). Tổng ~20.000 phép so sánh, chạy trong vài mili-giây. |

**Lựa chọn:** **Insertion sort** vì dữ liệu thực tế của kho phần lớn thời gian đã gần đúng thứ tự, chỉ có vài đơn mới (thường là Hỏa tốc) thêm vào cuối; Insertion sort đạt `O(n)` trong trường hợp này.

## 4. Giải thuật từng bước và lưu đồ

**Các bước `dispatch_order(orders)`:**
- **B1:** Nếu `orders` rỗng, trả về `["Không có đơn"]`.
- **B2:** Khởi tạo `valid_items = []`, `skipped = []`.
- **B3:** Duyệt từng `(code, raw_label, raw_time)` trong `orders`:
  - Gọi `rank = priority_rank(raw_label)`. Nếu `rank == -1`, thêm `"Bỏ qua {code}: mức ưu tiên '{raw_label}' không hợp lệ"` vào `skipped` và sang đơn tiếp theo.
  - Gọi `minutes = time_to_minutes(raw_time)`. Nếu `minutes == -1`, thêm `"Bỏ qua {code}: giờ '{raw_time}' không hợp lệ"` vào `skipped` và sang đơn tiếp theo.
  - Tạo `line = f"{code} | {LABELS[rank]} | {raw_time}"` và thêm `(rank, minutes, code, line)` vào `valid_items`.
- **B4:** Gọi `insertion_sort(valid_items)` để sắp xếp tăng dần theo `(rank, minutes, code)`.
- **B5:** Trả về `[item[3] for item in valid_items] + skipped`.

```mermaid
flowchart TD
    A["Bắt đầu dispatch_order(orders)"] --> B{"orders rỗng?"}
    B -- Có --> C["Trả về ['Không có đơn']"]
    B -- Không --> D["Duyệt từng đơn (code, label, time)"]
    D --> E{"priority_rank(label) == -1?"}
    E -- Có --> F["Thêm vào skipped (lỗi mức ưu tiên)"]
    E -- Không --> G{"time_to_minutes(time) == -1?"}
    G -- Có --> H["Thêm vào skipped (lỗi giờ)"]
    G -- Không --> I["Thêm (rank, minutes, code, line) vào valid_items"]
    F --> D
    H --> D
    I --> D
    D -- Hết đơn --> J["insertion_sort(valid_items)"]
    J --> K["Trả về danh sách line hợp lệ + skipped"]
```

## 5. Chạy tay kịch bản

Các đơn hợp lệ theo thứ tự nhận (6 đơn):
1. `LZ1001` (`Tiêu chuẩn`, `08:05`) -> `(2, 485, "LZ1001")`
2. `LZ1002` (`Nhanh`, `08:20`) -> `(1, 500, "LZ1002")`
3. `LZ1003` (`Hỏa tốc`, `08:40`) -> `(0, 520, "LZ1003")`
4. `LZ1004` (`Nhanh`, `07:55`) -> `(1, 475, "LZ1004")`
5. `LZ1006` (`Hỏa tốc`, `08:40`) -> `(0, 520, "LZ1006")`
6. `LZ0999` (`Hỏa tốc`, `08:40`) -> `(0, 520, "LZ0999")`

List đơn hợp lệ sau mỗi lượt Insertion sort (`i = 1..5`):
- **Ban đầu:** `[LZ1001]`
- **Lượt `i = 1` (chèn `LZ1002`):** `[LZ1002, LZ1001]`
- **Lượt `i = 2` (chèn `LZ1003`):** `[LZ1003, LZ1002, LZ1001]`
- **Lượt `i = 3` (chèn `LZ1004`):** `[LZ1003, LZ1004, LZ1002, LZ1001]`
- **Lượt `i = 4` (chèn `LZ1006`):** `[LZ1003, LZ1006, LZ1004, LZ1002, LZ1001]`
- **Lượt `i = 5` (chèn `LZ0999`):** `[LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001]`

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `[]` | `['Không có đơn']` | `['Không có đơn']` |
| `[("LZ01", " hỏa tốc ", "08:00")]` | `['LZ01 \| Hỏa tốc \| 08:00']` | `['LZ01 \| Hỏa tốc \| 08:00']` |
| `[("LZ02", "Siêu tốc", "08:00"), ("LZ03", "Nhanh", "24:00")]` | `["Bỏ qua LZ02: mức ưu tiên 'Siêu tốc' không hợp lệ", "Bỏ qua LZ03: giờ '24:00' không hợp lệ"]` | `["Bỏ qua LZ02: mức ưu tiên 'Siêu tốc' không hợp lệ", "Bỏ qua LZ03: giờ '24:00' không hợp lệ"]` |
| `[("LZ04", "Nhanh", "8:05"), ("LZ05", "NHANH", "07:60")]` | `["Bỏ qua LZ04: giờ '8:05' không hợp lệ", "Bỏ qua LZ05: giờ '07:60' không hợp lệ"]` | `["Bỏ qua LZ04: giờ '8:05' không hợp lệ", "Bỏ qua LZ05: giờ '07:60' không hợp lệ"]` |
| `[("LZ1006", "Hỏa tốc", "08:40"), ("LZ0999", "Hỏa tốc", "08:40"), ("LZ1003", "Hỏa tốc", "08:40")]` | `['LZ0999 \| Hỏa tốc \| 08:40', 'LZ1003 \| Hỏa tốc \| 08:40', 'LZ1006 \| Hỏa tốc \| 08:40']` | `['LZ0999 \| Hỏa tốc \| 08:40', 'LZ1003 \| Hỏa tốc \| 08:40', 'LZ1006 \| Hỏa tốc \| 08:40']` |
| 5.000 đơn `Tiêu chuẩn` đã xếp + 3 đơn `Hỏa tốc` ở cuối | 3 đơn `Hỏa tốc` lên đầu, xong < 1 giây | Đạt (< 0.1 giây) |

## 7. Độ phức tạp

- **Thời gian:**
  - **Tốt nhất:** `O(n)` khi danh sách đã xếp sẵn (hoặc gần xếp xong với số phần tử lệch là hằng số nhỏ ở cuối), mỗi phần tử chỉ cần 1 phép so sánh.
  - **Xấu nhất:** `O(n^2)` khi các đơn hợp lệ có thứ tự ngược hoàn toàn với thứ tự cần xếp.
- **Bộ nhớ phụ:** `O(n)` để lưu `valid_items`, `skipped` và danh sách chuỗi kết quả trả về (không sửa `orders` ban đầu).
