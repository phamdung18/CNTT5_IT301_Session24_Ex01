"""Giao diện dòng lệnh Ahamove Batch Import CLI."""

import sys

from nhap_lo import (
    EMPTY_BATCH,
    build_indexes,
    find_code,
    first_duplicate,
    import_batch,
    make_stock,
    normalize_batch,
)


def print_menu():
    print("1. Xem các mã đã nhập")
    print("2. Kiểm tra lô")
    print("3. Nhập lô")
    print("4. Tra một mã")
    print("5. Thoát")


def read_batch():
    text = input("Các mã (cách nhau bởi dấu phẩy): ")
    if not text.strip():
        raise ValueError(EMPTY_BATCH)
    parts = [part.strip() for part in text.split(",")]
    if any(not part for part in parts):
        raise ValueError(EMPTY_BATCH)
    return parts


def show_stock(stock):
    for position, code in enumerate(stock, start=1):
        print(f"{position}. {code}")
    print(f"Có {len(stock)} mã")


def handle_check_batch():
    try:
        codes = read_batch()
        duplicate = first_duplicate(codes)
        if duplicate is None:
            print(f"Lô {len(codes)} mã: không có mã lặp")
            return
        duplicate_position, first_position, code = duplicate
        print(
            f"Lô {len(codes)} mã: mã thứ {duplicate_position} lặp lại "
            f"mã thứ {first_position} ({code})"
        )
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_import_batch(stock, known, positions):
    try:
        codes = read_batch()
        added_count, skipped = import_batch(stock, codes, known, positions)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã nhập {added_count} mã, bỏ {len(skipped)} mã trùng")
    if skipped:
        print(f"Mã bị bỏ: {', '.join(skipped)}")


def handle_find(known, positions):
    raw_code = input("Mã đơn: ")
    try:
        code, position = find_code(raw_code, known, positions)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    if position is None:
        print(f"Chưa có mã {code}")
    else:
        print(f"Mã {code} ở vị trí {position}")


def run():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    stock = make_stock()
    known, positions = build_indexes(stock)
    print("===== AHAMOVE - NHẬP LÔ MÃ ĐƠN =====")
    print_menu()
    while True:
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_stock(stock)
        elif choice == "2":
            handle_check_batch()
        elif choice == "3":
            handle_import_batch(stock, known, positions)
        elif choice == "4":
            handle_find(known, positions)
        elif choice == "5":
            print(f"Hệ thống có {len(stock)} mã. Tạm biệt!")
            break
        else:
            print("Lỗi: Chức năng phải là 1, 2, 3, 4 hoặc 5")
        print("\n[menu chính]")
        print_menu()


if __name__ == "__main__":
    run()
