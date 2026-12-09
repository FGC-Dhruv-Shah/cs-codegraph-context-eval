from retailops.shipping.models import Carrier, Shipment, ShipmentStatus


def test_shipment_is_delivered():
    shipment = Shipment(
        id=1, order_id=1, carrier=Carrier.UPS, tracking_number="UPS-1",
        status=ShipmentStatus.DELIVERED,
    )
    assert shipment.is_delivered() is True


def test_shipment_not_delivered_by_default():
    shipment = Shipment(id=1, order_id=1, carrier=Carrier.FEDEX, tracking_number="FDX-1")
    assert shipment.is_delivered() is False
