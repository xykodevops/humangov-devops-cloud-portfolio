import pytest
from app import calculate_bonus, home_page


def test_home_page_valid_state():
    assert home_page('California') == 'Human Resources Management System - State of California'


def test_home_page_empty_state():
    with pytest.raises(ValueError, match="State cannot be empty"):
        home_page('')


@pytest.mark.parametrize("rating, bonus", [(1, 0), (2, 50), (3, 100), (4, 150), (5, 200)])
def test_bonus_by_rating(rating, bonus):
    assert calculate_bonus(1000, rating) == bonus


@pytest.mark.parametrize("salary", [0, -1000])
def test_bonus_invalid_salary(salary):
    with pytest.raises(ValueError, match="Salary must be positive"):
        calculate_bonus(salary, 3)


@pytest.mark.parametrize("rating", [0, 6])
def test_bonus_invalid_rating(rating):
    with pytest.raises(ValueError, match="between 1 and 5"):
        calculate_bonus(1000, rating)
