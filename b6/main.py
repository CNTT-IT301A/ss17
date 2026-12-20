"""Giao dien dong lenh Hasaki Cart Merge CLI."""

from gio_hang import (
    bo_san_pham,
    dan_nhieu_dong,
    do_bo_nho,
    phan_tich_dong,
    tao_gio_hang,
    them_san_pham,
)


def in_gio_hang(gio_hang):
    if not gio_hang:
        print("Giỏ hàng trống.")
        return
    print(", ".join(f"{sku} x{so_luong}" for sku, so_luong in gio_hang.items()))


def in_menu():
    print("===== HASAKI - GIỎ HÀNG =====")
    print("1. Xem giỏ")
    print("2. Thêm sản phẩm")
    print("3. Bỏ sản phẩm")
    print("4. Dán nhiều dòng từ bảng tính")
    print("5. Đo bộ nhớ list, set, dict")
    print("6. Thoát")


def chay():
    gio_hang = tao_gio_hang()

    while True:
        in_menu()
        try:
            lua_chon = input("Chọn chức năng (1-6): ").strip()
        except EOFError:
            break

        if lua_chon == "1":
            in_gio_hang(gio_hang)
        elif lua_chon == "2":
            try:
                dong = input("Sản phẩm: ")
                sku, _ = phan_tich_dong(dong)
                so_luong_moi = them_san_pham(gio_hang, dong)
                print(f"Giỏ có {sku} x{so_luong_moi}.")
            except ValueError as loi:
                print(f"Lỗi: {loi}")
        elif lua_chon == "3":
            try:
                bo_san_pham(gio_hang, input("SKU: "))
                print("Đã bỏ sản phẩm.")
            except ValueError as loi:
                print(f"Lỗi: {loi}")
        elif lua_chon == "4":
            try:
                cac_dong = input("Dán các dòng: ")
                dan_nhieu_dong(gio_hang, cac_dong)
                print("Đã thêm các sản phẩm.")
            except ValueError as loi:
                print(f"Lỗi: {loi}")
        elif lua_chon == "5":
            print("n | list (byte) | set (byte) | dict (byte)")
            for n, kich_thuoc_list, kich_thuoc_set, kich_thuoc_dict in do_bo_nho():
                print(
                    f"{n} | {kich_thuoc_list} | "
                    f"{kich_thuoc_set} | {kich_thuoc_dict}"
                )
        elif lua_chon == "6":
            break
        else:
            print("Lựa chọn không hợp lệ.")
        print()


if __name__ == "__main__":
    chay()
