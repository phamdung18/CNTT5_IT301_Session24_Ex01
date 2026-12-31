"""Nghiệp vụ nhập lô mã đơn Ahamove."""

import re


INVALID_CODE = "Mã đơn không hợp lệ: {raw}"
EMPTY_BATCH = "Lô không có mã nào"


def make_stock():
    """Tạo danh sách năm mã đã có trong hệ thống."""
    return ["AH000101", "AH000102", "AH000105", "AH000109", "AH000112"]


def normalize(raw):
    """Bỏ khoảng trắng, viết hoa và kiểm tra định dạng mã đơn."""
    value = str(raw).strip().upper()
    if not re.fullmatch(r"AH\d{6}", value):
        raise ValueError(INVALID_CODE.format(raw=raw))
    return value


def normalize_batch(codes):
    """Chuẩn hóa toàn bộ lô trước khi xử lý, bảo đảm tính nguyên tử."""
    raw_codes = list(codes)
    if not raw_codes or all(not str(code).strip() for code in raw_codes):
        raise ValueError(EMPTY_BATCH)
    return [normalize(code) for code in raw_codes]


def first_duplicate(codes):
    """Trả (vị trí lặp, vị trí đầu tiên, mã) hoặc None.

    Vị trí được tính từ 1 và mã được chuẩn hóa trước khi so sánh.
    """
    normalized_codes = normalize_batch(codes)
    first_positions = {}
    for position, code in enumerate(normalized_codes, start=1):
        if code in first_positions:
            return position, first_positions[code], code
        first_positions[code] = position
    return None


def build_indexes(stock):
    """Tạo tập mã và từ điển vị trí 1-based tương ứng với stock."""
    known = set(stock)
    positions = {code: position for position, code in enumerate(stock, start=1)}
    return known, positions


def import_batch(stock, codes, known=None, positions=None):
    """Nhập lô hợp lệ vào stock; trả (số thêm, list mã bị bỏ).

    ``known`` và ``positions`` có thể truyền vào để tái sử dụng bảng băm của
    chương trình menu. Nếu không truyền, chúng được dựng từ stock.
    """
    normalized_codes = normalize_batch(codes)
    if known is None or positions is None:
        known, positions = build_indexes(stock)

    added_count = 0
    skipped = []
    for code in normalized_codes:
        if code in known:
            skipped.append(code)
            continue
        stock.append(code)
        known.add(code)
        positions[code] = len(stock)
        added_count += 1
    return added_count, skipped


def find_code(code, known, positions):
    """Tra mã bằng set/dict, trả vị trí 1-based hoặc None."""
    normalized_code = normalize(code)
    if normalized_code not in known:
        return normalized_code, None
    return normalized_code, positions[normalized_code]
