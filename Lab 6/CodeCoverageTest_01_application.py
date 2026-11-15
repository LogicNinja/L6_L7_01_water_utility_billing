
import pytest

from water_utility_billing import (
    calculate_water_bill,
    check_meter_tampering
)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        calculate_water_bill("invalid", 10.0)

    with pytest.raises(ValueError):
        calculate_water_bill([], -5.0)


def test_empty_and_inactive_accounts():
    result = calculate_water_bill([], 10.0)
    assert result["status"] == "NO_ACTIVITY"

    accounts = [{"is_active": False, "usage_blocks": [30]}]
    result = calculate_water_bill(accounts, 10.0)
    assert result["total_billed"] == 0.0


def test_residential_usage_and_leak_waiver():
    accounts = [{
        "is_active": True,
        "is_commercial": False,
        "has_leak_waiver": True,
        "usage_blocks": [0, -5, 30, 60, 120]
    }]

    result = calculate_water_bill(accounts, 10.0)
    assert result["total_billed"] == 695.0
    assert result["status"] == "NORMAL"


def test_commercial_usage_and_leak_waiver():
    accounts = [{
        "is_active": True,
        "is_commercial": True,
        "has_leak_waiver": True,
        "usage_blocks": [120, 60, 30]
    }]

    result = calculate_water_bill(accounts, 10.0)
    assert result["total_billed"] == 575.0


def test_excessive_flags():
    accounts = [{
        "is_active": True,
        "usage_blocks": [0, 0, 0, 0, 0, 0]
    }]

    result = calculate_water_bill(accounts, 10.0)
    assert result["status"] == "EXCESSIVE_FLAGS"


def test_meter_no_data():
    assert check_meter_tampering([]) == "NO_DATA"


def test_meter_tampering_detected():
    readings = [[-1, -2]]
    assert check_meter_tampering(readings) == "TAMPER_SUSPECTED"


def test_meter_clear_after_backward_flow_reset():
    readings = [[-1, 5, -2]]
    assert check_meter_tampering(readings) == "CLEAR"

