from retailops.audit.models import AuditAction, AuditLogEntry


def test_audit_entry_defaults_empty_details():
    entry = AuditLogEntry(
        id=1, actor_email="admin@example.com", action=AuditAction.REFUND_ISSUED,
        target_type="order", target_id=42,
    )
    assert entry.details == ""


def test_audit_entry_stores_action():
    entry = AuditLogEntry(
        id=1, actor_email="admin@example.com", action=AuditAction.PRICE_OVERRIDE,
        target_type="product", target_id=7, details="manual override",
    )
    assert entry.action == AuditAction.PRICE_OVERRIDE
