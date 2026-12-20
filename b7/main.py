"""Menu dong lenh Vexere Route Search CLI."""

import sys

from tim_ve import SearchV1, SearchV2, do_benchmark, make_station


if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def in_menu() -> None:
    print("===== VEXERE - TÌM VÉ XE KHÁCH =====")
    print("1. Tìm chuyến còn chỗ")
    print("2. Giữ chỗ")
    print("3. Chọn giải pháp tìm kiếm")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def chay() -> None:
    station = make_station()
    search_v1 = SearchV1(station)
    search_v2 = SearchV2(station)
    giai_phap_hien_tai = search_v1

    while True:
        in_menu()
        try:
            lua_chon = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if lua_chon == "1":
            try:
                origin = input("Điểm đi: ")
                dest = input("Điểm đến: ")
            except EOFError:
                break
            trips = giai_phap_hien_tai.find(origin, dest)
            if trips:
                ket_qua = ", ".join(
                    f"{trip.trip_id} ({trip.seats} chỗ)" for trip in trips
                )
                print(f"Còn chỗ: {ket_qua}")
            else:
                print(
                    f"Không có chuyến còn chỗ từ {origin.strip()} "
                    f"đến {dest.strip()}"
                )
        elif lua_chon == "2":
            try:
                trip_id = input("Mã chuyến: ")
                qty_text = input("Số vé: ")
                try:
                    qty = int(qty_text)
                except ValueError:
                    raise ValueError("Số vé phải từ 1 đến 5") from None
                trip = giai_phap_hien_tai.book(trip_id, qty)
                print(f"Đã giữ chỗ trên {trip.trip_id}. Còn {trip.seats} chỗ.")
            except EOFError:
                break
            except ValueError as loi:
                print(f"Lỗi: {loi}")
        elif lua_chon == "3":
            print("===== CHỌN GIẢI PHÁP TÌM KIẾM =====")
            print("1. SearchV1")
            print("2. SearchV2")
            print("3. Quay lại")
            try:
                lua_chon_phu = input("Chọn giải pháp (1-3): ").strip()
            except EOFError:
                break
            if lua_chon_phu == "1":
                giai_phap_hien_tai = search_v1
                print("Đã chọn SearchV1.")
            elif lua_chon_phu == "2":
                giai_phap_hien_tai = search_v2
                print("Đã chọn SearchV2.")
            elif lua_chon_phu != "3":
                print("Lựa chọn không hợp lệ.")
        elif lua_chon == "4":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, thoi_gian_v1, thoi_gian_v2 in do_benchmark():
                print(f"{n} | {thoi_gian_v1:.1f} | {thoi_gian_v2:.1f}")
        elif lua_chon == "5":
            break
        else:
            print("Lựa chọn không hợp lệ.")
        print()


if __name__ == "__main__":
    chay()
