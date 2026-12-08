from datetime import datetime
from parking_app import ParkingLot

IN = datetime(2026, 3, 1, 8, 0)


class TestLotShared:
    lot = ParkingLot(1)

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0


class TestLotFixed:
    def setup_method(self):
        self.lot = ParkingLot(1)

    def test_positive_check_in(self):
        self.lot.check_in("59A-11111", "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_lot_starts_empty(self):
        assert self.lot.occupied == 0
