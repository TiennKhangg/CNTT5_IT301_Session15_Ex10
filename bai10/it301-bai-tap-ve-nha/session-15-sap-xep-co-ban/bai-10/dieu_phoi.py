"""Thứ tự lấy hàng cho kho Lazada theo mức ưu tiên và giờ đặt."""

LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]


def priority_rank(label):
    """Hạng của mức ưu tiên (0 = Hỏa tốc, 1 = Nhanh, 2 = Tiêu chuẩn), không phân biệt hoa thường và khoảng trắng; sai thì -1."""
    if not isinstance(label, str):
        return -1
    normalized = label.strip().lower()
    for idx, standard_label in enumerate(LABELS):
        if normalized == standard_label.lower():
            return idx
    return -1


def time_to_minutes(text):
    """Đổi "HH:MM" (00:00 đến 23:59) ra số phút từ 0 giờ; sai dạng thì -1."""
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        return -1
    hh, mm = text[:2], text[3:]
    if not (hh.isascii() and hh.isdigit() and mm.isascii() and mm.isdigit()):
        return -1
    hours, minutes = int(hh), int(mm)
    if not (0 <= hours <= 23 and 0 <= minutes <= 59):
        return -1
    return hours * 60 + minutes


def insertion_sort(items):
    """Sắp xếp tăng dần tại chỗ bằng Insertion sort; O(n) khi dữ liệu gần xếp xong."""
    for i in range(1, len(items)):
        key_item = items[i]
        j = i - 1
        # So sánh trực tiếp tuple (rank, minutes, code) theo đúng 3 quy tắc ưu tiên
        while j >= 0 and items[j] > key_item:
            items[j + 1] = items[j]
            j -= 1
        items[j + 1] = key_item


def dispatch_order(orders):
    """Các dòng thứ tự lấy hàng: đơn hợp lệ đã xếp, rồi các dòng "Bỏ qua ..." theo thứ tự nhận."""
    if not orders:
        return ["Không có đơn"]

    valid_items = []
    skipped = []
    for code, raw_label, raw_time in orders:
        rank = priority_rank(raw_label)
        if rank == -1:
            skipped.append(f"Bỏ qua {code}: mức ưu tiên '{raw_label}' không hợp lệ")
            continue

        minutes = time_to_minutes(raw_time)
        if minutes == -1:
            skipped.append(f"Bỏ qua {code}: giờ '{raw_time}' không hợp lệ")
            continue

        line = f"{code} | {LABELS[rank]} | {raw_time}"
        valid_items.append((rank, minutes, code, line))

    insertion_sort(valid_items)
    return [item[3] for item in valid_items] + skipped


if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))
