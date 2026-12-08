import pytest
from parking_app import parking_fee


def test_positive_motorbike_five_hours():
    assert parking_fee("MOTORBIKE", 5) == 7_000


def test_positive_car_three_hours():
    assert parking_fee("CAR", 3) == 30_000


def test_negative_unknown_vehicle():
    with pytest.raises(ValueError, match="INVALID_VEHICLE"):
        parking_fee("TRUCK", 1)


def test_negative_zero_hours():
    with pytest.raises(ValueError, match="INVALID_HOURS"):
        parking_fee("CAR", 0)
