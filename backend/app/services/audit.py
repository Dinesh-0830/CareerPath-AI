"""Audit logging service for security-sensitive actions and admin operations."""

from typing import Any, Dict, Optional
import uuid

from fastapi import Request
from sqlalchemy.orm import Session

from app.models.community import AuditLog


def record_audit(
    db: Session,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    actor_user_id: Optional[uuid.UUID] = None,
    actor_email: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None,
) -> None:
    """Persist an audit log entry without interrupting primary request flow."""
    ip_addr = request.client.host if (request and request.client) else None
    entry = AuditLog(
        actor_user_id=actor_user_id,
        actor_email=actor_email,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else None,
        details=details or {},
        ip_address=ip_addr,
    )
    db.add(entry)
    db.commit()
