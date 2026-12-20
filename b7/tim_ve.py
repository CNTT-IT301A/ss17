"""Nghiep vu tim va giu cho cho Vexere Route Search CLI."""

from dataclasses import dataclass


def route_key(origin: str, dest: str) -> tuple[str, str]:
    """Chuan hoa ten diem de so sanh khong phan biet hoa thuong."""
    return origin.strip().casefold(), dest.strip().casefold()


@dataclass
class Trip:
    """Mot chuyen xe va so cho con lai."""

    trip_id: str
    origin: str
    destination: str
    seats: int


@dataclass
class Station:
    """Quay xe mau, luu cac chuyen theo thu tu ban dau."""

    trips: list[Trip]


def make_station() -> Station:
    """Tao quay mau gom 6 chuyen."""
    return Station(
        [
            Trip("VX101", "Hà Nội", "Sa Pa", 4),
            Trip("VX102", "Hà Nội", "Lào Cai", 10),
            Trip("VX103", "Hà Nội", "Sa Pa", 0),
            Trip("VX104", "Hà Nội", "Sa Pa", 12),
            Trip("VX105", "Sa Pa", "Hà Nội", 6),
            Trip("VX106", "Hải Phòng", "Hà Nội", 8),
        ]
    )


def workload(n: int) -> Station:
    """Tao n chuyen voi cac tuyen rieng de do tra cuu theo quy mo."""
    if n < 0:
        raise ValueError("n phải lớn hơn hoặc bằng 0")
    return Station(
        [
            Trip(
                f"VX{index:06d}",
                f"Điểm {index}",
                f"Bến {index}",
                2,
            )
            for index in range(n)
        ]
    )


def _trip_id_key(trip_id: str) -> str:
    return trip_id.strip().upper()


def _validate_qty(qty: int) -> None:
    if type(qty) is not int or not 1 <= qty <= 5:
        raise ValueError("Số vé phải từ 1 đến 5")


class SearchV1:
    """Giai phap co ban, moi thao tac deu duyet danh sach.

    book() phat sinh ValueError voi thong bao "Số vé phải từ 1 đến 5",
    "Không tìm thấy chuyến <MÃ>", hoac "Chuyến <MÃ> chỉ còn <SỐ> chỗ".
    """

    def __init__(self, station: Station):
        self.station = station
        self._entries = [
            (trip, route_key(trip.origin, trip.destination), _trip_id_key(trip.trip_id))
            for trip in station.trips
        ]

    def find(self, origin: str, dest: str) -> list[Trip]:
        """Tra ve cac chuyen con cho theo thu tu trong danh sach."""
        key = route_key(origin, dest)
        return [
            trip for trip, trip_route, _ in self._entries
            if trip.seats > 0 and trip_route == key
        ]

    def book(self, trip_id: str, qty: int) -> Trip:
        """Giu cho; loi neu ma khong ton tai hoac khong du cho."""
        _validate_qty(qty)
        trip_key = _trip_id_key(trip_id)
        for trip, _, indexed_trip_id in self._entries:
            if indexed_trip_id == trip_key:
                if trip.seats < qty:
                    raise ValueError(f"Chuyến {trip.trip_id} chỉ còn {trip.seats} chỗ")
                trip.seats -= qty
                return trip
        raise ValueError(f"Không tìm thấy chuyến {trip_id.strip().upper()}")

    def snapshot(self) -> list[Trip]:
        """Tra ve ban sao cac chuyen, khong lam lo doi tuong noi bo."""
        return [
            Trip(trip.trip_id, trip.origin, trip.destination, trip.seats)
            for trip in self.station.trips
        ]


class SearchV2:
    """Giai phap dung chi muc tuyen va ma chuyen de tra cuu nhanh."""

    def __init__(self, station: Station):
        self.station = station
        self._by_id = {_trip_id_key(trip.trip_id): trip for trip in station.trips}
        self._available_by_route: dict[tuple[str, str], dict[str, Trip]] = {}
        for trip in station.trips:
            if trip.seats > 0:
                key = route_key(trip.origin, trip.destination)
                self._available_by_route.setdefault(key, {})[
                    _trip_id_key(trip.trip_id)
                ] = trip

    def find(self, origin: str, dest: str) -> list[Trip]:
        """Tra ve cac chuyen con cho tren tuyen, theo thu tu chuyen."""
        route_trips = self._available_by_route.get(route_key(origin, dest), {})
        return list(route_trips.values())

    def book(self, trip_id: str, qty: int) -> Trip:
        """Giu cho qua chi muc ma chuyen, khong quet danh sach chuyen."""
        _validate_qty(qty)
        trip_key = _trip_id_key(trip_id)
        trip = self._by_id.get(trip_key)
        if trip is None:
            raise ValueError(f"Không tìm thấy chuyến {trip_id.strip().upper()}")
        if trip.seats < qty:
            raise ValueError(f"Chuyến {trip.trip_id} chỉ còn {trip.seats} chỗ")

        trip.seats -= qty
        if trip.seats == 0:
            route_trips = self._available_by_route[
                route_key(trip.origin, trip.destination)
            ]
            del route_trips[trip_key]
        return trip

    def snapshot(self) -> list[Trip]:
        """Tra ve ban sao cac chuyen, khong lam lo doi tuong noi bo."""
        return [
            Trip(trip.trip_id, trip.origin, trip.destination, trip.seats)
            for trip in self.station.trips
        ]


def do_benchmark() -> list[tuple[int, float, float]]:
    """Do n lan tim chuyen tren n chuyen cho ca hai giai phap."""
    import time

    ket_qua = []
    for n in (2_000, 4_000, 8_000):
        station_v1 = workload(n)
        station_v2 = workload(n)
        search_v1 = SearchV1(station_v1)
        search_v2 = SearchV2(station_v2)

        bat_dau = time.perf_counter()
        for trip in station_v1.trips:
            search_v1.find(trip.origin, trip.destination)
        thoi_gian_v1 = (time.perf_counter() - bat_dau) * 1000

        bat_dau = time.perf_counter()
        for trip in station_v2.trips:
            search_v2.find(trip.origin, trip.destination)
        thoi_gian_v2 = (time.perf_counter() - bat_dau) * 1000

        ket_qua.append((n, thoi_gian_v1, thoi_gian_v2))
    return ket_qua
