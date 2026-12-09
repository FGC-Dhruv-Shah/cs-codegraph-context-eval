from retailops.returns.models import ReturnReason, ReturnRequest


def test_defective_item_not_eligible_for_restock():
    req = ReturnRequest(
        id=1, order_id=1, product_id=1, quantity=1, reason=ReturnReason.DEFECTIVE
    )
    assert req.is_eligible_for_restock() is False


def test_no_longer_needed_is_eligible_for_restock():
    req = ReturnRequest(
        id=1, order_id=1, product_id=1, quantity=1, reason=ReturnReason.NO_LONGER_NEEDED
    )
    assert req.is_eligible_for_restock() is True
