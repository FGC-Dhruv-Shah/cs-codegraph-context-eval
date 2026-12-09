from retailops.wishlist.models import WishlistItem


def test_wishlist_item_defaults_no_notify():
    item = WishlistItem(id=1, customer_id=1, product_id=1)
    assert item.notify_on_restock is False


def test_wishlist_item_notify_flag():
    item = WishlistItem(id=1, customer_id=1, product_id=1, notify_on_restock=True)
    assert item.notify_on_restock is True
