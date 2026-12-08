"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần của EduParking."""
from datetime import datetime, timedelta

import pytest

from parking_app import is_valid_plate, occupancy_rate, parked_hours, parking_fee

IN = datetime(2026, 3, 1, 8, 0)


def after(minutes):
    """Giờ ra = giờ vào + số phút (dữ liệu test cố định, không phụ thuộc đồng hồ máy)."""
    return IN + timedelta(minutes=minutes)


class TestReq01PlateFormat:
    def test_positive_example_plate_is_valid(self):
        assert is_valid_plate("59A-12345")

    @pytest.mark.parametrize("plate", [
        "", "59A-1234", "59A-123456", "59a-12345",
        "5A-12345", "59A12345", "AAA-12345", "59A-1234B",
    ])
    def test_negative_wrong_format_is_invalid(self, plate):
        assert not is_valid_plate(plate)

    @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
    def test_edge_smallest_and_largest_plate_are_valid(self, plate):
        assert is_valid_plate(plate)


class TestReq02ParkedHours:
    @pytest.mark.parametrize("minutes, expected", [(90, 2), (210, 4)])
    def test_positive_hours_are_rounded_up(self, minutes, expected):
        assert parked_hours(IN, after(minutes)) == expected

    def test_negative_time_out_before_time_in_raises(self):
        with pytest.raises(ValueError, match="INVALID_TIME"):
            parked_hours(IN, after(-1))

    @pytest.mark.parametrize("minutes, expected", [
        (0, 1), (1, 1), (59, 1), (60, 1), (61, 2), (120, 2), (121, 3),
    ])
    def test_edge_minutes_around_full_hours(self, minutes, expected):
        assert parked_hours(IN, after(minutes)) == expected

    def test_edge_parking_across_midnight(self):
        time_in = datetime(2026, 3, 1, 23, 30)
        time_out = datetime(2026, 3, 2, 0, 10)
        assert parked_hours(time_in, time_out) == 1


class TestReq03MotorbikeFee:
    @pytest.mark.parametrize("hours, expected", [(2, 5_000), (6, 9_000), (10, 17_000)])
    def test_positive_motorbike_fee_by_hours(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_motorbike_hours_below_one_raises(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)

    @pytest.mark.parametrize("hours, expected", [
        (1, 5_000), (4, 5_000), (5, 7_000), (16, 29_000), (17, 30_000), (18, 30_000),
    ])
    def test_edge_motorbike_base_package_and_cap(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected


class TestReq04CarFee:
    @pytest.mark.parametrize("hours, expected", [(3, 30_000), (10, 100_000)])
    def test_positive_car_fee_by_hours(self, hours, expected):
        assert parking_fee("CAR", hours) == expected

    def test_negative_unknown_vehicle_raises(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee("TRUCK", 1)

    def test_negative_car_zero_hours_raises(self):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("CAR", 0)

    @pytest.mark.parametrize("hours, expected", [
        (1, 20_000), (2, 20_000), (3, 30_000), (19, 190_000), (20, 200_000), (21, 200_000),
    ])
    def test_edge_car_base_package_and_cap(self, hours, expected):
        assert parking_fee("CAR", hours) == expected


class TestReq05OccupancyRate:
    def test_positive_one_of_three_is_float(self):
        assert occupancy_rate(1, 3) == pytest.approx(33.3333, abs=1e-4)

    def test_positive_half_full(self):
        assert occupancy_rate(5, 10) == 50

    @pytest.mark.parametrize("capacity", [0, -5])
    def test_negative_capacity_not_positive_raises(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(1, capacity)

    @pytest.mark.parametrize("occupied, expected", [(0, 0), (10, 100)])
    def test_edge_empty_and_full_lot(self, occupied, expected):
        assert occupancy_rate(occupied, 10) == expected
