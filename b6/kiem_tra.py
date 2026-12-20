"""Kiem tra cac chuc nang chinh cua Hasaki Cart Merge CLI."""

import subprocess
import os
import sys
import time
import unittest
from pathlib import Path

from gio_hang import (
    dan_nhieu_dong,
    do_bo_nho,
    tao_gio_hang,
    them_san_pham,
)


class KiemTraGioHang(unittest.TestCase):
    def test_gop_trung_va_giu_thu_tu(self):
        gio_hang = tao_gio_hang()
        self.assertEqual(them_san_pham(gio_hang, "srm0101 x3"), 5)
        self.assertEqual(list(gio_hang.items()), [("SRM0101", 5), ("TONER22", 1)])

    def test_tu_choi_qua_50_va_dan_nguyen_tu(self):
        gio_hang = tao_gio_hang()
        with self.assertRaisesRegex(ValueError, "Mỗi sản phẩm tối đa 50 cái: SRM0101"):
            them_san_pham(gio_hang, "SRM0101 x49")
        self.assertEqual(gio_hang, {"SRM0101": 2, "TONER22": 1})
        with self.assertRaisesRegex(ValueError, "Dòng sản phẩm sai dạng: BAD"):
            dan_nhieu_dong(gio_hang, "KEM1 x2;BAD")
        with self.assertRaisesRegex(ValueError, "Mỗi sản phẩm tối đa 50 cái: SRM0101"):
            dan_nhieu_dong(gio_hang, "KEM1 x2;SRM0101 x49")
        self.assertEqual(gio_hang, {"SRM0101": 2, "TONER22": 1})

    def test_dong_sai_dinh_dang(self):
        for dong in (
            "KEM x2",
            "ABC x1",
            "ABCD x0",
            "ABCD x51",
            "ABCD x1.5",
            "ABKD x1",
            "",
        ):
            with self.subTest(dong=dong):
                with self.assertRaisesRegex(ValueError, "Dòng sản phẩm sai dạng:"):
                    them_san_pham(tao_gio_hang(), dong)

    def test_hieu_nang_gio_si_va_do_bo_nho(self):
        gio_hang = {}
        bat_dau = time.perf_counter()
        for chi_so in range(100_000):
            them_san_pham(gio_hang, f"SKU{chi_so % 20_000:05d} x1")
        thoi_gian = time.perf_counter() - bat_dau
        self.assertEqual(len(gio_hang), 20_000)
        self.assertTrue(all(so_luong == 5 for so_luong in gio_hang.values()))
        self.assertLess(thoi_gian, 2.0, f"100.000 lượt thêm mất {thoi_gian:.3f}s")
        so_do = do_bo_nho()
        self.assertEqual([dong[0] for dong in so_do], [1_000, 10_000, 100_000])
        self.assertTrue(all(all(kich_thuoc > 0 for kich_thuoc in dong[1:]) for dong in so_do))

    def test_cli_in_thong_bao_yeu_cau(self):
        duong_dan_main = Path(__file__).with_name("main.py")
        du_lieu = (
            "1\n"
            "2\nsrm0101 x3\n"
            "2\nSRM0101 x46\n"
            "2\nKEM x2\n"
            "4\nABCD x2;EFGH x3\n"
            "3\neFGh\n"
            "4\nIJKL x1;BAD\n"
            "3\nNOTFOUND\n"
            "9\n"
            "1\n"
            "5\n"
            "6\n"
        )
        moi_truong = os.environ.copy()
        moi_truong["PYTHONIOENCODING"] = "utf-8"
        tien_trinh = subprocess.run(
            [sys.executable, str(duong_dan_main)],
            input=du_lieu,
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=True,
            env=moi_truong,
        )
        self.assertIn("SRM0101 x2, TONER22 x1", tien_trinh.stdout)
        self.assertIn("Giỏ có SRM0101 x5.", tien_trinh.stdout)
        self.assertIn("Lỗi: Mỗi sản phẩm tối đa 50 cái: SRM0101", tien_trinh.stdout)
        self.assertIn("Lỗi: Dòng sản phẩm sai dạng: KEM x2", tien_trinh.stdout)
        self.assertIn("Lỗi: Dòng sản phẩm sai dạng: BAD", tien_trinh.stdout)
        self.assertIn("Lỗi: Giỏ không có NOTFOUND", tien_trinh.stdout)
        self.assertIn("Lựa chọn không hợp lệ.", tien_trinh.stdout)
        self.assertIn("Đã thêm các sản phẩm.", tien_trinh.stdout)
        self.assertIn("Đã bỏ sản phẩm.", tien_trinh.stdout)
        self.assertIn("n | list (byte) | set (byte) | dict (byte)", tien_trinh.stdout)
        self.assertIn("100000 | 800984 | 4194520 | 3844864", tien_trinh.stdout)
        self.assertNotIn("IJKL", tien_trinh.stdout)
        self.assertNotIn("EFGH", tien_trinh.stdout)
        self.assertIn("ABCD x2", tien_trinh.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
