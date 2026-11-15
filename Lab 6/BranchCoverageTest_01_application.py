
import pytest

from water_utility_billing import (
    calculate_water_bill,
    check_meter_tampering
)


def test_invalid_accounts_and_base_fee():
    with pytest.raises(ValueError):
        calculate_water_bill("invalid", 10)

    with pytest.raises(ValueError):
        calculate_water_bill([], -1)


def test_empty_and_inactive_accounts():
    assert calculate_water_bill([], 10)["status"] == "NO_ACTIVITY"

    accounts = [{"is_active": False, "usage_blocks": [30]}]
    assert calculate_water_bill(accounts, 10)["total_billed"] == 0


def test_active_account_with_empty_usage():
    accounts = [{"is_active": True}]
    result = calculate_water_bill(accounts, 10)
    assert result["total_billed"] == 10


def test_non_positive_usage():
    accounts = [{
        "is_active": True,
        "usage_blocks": [0, -10]
    }]
    result = calculate_water_bill(accounts, 10)
    assert result["status"] == "NORMAL"


def test_residential_usage_branches():
    accounts = [{
        "is_active": True,
        "is_commercial": False,
        "usage_blocks": [50, 51, 101, 20]
    }]
    result = calculate_water_bill(accounts, 10)
    assert result["total_billed"] == 667.0


def test_commercial_high_usage():
    accounts = [{
        "is_active": True,
        "is_commercial": True,
        "usage_blocks": [101, 60, 30]
    }]
    result = calculate_water_bill(accounts, 10)
    assert result["total_billed"] == 558.5


def test_leak_waiver_below_threshold():
    accounts = [{
        "is_active": True,
        "has_leak_waiver": True,
        "usage_blocks": [30]
    }]
    result = calculate_water_bill(accounts, 10)
    assert result["total_billed"] == 55


def test_leak_waiver_above_threshold():
    accounts = [{
        "is_active": True,
        "has_leak_waiver": True,
        "usage_blocks": [100]
    }]
    result = calculate_water_bill(accounts, 10)
    assert result["total_billed"] == 210.0


def test_excessive_flags_and_normal_status():
    accounts = [
        {"is_active": True, "usage_blocks": [0, 0, 0, 0, 0, 0]},
        {"is_active": True, "usage_blocks": [10]}
    ]
    result = calculate_water_bill(accounts, 10)
    assert result["status"] == "EXCESSIVE_FLAGS"


def test_no_activity_status():
    accounts = [{"is_active": True, "usage_blocks": []}]
    result = calculate_water_bill(accounts, 0)
    assert result["status"] == "NO_ACTIVITY"


def test_multiple_accounts():
    accounts = [
        {"is_active": True, "usage_blocks": [20]},
        {"is_active": False, "usage_blocks": [100]},
        {"is_active": True, "is_commercial": True, "usage_blocks": [60]}
    ]
    result = calculate_water_bill(accounts, 10)
    assert result["total_billed"] == 200.0


def test_meter_no_data():
    assert check_meter_tampering([]) == "NO_DATA"


def test_meter_clear():
    assert check_meter_tampering([[10, 20, 30]]) == "CLEAR"


def test_single_backward_reading():
    assert check_meter_tampering([[-5, 10]]) == "CLEAR"


def test_two_consecutive_backward_readings():
    assert check_meter_tampering([[-5, -10]]) == "TAMPER_SUSPECTED"


def test_backward_count_resets():
    assert check_meter_tampering([[-5, 10, -10]]) == "CLEAR"


def test_multiple_meters():
    assert check_meter_tampering([[-5], [-10, -20]]) == "TAMPER_SUSPECTED"
