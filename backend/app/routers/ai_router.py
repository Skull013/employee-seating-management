from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import (
    Employee, Seat, SeatAssignment, SeatStatus, 
    AuditLog, AuditSource, Notification, NotificationType, User
)
from app.schemas import AICommandRequest, AICommandResponse, AIConfirmRequest, AIIntent
from app.auth import get_current_admin
from app.services.ai_service import interpret_command

router = APIRouter(prefix="/api/ai", tags=["ai"])


def create_notification(
    db: Session,
    employee: Employee,
    action: str,
    from_seat: str = None,
    to_seat: str = None
):
    if action == "assigned":
        title = "Seat Assigned"
        message = f"Hi {employee.user.name}, you have been assigned to seat {to_seat} by AI Assistant."
        notif_type = NotificationType.SEAT_ASSIGNMENT
    elif action == "changed":
        title = "Seat Assignment Updated"
        message = f"Hi {employee.user.name}, your office seat has been changed from {from_seat} to {to_seat} by AI Assistant."
        notif_type = NotificationType.SEAT_CHANGE
    else:  # unassigned
        title = "Seat Unassigned"
        message = f"Hi {employee.user.name}, your seat {from_seat} has been unassigned by AI Assistant."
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
    performed_by: str = "AI Assistant"
):
    audit_log = AuditLog(
        action=action,
        employee_id=employee_id,
        from_seat_id=from_seat_id,
        to_seat_id=to_seat_id,
        performed_by=performed_by,
        source=AuditSource.AI_ASSISTANT
    )
    db.add(audit_log)


def find_employee_by_name(db: Session, name: str):
    """Find employee by name (supports first name, last name, or full name)"""
    search_pattern = f"%{name}%"
    return db.query(Employee).join(User).filter(
        User.name.ilike(search_pattern)
    ).first()


def find_seat_by_number(db: Session, seat_number: str):
    """Find seat by seat number"""
    return db.query(Seat).filter(Seat.seat_number == seat_number).first()


@router.post("/command", response_model=AICommandResponse)
async def process_ai_command(
    request: AICommandRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Process natural language command using Gemini AI"""
    
    print(f"[AI Router] Received command: {request.prompt}")
    
    # Use Gemini to interpret the command
    intent = interpret_command(request.prompt)
    
    print(f"[AI Router] Intent: {intent.intent}")
    
    if intent.intent == "ERROR":
        return AICommandResponse(
            success=False,
            message="AI service is temporarily unavailable. Please try again in a moment.",
            requires_confirmation=False
        )
    
    if intent.intent == "UNKNOWN":
        return AICommandResponse(
            success=False,
            message="I couldn't understand your request. Please try commands like:\n• Move [employee] to [seat]\n• Assign [employee] to [seat]\n• Where is [employee] sitting?\n• Show available seats on floor [number]",
            requires_confirmation=False
        )
    
    # Handle GET_EMPLOYEE_SEAT (read-only, no confirmation needed)
    if intent.intent == "GET_EMPLOYEE_SEAT":
        if not intent.employee_name:
            return AICommandResponse(
                success=False,
                message="Please specify which employee you want to find.",
                requires_confirmation=False
            )
        
        employee = find_employee_by_name(db, intent.employee_name)
        if not employee:
            return AICommandResponse(
                success=False,
                message=f"Employee '{intent.employee_name}' was not found.",
                requires_confirmation=False
            )
        
        if not employee.seat_assignment:
            return AICommandResponse(
                success=True,
                message=f"{employee.user.name} does not have a seat assigned.",
                requires_confirmation=False
            )
        
        seat = employee.seat_assignment.seat
        return AICommandResponse(
            success=True,
            message=f"{employee.user.name} is currently assigned to seat {seat.seat_number} (Floor {seat.floor}, Zone {seat.zone}).",
            data={
                "employee": employee.user.name,
                "seat": seat.seat_number,
                "floor": seat.floor,
                "zone": seat.zone
            },
            requires_confirmation=False
        )
    
    # Handle LIST_AVAILABLE_SEATS (read-only, no confirmation needed)
    if intent.intent == "LIST_AVAILABLE_SEATS":
        query = db.query(Seat).filter(Seat.status == SeatStatus.AVAILABLE)
        
        if intent.floor is not None:
            query = query.filter(Seat.floor == intent.floor)
        
        available_seats = query.order_by(Seat.floor, Seat.zone, Seat.seat_number).all()
        
        if not available_seats:
            filter_msg = f" on floor {intent.floor}" if intent.floor else ""
            return AICommandResponse(
                success=True,
                message=f"No available seats found{filter_msg}.",
                requires_confirmation=False
            )
        
        seats_by_floor = {}
        for seat in available_seats:
            if seat.floor not in seats_by_floor:
                seats_by_floor[seat.floor] = []
            seats_by_floor[seat.floor].append(f"{seat.seat_number} (Zone {seat.zone})")
        
        message_parts = [f"Available seats:"]
        for floor in sorted(seats_by_floor.keys()):
            message_parts.append(f"\nFloor {floor}: {', '.join(seats_by_floor[floor])}")
        
        return AICommandResponse(
            success=True,
            message="\n".join(message_parts),
            data={"available_seats": [s.seat_number for s in available_seats]},
            requires_confirmation=False
        )
    
    # For modification commands, validate and prepare confirmation
    
    # Handle MOVE_EMPLOYEE
    if intent.intent == "MOVE_EMPLOYEE":
        if not intent.employee_name or not intent.target_seat:
            return AICommandResponse(
                success=False,
                message="Please specify both the employee name and target seat. Example: 'Move Rahul to B-05'",
                requires_confirmation=False
            )
        
        employee = find_employee_by_name(db, intent.employee_name)
        if not employee:
            return AICommandResponse(
                success=False,
                message=f"Employee '{intent.employee_name}' was not found.",
                requires_confirmation=False
            )
        
        if not employee.seat_assignment:
            return AICommandResponse(
                success=False,
                message=f"{employee.user.name} does not have a current seat. Use 'Assign' instead of 'Move'.",
                requires_confirmation=False
            )
        
        target_seat = find_seat_by_number(db, intent.target_seat)
        if not target_seat:
            return AICommandResponse(
                success=False,
                message=f"Seat '{intent.target_seat}' does not exist.",
                requires_confirmation=False
            )
        
        current_seat = employee.seat_assignment.seat
        
        if current_seat.id == target_seat.id:
            return AICommandResponse(
                success=False,
                message=f"{employee.user.name} is already assigned to seat {target_seat.seat_number}.",
                requires_confirmation=False
            )
        
        if target_seat.status != SeatStatus.AVAILABLE:
            occupied_by = target_seat.seat_assignment.employee.user.name if target_seat.seat_assignment else "another employee"
            return AICommandResponse(
                success=False,
                message=f"Seat {target_seat.seat_number} is currently occupied by {occupied_by}. Please choose another available seat.",
                requires_confirmation=False
            )
        
        # Return confirmation request
        return AICommandResponse(
            success=True,
            message=f"Ready to move {employee.user.name} from {current_seat.seat_number} to {target_seat.seat_number}.",
            requires_confirmation=True,
            confirmation_data={
                "intent": intent.intent,
                "employee_id": employee.id,
                "employee_name": employee.user.name,
                "current_seat": current_seat.seat_number,
                "target_seat": target_seat.seat_number,
                "target_seat_id": target_seat.id,
                "current_seat_id": current_seat.id
            }
        )
    
    # Handle ASSIGN_EMPLOYEE
    if intent.intent == "ASSIGN_EMPLOYEE":
        if not intent.employee_name or not intent.target_seat:
            return AICommandResponse(
                success=False,
                message="Please specify both the employee name and target seat. Example: 'Assign Priya to C-12'",
                requires_confirmation=False
            )
        
        employee = find_employee_by_name(db, intent.employee_name)
        if not employee:
            return AICommandResponse(
                success=False,
                message=f"Employee '{intent.employee_name}' was not found.",
                requires_confirmation=False
            )
        
        if employee.seat_assignment:
            current_seat = employee.seat_assignment.seat
            return AICommandResponse(
                success=False,
                message=f"{employee.user.name} already has seat {current_seat.seat_number}. Use 'Move' to change seats.",
                requires_confirmation=False
            )
        
        target_seat = find_seat_by_number(db, intent.target_seat)
        if not target_seat:
            return AICommandResponse(
                success=False,
                message=f"Seat '{intent.target_seat}' does not exist.",
                requires_confirmation=False
            )
        
        if target_seat.status != SeatStatus.AVAILABLE:
            occupied_by = target_seat.seat_assignment.employee.user.name if target_seat.seat_assignment else "another employee"
            return AICommandResponse(
                success=False,
                message=f"Seat {target_seat.seat_number} is currently occupied by {occupied_by}. Please choose another available seat.",
                requires_confirmation=False
            )
        
        # Return confirmation request
        return AICommandResponse(
            success=True,
            message=f"Ready to assign {employee.user.name} to seat {target_seat.seat_number}.",
            requires_confirmation=True,
            confirmation_data={
                "intent": intent.intent,
                "employee_id": employee.id,
                "employee_name": employee.user.name,
                "target_seat": target_seat.seat_number,
                "target_seat_id": target_seat.id
            }
        )
    
    # Handle UNASSIGN_EMPLOYEE
    if intent.intent == "UNASSIGN_EMPLOYEE":
        if not intent.employee_name:
            return AICommandResponse(
                success=False,
                message="Please specify which employee to unassign. Example: 'Unassign Rahul'",
                requires_confirmation=False
            )
        
        employee = find_employee_by_name(db, intent.employee_name)
        if not employee:
            return AICommandResponse(
                success=False,
                message=f"Employee '{intent.employee_name}' was not found.",
                requires_confirmation=False
            )
        
        if not employee.seat_assignment:
            return AICommandResponse(
                success=False,
                message=f"{employee.user.name} does not have a seat assigned.",
                requires_confirmation=False
            )
        
        current_seat = employee.seat_assignment.seat
        
        # Return confirmation request
        return AICommandResponse(
            success=True,
            message=f"Ready to unassign {employee.user.name} from seat {current_seat.seat_number}.",
            requires_confirmation=True,
            confirmation_data={
                "intent": intent.intent,
                "employee_id": employee.id,
                "employee_name": employee.user.name,
                "current_seat": current_seat.seat_number,
                "current_seat_id": current_seat.id
            }
        )
    
    return AICommandResponse(
        success=False,
        message="This command is not yet supported.",
        requires_confirmation=False
    )


@router.post("/confirm", response_model=AICommandResponse)
async def confirm_ai_command(
    request: AIConfirmRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Execute confirmed AI command"""
    
    intent = request.intent
    
    try:
        # Handle MOVE_EMPLOYEE
        if intent.intent == "MOVE_EMPLOYEE":
            employee = db.query(Employee).filter(Employee.id == intent.employee_id).first()
            if not employee or not employee.seat_assignment:
                raise HTTPException(status_code=400, detail="Invalid employee state")
            
            old_seat = employee.seat_assignment.seat
            new_seat = db.query(Seat).filter(Seat.seat_number == intent.target_seat).first()
            
            if not new_seat or new_seat.status != SeatStatus.AVAILABLE:
                raise HTTPException(status_code=400, detail="Seat no longer available")
            
            # Update assignment
            employee.seat_assignment.seat_id = new_seat.id
            old_seat.status = SeatStatus.AVAILABLE
            new_seat.status = SeatStatus.ASSIGNED
            
            # Create notification
            create_notification(db, employee, "changed", old_seat.seat_number, new_seat.seat_number)
            
            # Create audit log
            create_audit_log(
                db, "Seat Changed", employee.id,
                old_seat.id, new_seat.id, current_user.name
            )
            
            db.commit()
            
            return AICommandResponse(
                success=True,
                message=f"Successfully moved {employee.user.name} from {old_seat.seat_number} to {new_seat.seat_number}.",
                requires_confirmation=False
            )
        
        # Handle ASSIGN_EMPLOYEE
        if intent.intent == "ASSIGN_EMPLOYEE":
            employee = db.query(Employee).filter(Employee.id == intent.employee_id).first()
            if not employee or employee.seat_assignment:
                raise HTTPException(status_code=400, detail="Invalid employee state")
            
            seat = db.query(Seat).filter(Seat.seat_number == intent.target_seat).first()
            if not seat or seat.status != SeatStatus.AVAILABLE:
                raise HTTPException(status_code=400, detail="Seat no longer available")
            
            # Create assignment
            assignment = SeatAssignment(employee_id=employee.id, seat_id=seat.id)
            db.add(assignment)
            seat.status = SeatStatus.ASSIGNED
            
            # Create notification
            create_notification(db, employee, "assigned", to_seat=seat.seat_number)
            
            # Create audit log
            create_audit_log(db, "Seat Assigned", employee.id, None, seat.id, current_user.name)
            
            db.commit()
            
            return AICommandResponse(
                success=True,
                message=f"Successfully assigned {employee.user.name} to seat {seat.seat_number}.",
                requires_confirmation=False
            )
        
        # Handle UNASSIGN_EMPLOYEE
        if intent.intent == "UNASSIGN_EMPLOYEE":
            employee = db.query(Employee).filter(Employee.id == intent.employee_id).first()
            if not employee or not employee.seat_assignment:
                raise HTTPException(status_code=400, detail="Invalid employee state")
            
            seat = employee.seat_assignment.seat
            seat.status = SeatStatus.AVAILABLE
            
            # Create notification
            create_notification(db, employee, "unassigned", from_seat=seat.seat_number)
            
            # Create audit log
            create_audit_log(db, "Seat Unassigned", employee.id, seat.id, None, current_user.name)
            
            # Delete assignment
            db.delete(employee.seat_assignment)
            db.commit()
            
            return AICommandResponse(
                success=True,
                message=f"Successfully unassigned {employee.user.name} from seat {seat.seat_number}.",
                requires_confirmation=False
            )
        
        return AICommandResponse(
            success=False,
            message="Unknown intent",
            requires_confirmation=False
        )
    
    except Exception as e:
        db.rollback()
        return AICommandResponse(
            success=False,
            message=f"Failed to execute command: {str(e)}",
            requires_confirmation=False
        )
