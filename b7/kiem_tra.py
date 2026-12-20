"""Kiem tra nghiep vu va CLI cua Vexere Route Search."""

import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

from tim_ve import SearchV1, SearchV2, make_station, workload


class KiemTraTimVe(unittest.TestCase):
    def test_tuyen_con_cho_va_chuan_hoa(self):
        search = SearchV1(make_station())
        self.assertEqual(
            [(trip.trip_id, trip.seats) for trip in search.find(" Hà Nội ", "sa pa")],
            [("VX101", 4), ("VX104", 12)],
        )
        self.assertEqual(search.find("Sa Pa", "Hà Nội"), [search.station.trips[4]])
        self.assertEqual(search.find("Đà Lạt", "Hà Nội"), [])

    def test_dat_cho_loi_khong_lam_doi_so_cho(self):
        search = SearchV1(make_station())
        search.book("vx101", 2)
        self.assertEqual(search.station.trips[0].seats, 2)
        with self.assertRaisesRegex(ValueError, "Chuyến VX101 chỉ còn 2 chỗ"):
            search.book("VX101", 3)
        self.assertEqual(search.station.trips[0].seats, 2)
        for qty in (0, 6, "hai"):
            with self.subTest(qty=qty):
                with self.assertRaisesRegex(ValueError, "Số vé phải từ 1 đến 5"):
                    search.book("VX104", qty)
        with self.assertRaisesRegex(ValueError, "Không tìm thấy chuyến"):
            search.book("KHONGCO", 1)

    def test_chuyen_va_so_cho_duoc_chia_se_khi_doi_giai_phap(self):
        station = make_station()
        search_v1 = SearchV1(station)
        search_v2 = SearchV2(station)
        search_v1.book("VX104", 5)
        self.assertEqual(search_v2.find("Hà Nội", "Sa Pa")[1].seats, 7)
        search_v2.book("VX104", 2)
        self.assertEqual(search_v1.snapshot()[3].seats, 5)
        search_v2.book("VX101", 4)
        self.assertEqual(
            [trip.trip_id for trip in search_v1.find("Hà Nội", "Sa Pa")],
            ["VX104"],
        )

    def test_search_v2_100k_chuyen_va_luot_tim_giu_duoi_hai_giay(self):
        bat_dau = time.perf_counter()
        station = workload(100_000)
        search = SearchV2(station)
        for trip in station.trips:
            self.assertEqual(search.find(trip.origin, trip.destination), [trip])
            search.book(trip.trip_id, 1)
        thoi_gian = time.perf_counter() - bat_dau
        self.assertLess(thoi_gian, 2.0, f"100.000 lượt mất {thoi_gian:.3f}s")
        self.assertTrue(all(trip.seats == 1 for trip in station.trips))

    def test_cli_tu_xu_ly_du_lieu_sai_va_in_thong_bao(self):
        du_lieu = (
            "1\nHà Nội\nSa Pa\n"
            "1\nĐà Lạt\nHà Nội\n"
            "2\nvx101\n2\n"
            "2\nVX101\n3\n"
            "2\nVX104\n7\n"
            "2\nKHONGCO\n1\n"
            "2\nVX104\nabc\n"
            "3\n2\n"
            "1\nHà Nội\nSa Pa\n"
            "4\n"
            "3\n9\n"
            "9\n"
            "1\nSa Pa\nHà Nội\n"
            "5\n"
        )
        moi_truong = os.environ.copy()
        moi_truong["PYTHONIOENCODING"] = "utf-8"
        tien_trinh = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("main.py"))],
            input=du_lieu,
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=True,
            env=moi_truong,
        )
        self.assertIn("Còn chỗ: VX101 (4 chỗ), VX104 (12 chỗ)", tien_trinh.stdout)
        self.assertIn("Không có chuyến còn chỗ từ Đà Lạt đến Hà Nội", tien_trinh.stdout)
        self.assertIn("Đã giữ chỗ trên VX101. Còn 2 chỗ.", tien_trinh.stdout)
        self.assertIn("Lỗi: Chuyến VX101 chỉ còn 2 chỗ", tien_trinh.stdout)
        self.assertIn("Lỗi: Số vé phải từ 1 đến 5", tien_trinh.stdout)
        self.assertIn("Lỗi: Không tìm thấy chuyến KHONGCO", tien_trinh.stdout)
        self.assertIn("Đã chọn SearchV2.", tien_trinh.stdout)
        self.assertIn("Lựa chọn không hợp lệ.", tien_trinh.stdout)
        self.assertIn("Còn chỗ: VX105 (6 chỗ)", tien_trinh.stdout)
        self.assertIn("n | giải pháp 1 (ms) | giải pháp 2 (ms)", tien_trinh.stdout)
        self.assertIn("2000 |", tien_trinh.stdout)
        self.assertIn("4000 |", tien_trinh.stdout)
        self.assertIn("8000 |", tien_trinh.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
