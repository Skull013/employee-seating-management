from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.models import Seat, SeatAssignment, Employee, SeatStatus, User
from app.schemas import SeatCreate, SeatResponse, EmployeeInfo
from app.auth import get_current_admin

router = APIRouter(prefix="/api/seats", tags=["seats"])


def get_seat_response(seat: Seat, db: Session) -> SeatResponse:
    employee_info = None
    assigned_at = None
    
    if seat.seat_assignment:
        assignment = seat.seat_assignment
        employee = assignment.employee
        employee_info = EmployeeInfo(
            id=employee.id,
            name=employee.user.name,
            email=employee.user.email,
            department=employee.department,
            designation=employee.designation
        )
        assigned_at = assignment.assigned_at
    
    return SeatResponse(
        id=seat.id,
        seat_number=seat.seat_number,
        floor=seat.floor,
        zone=seat.zone,
        status=seat.status,
        employee=employee_info,
        assigned_at=assigned_at
    )


@router.get("", response_model=List[SeatResponse])
def get_seats(
    search: Optional[str] = Query(None),
    floor: Optional[int] = Query(None),
    zone: Optional[str] = Query(None),
    status: Optional[SeatStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    query = db.query(Seat)
    
    if search:
        query = query.filter(Seat.seat_number.ilike(f"%{search}%"))
    
    if floor is not None:
        query = query.filter(Seat.floor == floor)
    
    if zone:
        query = query.filter(Seat.zone == zone)
    
    if status:
        query = query.filter(Seat.status == status)
    
    seats = query.order_by(Seat.floor, Seat.zone, Seat.seat_number).all()
    
    return [get_seat_response(seat, db) for seat in seats]


@router.get("/{seat_id}", response_model=SeatResponse)
def get_seat(
    seat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    seat = db.query(Seat).filter(Seat.id == seat_id).first()
    if not seat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Seat not found"
        )
    return get_seat_response(seat, db)


@router.post("", response_model=SeatResponse, status_code=status.HTTP_201_CREATED)
def create_seat(
    seat_data: SeatCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    # Check if seat number already exists
    existing = db.query(Seat).filter(Seat.seat_number == seat_data.seat_number).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Seat number already exists"
        )
    
    seat = Seat(
        seat_number=seat_data.seat_number,
        floor=seat_data.floor,
        zone=seat_data.zone,
        status=SeatStatus.AVAILABLE
    )
    db.add(seat)
    db.commit()
    db.refresh(seat)
    
    return get_seat_response(seat, db)
