import pytest
from parking_app import parking_fee


def test_a_original_never_red():
    try:
        parking_fee("CAR", 1)          # hàm KHÔNG ném lỗi (xe hợp lệ), test vẫn xanh
    except ValueError:
        assert True


def test_a_rewritten_would_be_red():
    with pytest.raises(ValueError, match="INVALID_VEHICLE"):
        parking_fee("CAR", 1)
