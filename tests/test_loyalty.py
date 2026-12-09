from retailops.loyalty.models import points_earned_for_purchase, redemption_value_cents


def test_points_earned_for_purchase():
    assert points_earned_for_purchase(2599) == 25


def test_redemption_value_cents():
    assert redemption_value_cents(500) == 5


def test_no_points_for_sub_dollar_purchase():
    assert points_earned_for_purchase(50) == 0
