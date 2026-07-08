"""Tests for calculator module."""

from calculator import calculate_discount, calculate_total


def test_calculate_total_no_tax():
    items = [{"name": "apple", "price": 1.0}, {"name": "banana", "price": 2.0}]
    assert calculate_total(items) == 3.0


def test_calculate_total_with_tax():
    items = [{"name": "book", "price": 10.0}, {"name": "pen", "price": 5.0}]
    # 15.0 + 25% tax = 18.75
    assert calculate_total(items, tax_rate=0.25) == 18.75


def test_calculate_discount():
    assert calculate_discount(100.0, 20.0) == 80.0


def test_calculate_discount_invalid():
    import pytest

    with pytest.raises(ValueError):
        calculate_discount(100.0, -5.0)
