from retailops.tax.models import TaxJurisdiction, TaxRate


def test_compute_tax_cents():
    rate = TaxRate(
        jurisdiction=TaxJurisdiction(country_code="US", region_code="CA"),
        rate_basis_points=725,
    )
    assert rate.compute_tax_cents(10_000) == 725


def test_jurisdiction_key():
    jurisdiction = TaxJurisdiction(country_code="US", region_code="NY")
    assert jurisdiction.key() == "US:NY"
