import pytest

from retailops.services.discount_engine import apply_discount_stack


def test_combines_tier_and_promo_discount():
    discount = apply_discount_stack(10_000, [10, 15])
    assert discount == 2_500


def test_zero_discount_when_no_percentages():
    assert apply_discount_stack(10_000, [0, 0]) == 0


def test_raises_when_combined_percent_exceeds_100():
    with pytest.raises(ValueError):
        apply_discount_stack(10_000, [60, 50])


def test_raises_on_negative_total():
    with pytest.raises(ValueError):
        apply_discount_stack(10_000, [-10])
