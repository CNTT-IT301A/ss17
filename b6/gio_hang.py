"""Cac ham xu ly gio hang Hasaki."""

import re
import sys


_MAU_DONG = re.compile(r"^\s*([A-Za-z0-9]{4,10})\s*x\s*(\d+)\s*$")
_SO_LUONG_TOI_DA = 50


def tao_gio_hang():
    """Tao gio hang ban dau; dict giu thu tu them san pham."""
    return {"SRM0101": 2, "TONER22": 1}


def phan_tich_dong(dong):
    """Doc mot dong SKU x so luong, tra ve SKU viet hoa va so luong."""
    ket_qua = _MAU_DONG.fullmatch(dong)
    if ket_qua is None:
        raise ValueError(f"Dòng sản phẩm sai dạng: {dong}")

    sku = ket_qua.group(1).upper()
    try:
        so_luong = int(ket_qua.group(2))
    except ValueError:
        raise ValueError(f"Dòng sản phẩm sai dạng: {dong}") from None
    if not 1 <= so_luong <= _SO_LUONG_TOI_DA:
        raise ValueError(f"Dòng sản phẩm sai dạng: {dong}")
    return sku, so_luong


def them_san_pham(gio_hang, dong):
    """Them mot dong hop le, tu choi neu tong so luong vuot 50."""
    sku, so_luong = phan_tich_dong(dong)
    tong_moi = gio_hang.get(sku, 0) + so_luong
    if tong_moi > _SO_LUONG_TOI_DA:
        raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")

    gio_hang[sku] = tong_moi
    return tong_moi


def bo_san_pham(gio_hang, sku):
    """Xoa SKU khoi gio; SKU duoc so sanh khong phan biet hoa thuong."""
    sku_chuan = sku.strip().upper()
    if sku_chuan not in gio_hang:
        raise ValueError(f"Giỏ không có {sku_chuan}")
    del gio_hang[sku_chuan]


def dan_nhieu_dong(gio_hang, cac_dong):
    """Them cac dong phan cach bang cham phay theo giao dich nguyen tu."""
    cac_san_pham = [phan_tich_dong(dong) for dong in cac_dong.split(";")]
    gio_tam = gio_hang.copy()

    for sku, so_luong in cac_san_pham:
        tong_moi = gio_tam.get(sku, 0) + so_luong
        if tong_moi > _SO_LUONG_TOI_DA:
            raise ValueError(f"Mỗi sản phẩm tối đa 50 cái: {sku}")
        gio_tam[sku] = tong_moi

    gio_hang.update(gio_tam)
    return gio_hang


def do_bo_nho():
    """Do kich thuoc vung chua list, set, dict voi cung n SKU."""
    ket_qua = []
    for n in (1_000, 10_000, 100_000):
        danh_sach_sku = []
        for chi_so in range(n):
            danh_sach_sku.append(f"SKU{chi_so:06d}")
        tap_sku = set(danh_sach_sku)
        tu_dien_sku = dict.fromkeys(danh_sach_sku)
        ket_qua.append(
            (
                n,
                sys.getsizeof(danh_sach_sku),
                sys.getsizeof(tap_sku),
                sys.getsizeof(tu_dien_sku),
            )
        )
    return ket_qua
