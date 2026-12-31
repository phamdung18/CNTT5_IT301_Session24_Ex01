"""Bốn mục kiểm tra cho Ahamove Batch Import CLI."""

import subprocess
import sys
import unittest
from pathlib import Path

from nhap_lo import (
    build_indexes,
    find_code,
    first_duplicate,
    import_batch,
    make_stock,
)


class TestNhapLo(unittest.TestCase):
    def test_normalize_and_first_duplicate(self):
        self.assertEqual(
            first_duplicate(["AH000201", " ah000202 ", "AH000203", "ah000202", "AH000201"]),
            (4, 2, "AH000202"),
        )

    def test_import_skips_stock_and_batch_duplicates(self):
        stock = make_stock()
        known, positions = build_indexes(stock)
        added, skipped = import_batch(
            stock,
            [" ah000201 ", "AH000101", "AH000201", "AH000202", "AH000202"],
            known,
            positions,
        )
        self.assertEqual(added, 2)
        self.assertEqual(skipped, ["AH000101", "AH000201", "AH000202"])
        self.assertEqual(stock[-2:], ["AH000201", "AH000202"])
        self.assertEqual(positions["AH000202"], 7)

    def test_invalid_batch_is_atomic_and_lookup_uses_position(self):
        stock = make_stock()
        known, positions = build_indexes(stock)
        with self.assertRaises(ValueError):
            import_batch(stock, ["AH000201", "SAI"], known, positions)
        self.assertEqual(stock, make_stock())
        self.assertEqual(find_code(" ah000105 ", known, positions), ("AH000105", 3))
        self.assertEqual(find_code("AH999999", known, positions), ("AH999999", None))


def test_main_process():
    script = Path(__file__).with_name("main.py")
    commands = (
        "1\n"
        "2\nAH000201, AH000202, ah000201\n"
        "2\nAH000301,AH000302\n"
        "3\nAH000201, AH000101, AH000201, ah000303\n"
        "3\nAH000401,SAI,AH000402\n"
        "4\nah000303\n"
        "4\nSAI\n"
        "5\n"
    )
    result = subprocess.run(
        [sys.executable, str(script)],
        input=commands,
        text=True,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "Lô 3 mã: mã thứ 3 lặp lại mã thứ 1 (AH000201)" in result.stdout
    assert "Lô 2 mã: không có mã lặp" in result.stdout
    assert "Đã nhập 2 mã, bỏ 2 mã trùng" in result.stdout
    assert "Mã bị bỏ: AH000101, AH000201" in result.stdout
    assert "Lỗi: Mã đơn không hợp lệ: SAI" in result.stdout
    assert "Mã AH000303 ở vị trí 7" in result.stdout
    assert "Hệ thống có 7 mã. Tạm biệt!" in result.stdout


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestNhapLo)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    test_main_process()
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("Đạt 4 mục kiểm tra.")
