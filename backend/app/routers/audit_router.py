from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import AuditLog, User
from app.schemas import AuditLogResponse
from app.auth import get_current_admin

router = APIRouter(prefix="/api/audit-logs", tags=["audit-logs"])


@router.get("", response_model=List[AuditLogResponse])
def get_audit_logs(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    logs = db.query(AuditLog).order_by(
        AuditLog.created_at.desc()
    ).limit(limit).all()
    
    result = []
    for log in logs:
        result.append(AuditLogResponse(
            id=log.id,
            action=log.action,
            employee_name=log.employee.user.name,
            from_seat=log.from_seat.seat_number if log.from_seat else None,
            to_seat=log.to_seat.seat_number if log.to_seat else None,
            performed_by=log.performed_by,
            source=log.source,
            created_at=log.created_at
        ))
    
    return result
