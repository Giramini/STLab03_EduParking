import pytest
from datetime import datetime
from parking_app import ParkingLot

IN = datetime(2026, 3, 1, 8, 0)


def test_b_original_passes_for_wrong_reason():
    lot = ParkingLot(2)
    with pytest.raises(ValueError):
        lot.check_in("59A-1111", "CAR", IN)
        lot.check_in("59A-1111", "CAR", IN)


def test_b_with_match_exposes_the_problem():
    lot = ParkingLot(2)
    with pytest.raises(ValueError, match="ALREADY_INSIDE"):
        lot.check_in("59A-1111", "CAR", IN)
        lot.check_in("59A-1111", "CAR", IN)


def test_b_rewritten():
    lot = ParkingLot(2)
    lot.check_in("59A-11111", "CAR", IN)                       # Arrange: biển số hợp lệ
    with pytest.raises(ValueError, match="ALREADY_INSIDE"):    # Act + Assert: đúng một Act
        lot.check_in("59A-11111", "CAR", IN)
    assert lot.occupied == 1                                   # state không đổi
