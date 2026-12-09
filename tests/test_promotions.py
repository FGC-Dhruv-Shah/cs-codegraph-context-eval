from datetime import datetime, timedelta

from retailops.promotions.models import PromoCode


def test_promo_not_expired_without_expiry():
    promo = PromoCode(code="SAVE10", discount_percent=10, max_redemptions=5)
    assert promo.is_expired(datetime.utcnow()) is False


def test_promo_expired_in_the_past():
    promo = PromoCode(
        code="SAVE10", discount_percent=10, max_redemptions=5,
        expires_at=datetime.utcnow() - timedelta(days=1),
    )
    assert promo.is_expired(datetime.utcnow()) is True


def test_promo_exhausted_when_redemptions_used_up():
    promo = PromoCode(
        code="SAVE10", discount_percent=10, max_redemptions=2, redemption_count=2
    )
    assert promo.has_redemptions_remaining() is False
