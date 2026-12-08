import pytest
from parking_app import parking_fee


def test_c_original_copies_formula():
    hours = 6
    expected = 5_000 + max(0, hours - 4) * 2_000     # chép lại công thức trong code
    assert parking_fee("MOTORBIKE", hours) == expected


@pytest.mark.parametrize("hours, expected", [(6, 9_000), (17, 30_000)])
def test_c_rewritten_with_hand_calculated_values(hours, expected):
    assert parking_fee("MOTORBIKE", hours) == expected   # 5.000 + 2 x 2.000 = 9.000; 17h bị trần 30.000
