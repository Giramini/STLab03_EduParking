"""Unit test cho PHẦN B (REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime, timedelta

import pytest

from parking_app import ParkingLot

IN = datetime(2026, 3, 1, 8, 0)
PLATE_A = "59A-12345"
PLATE_B = "51B-67890"
PLATE_C = "30C-11111"


def after(minutes):
    return IN + timedelta(minutes=minutes)


class LotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một bãi xe MỚI (sức chứa 2)."""

    def setup_method(self):
        self.lot = ParkingLot(2)

    def teardown_method(self):
        self.lot.inside.clear()
        self.lot.debts.clear()
        self.lot.blacklist.clear()


class TestReq06CanEnter(LotCase):
    def test_positive_valid_plate_can_enter(self):
        assert self.lot.can_enter(PLATE_A)

    def test_negative_invalid_plate_cannot_enter(self):
        assert not self.lot.can_enter("59A-123")

    def test_negative_blacklisted_plate_cannot_enter(self):
        self.lot.blacklist.add(PLATE_A)
        assert not self.lot.can_enter(PLATE_A)

    @pytest.mark.parametrize("debt, expected", [
        (99_999, True), (100_000, False), (100_001, False),
    ])
    def test_edge_debt_around_100000(self, debt, expected):
        self.lot.debts[PLATE_A] = debt
        assert self.lot.can_enter(PLATE_A) is expected

    def test_negative_check_in_with_invalid_plate_raises(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("59A-123", "CAR", IN)

    def test_negative_check_in_blacklisted_keeps_state(self):
        self.lot.blacklist.add(PLATE_A)
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE_A, "CAR", IN)
        assert self.lot.occupied == 0
        assert self.lot.inside == {}

    def test_edge_debt_at_limit_is_rejected_on_check_in(self):
        self.lot.debts[PLATE_A] = 100_000
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in(PLATE_A, "CAR", IN)

    def test_edge_not_allowed_is_checked_before_vehicle_type(self):
        with pytest.raises(ValueError, match="NOT_ALLOWED"):
            self.lot.check_in("59A-123", "TRUCK", IN)


class TestReq04VehicleOnCheckIn(LotCase):
    def test_negative_unknown_vehicle_raises_on_check_in(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(PLATE_A, "TRUCK", IN)

    def test_negative_unknown_vehicle_keeps_state(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in(PLATE_A, "TRUCK", IN)
        assert self.lot.occupied == 0
        assert self.lot.inside == {}


class TestReq07CheckInSuccess(LotCase):
    def test_positive_vehicle_is_recorded(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        assert self.lot.inside == {PLATE_A: ("CAR", IN)}

    def test_positive_occupied_increases_by_one(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        assert self.lot.occupied == 1

    def test_positive_two_different_plates_can_enter(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_in(PLATE_B, "MOTORBIKE", IN)
        assert self.lot.occupied == 2

    def test_edge_last_free_slot_can_be_used(self):
        lot = ParkingLot(1)
        lot.check_in(PLATE_A, "MOTORBIKE", IN)
        assert lot.occupied == lot.capacity


class TestReq08LotFull(LotCase):
    def test_negative_full_lot_raises(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_in(PLATE_B, "CAR", IN)
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(PLATE_C, "CAR", IN)

    def test_negative_full_lot_keeps_state(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_in(PLATE_B, "CAR", IN)
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in(PLATE_C, "CAR", IN)
        assert self.lot.occupied == 2
        assert PLATE_C not in self.lot.inside

    def test_edge_lot_of_capacity_one_is_full_after_one_vehicle(self):
        lot = ParkingLot(1)
        lot.check_in(PLATE_A, "CAR", IN)
        with pytest.raises(ValueError, match="LOT_FULL"):
            lot.check_in(PLATE_B, "CAR", IN)


class TestReq09AlreadyInside(LotCase):
    def test_negative_same_plate_twice_raises(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(PLATE_A, "CAR", IN)

    def test_negative_same_plate_twice_keeps_occupied(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in(PLATE_A, "CAR", IN)
        assert self.lot.occupied == 1

    def test_edge_plate_can_enter_again_after_check_out(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_out(PLATE_A, after(30))
        self.lot.check_in(PLATE_A, "CAR", after(60))
        assert self.lot.occupied == 1


class TestReq10CheckOut(LotCase):
    def setup_method(self):
        super().setup_method()
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_in(PLATE_B, "MOTORBIKE", IN)

    def test_positive_check_out_returns_fee(self):
        assert self.lot.check_out(PLATE_A, after(150)) == 30_000

    def test_positive_check_out_restores_occupied_and_inside(self):
        self.lot.check_out(PLATE_A, after(150))
        assert self.lot.occupied == 1
        assert PLATE_A not in self.lot.inside

    def test_positive_revenue_accumulates(self):
        self.lot.check_out(PLATE_A, after(150))
        self.lot.check_out(PLATE_B, after(90))
        assert self.lot.revenue == 35_000

    @pytest.mark.parametrize("minutes, fee", [(60, 20_000), (120, 20_000), (121, 30_000)])
    def test_edge_car_fee_around_base_package(self, minutes, fee):
        assert self.lot.check_out(PLATE_A, after(minutes)) == fee

    def test_negative_time_out_before_time_in_keeps_state(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out(PLATE_A, after(-5))
        assert PLATE_A in self.lot.inside
        assert self.lot.occupied == 2
        assert self.lot.revenue == 0

    def test_edge_retry_after_invalid_time_charges_normally(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            self.lot.check_out(PLATE_A, after(-5))
        assert self.lot.check_out(PLATE_A, after(150)) == 30_000
        assert self.lot.occupied == 1
        assert self.lot.revenue == 30_000


class TestReq11CheckOutNotInside(LotCase):
    def test_negative_check_out_unknown_plate_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE_A, IN)

    def test_negative_second_check_out_raises_and_keeps_revenue(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_out(PLATE_A, after(60))
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE_A, after(90))
        assert self.lot.revenue == 20_000
        assert self.lot.occupied == 0


class TestReq12LostTicket(LotCase):
    def test_positive_lost_ticket_adds_surcharge_to_fee(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        assert self.lot.check_out(PLATE_A, after(150), lost_ticket=True) == 80_000

    def test_positive_lost_ticket_adds_surcharge_to_revenue(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        self.lot.check_out(PLATE_A, after(150), lost_ticket=True)
        assert self.lot.revenue == 80_000

    def test_positive_normal_check_out_has_no_surcharge(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        fee = self.lot.check_out(PLATE_A, after(150))
        assert fee == 30_000
        assert self.lot.revenue == 30_000

    def test_edge_lost_ticket_on_minimum_motorbike_fee(self):
        self.lot.check_in(PLATE_B, "MOTORBIKE", IN)
        assert self.lot.check_out(PLATE_B, after(10), lost_ticket=True) == 55_000
        assert self.lot.revenue == 55_000

    def test_edge_lost_ticket_surcharge_is_added_after_cap(self):
        self.lot.check_in(PLATE_A, "CAR", IN)
        assert self.lot.check_out(PLATE_A, after(21 * 60), lost_ticket=True) == 250_000
        assert self.lot.revenue == 250_000

    def test_negative_lost_ticket_for_unknown_plate_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out(PLATE_A, IN, lost_ticket=True)
