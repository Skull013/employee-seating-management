from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    SeatAssignment, Employee, Seat, SeatStatus, 
    AuditLog, AuditSource, Notification, NotificationType, User
)
from app.schemas import AssignmentCreate, AssignmentUpdate
from app.auth import get_current_admin

router = APIRouter(prefix="/api/assignments", tags=["assignments"])


def create_notification(
    db: Session,
    employee: Employee,
    action: str,
    from_seat: str = None,
    to_seat: str = None,
    source: str = "Admin"
):
    if action == "assigned":
        title = "Seat Assigned"
        message = f"Hi {employee.user.name}, you have been assigned to seat {to_seat}."
        notif_type = NotificationType.SEAT_ASSIGNMENT
    elif action == "changed":
        title = "Seat Assignment Updated"
        message = f"Hi {employee.user.name}, your office seat has been changed from {from_seat} to {to_seat}."
        notif_type = NotificationType.SEAT_CHANGE
    else:  # unassigned
        title = "Seat Unassigned"
        message = f"Hi {employee.user.name}, your seat {from_seat} has been unassigned."
        notif_type = NotificationType.SEAT_UNASSIGNMENT
    
    notification = Notification(
        employee_id=employee.id,
        title=title,
        message=message,
        type=notif_type,
        is_read=False
    )
    db.add(notification)


def create_audit_log(
    db: Session,
    action: str,
    employee_id: int,
    from_seat_id: int = None,
    to_seat_id: int = None,
    performed_by: str = "Admin",
    source: AuditSource = AuditSource.ADMIN_UI
):
    audit_log = AuditLog(
        action=action,
        employee_id=employee_id,
        from_seat_id=from_seat_id,
        to_seat_id=to_seat_id,
        performed_by=performed_by,
        source=source
    )
    db.add(audit_log)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_assignment(
    assignment_data: AssignmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    # Check if employee exists
    employee = db.query(Employee).filter(Employee.id == assignment_data.employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Check if employee already has a seat
    if employee.seat_assignment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee already has a seat assigned. Use update to change seat."
        )
    
    # Check if seat exists
    seat = db.query(Seat).filter(Seat.id == assignment_data.seat_id).first()
    if not seat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seat not found"
        )
    
    # Check if seat is available
    if seat.status != SeatStatus.AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Seat {seat.seat_number} is not available"
        )
    
    # Create assignment
    assignment = SeatAssignment(
        employee_id=employee.id,
        seat_id=seat.id
    )
    db.add(assignment)
    
    # Update seat status
    seat.status = SeatStatus.ASSIGNED
    
    # Create notification
    create_notification(db, employee, "assigned", to_seat=seat.seat_number)
    
    # Create audit log
    create_audit_log(
        db,
        action="Seat Assigned",
        employee_id=employee.id,
        to_seat_id=seat.id,
        performed_by=current_user.name,
        source=AuditSource.ADMIN_UI
    )
    
    db.commit()
    
    return {"message": f"Seat {seat.seat_number} assigned to {employee.user.name}"}


@router.put("/{assignment_id}", status_code=status.HTTP_200_OK)
def update_assignment(
    assignment_id: int,
    assignment_data: AssignmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    # Get existing assignment
    assignment = db.query(SeatAssignment).filter(SeatAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    employee = assignment.employee
    old_seat = assignment.seat
    
    # Check if new seat exists
    new_seat = db.query(Seat).filter(Seat.id == assignment_data.seat_id).first()
    if not new_seat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="New seat not found"
        )
    
    # Check if trying to assign same seat
    if old_seat.id == new_seat.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee is already assigned to this seat"
        )
    
    # Check if new seat is available
    if new_seat.status != SeatStatus.AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Seat {new_seat.seat_number} is not available"
        )
    
    # Update assignment
    assignment.seat_id = new_seat.id
    
    # Update seat statuses
    old_seat.status = SeatStatus.AVAILABLE
    new_seat.status = SeatStatus.ASSIGNED
    
    # Create notification
    create_notification(
        db, employee, "changed",
        from_seat=old_seat.seat_number,
        to_seat=new_seat.seat_number
    )
    
    # Create audit log
    create_audit_log(
        db,
        action="Seat Changed",
        employee_id=employee.id,
        from_seat_id=old_seat.id,
        to_seat_id=new_seat.id,
        performed_by=current_user.name,
        source=AuditSource.ADMIN_UI
    )
    
    db.commit()
    
    return {"message": f"{employee.user.name} moved from {old_seat.seat_number} to {new_seat.seat_number}"}


@router.delete("/{assignment_id}", status_code=status.HTTP_200_OK)
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    assignment = db.query(SeatAssignment).filter(SeatAssignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found"
        )
    
    employee = assignment.employee
    seat = assignment.seat
    
    # Update seat status
    seat.status = SeatStatus.AVAILABLE
    
    # Create notification
    create_notification(db, employee, "unassigned", from_seat=seat.seat_number)
    
    # Create audit log
    create_audit_log(
        db,
        action="Seat Unassigned",
        employee_id=employee.id,
        from_seat_id=seat.id,
        performed_by=current_user.name,
        source=AuditSource.ADMIN_UI
    )
    
    # Delete assignment
    db.delete(assignment)
    db.commit()
    
    return {"message": f"{employee.user.name} unassigned from seat {seat.seat_number}"}
