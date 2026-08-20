from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Employee, User, AuditLog
from app.schemas import EmployeeResponse, SeatInfo, AuditLogResponse
from app.auth import get_current_user

router = APIRouter(prefix="/api/employee", tags=["employee-dashboard"])


@router.get("/me", response_model=EmployeeResponse)
def get_my_info(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    employee = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found"
        )
    
    current_seat = None
    if employee.seat_assignment:
        seat = employee.seat_assignment.seat
        current_seat = SeatInfo(
            id=seat.id,
            seat_number=seat.seat_number,
            floor=seat.floor,
            zone=seat.zone,
            status=seat.status
        )
    
    return EmployeeResponse(
        id=employee.id,
        user_id=employee.user_id,
        name=employee.user.name,
        email=employee.user.email,
        department=employee.department,
        designation=employee.designation,
        current_seat=current_seat,
        is_active=employee.user.is_active,
        created_at=employee.created_at
    )


@router.get("/seat-history", response_model=List[AuditLogResponse])
def get_my_seat_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    employee = db.query(Employee).filter(Employee.user_id == current_user.id).first()
    
    if not employee:
        return []
    
    logs = db.query(AuditLog).filter(
        AuditLog.employee_id == employee.id
    ).order_by(AuditLog.created_at.desc()).limit(20).all()
    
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
