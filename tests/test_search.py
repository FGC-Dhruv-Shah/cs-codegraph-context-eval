from retailops.search.models import SearchDocument
from retailops.search.repository import SearchIndexRepository


def test_tokens_lowercased():
    doc = SearchDocument(product_id=1, name="Blue Shirt", description="Cotton", category="apparel")
    assert "blue" in doc.tokens()
    assert "shirt" in doc.tokens()


def test_index_and_match():
    index = SearchIndexRepository()
    doc = SearchDocument(product_id=1, name="Blue Shirt", description="Cotton", category="apparel")
    index.index_document(doc)
    matches = index.matching_product_ids({"blue"})
    assert matches == {1: 1}


def test_remove_document_clears_matches():
    index = SearchIndexRepository()
    doc = SearchDocument(product_id=1, name="Blue Shirt", description="Cotton", category="apparel")
    index.index_document(doc)
    index.remove_document(1)
    assert index.matching_product_ids({"blue"}) == {}
