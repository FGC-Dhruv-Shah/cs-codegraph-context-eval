"""Records sensitive admin actions for later compliance review."""
from __future__ import annotations

import logging

from retailops.audit.models import AuditAction, AuditLogEntry
from retailops.audit.repository import AuditLogRepository

logger = logging.getLogger("retailops.audit.service")


class AuditService:
    def __init__(self, audit_log: AuditLogRepository) -> None:
        self._audit_log = audit_log

    def record(
        self,
        actor_email: str,
        action: AuditAction,
        target_type: str,
        target_id: int,
        details: str = "",
    ) -> AuditLogEntry:
        entry = self._audit_log.insert_entry(actor_email, action, target_type, target_id, details)
        logger.info(
            "admin action recorded",
            extra={"actor_email": actor_email, "action": action.value,
                   "target_type": target_type, "target_id": target_id},
        )
        return entry

    def history_for(self, target_type: str, target_id: int) -> list[AuditLogEntry]:
        return self._audit_log.list_for_target(target_type, target_id)
