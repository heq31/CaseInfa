from src.validators import validate_date, validate_temperature
import pytest

@pytest.mark.parametrize("value,expected", [
    ("12.4", True),
    ("-23", True),
    ("0", True),
    ("1", True),
    ("-12.3", True),
    ("abc", False),
    ("12.3.3",False),
    ("", False)
])
def test_validate_temperature(value, expected):
    assert validate_temperature(value) == expected

@pytest.mark.parametrize("value,expected", [
    ("29.02.2024", True),
    ("29.02.2025", False),
    ("31.12.2026", True),
    ("31.04.2026", False),
    ("33.01.2026", False),
    ("abc", False),
    ("", False)
])
def test_validate_date(value, expected):
    assert validate_date(value) == expected