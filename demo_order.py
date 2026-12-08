from datetime import datetime
from parking_app import ParkingLot

IN = datetime(2026, 3, 1, 8, 0)


class TestLot:
    lot = ParkingLot(1)          # dùng chung cho mọi test: nguồn gốc lỗi

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0
