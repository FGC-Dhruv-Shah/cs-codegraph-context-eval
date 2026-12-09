from retailops.utils.pagination import offset_for_page, paginate


def test_first_page_has_zero_offset():
    assert offset_for_page(0, 20) == 0


def test_second_page_offset():
    assert offset_for_page(1, 20) == 20


def test_page_wraps_items_with_metadata():
    page = paginate(items=["a", "b"], page=0, page_size=20, total_items=22)
    assert page.total_pages() == 2
    assert page.has_next() is True


def test_last_page_has_no_next():
    page = paginate(items=["a"], page=1, page_size=20, total_items=21)
    assert page.has_next() is False
