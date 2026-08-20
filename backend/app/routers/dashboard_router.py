from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Employee, Seat, SeatStatus, SeatAssignment, User
from app.schemas import DashboardStats
from app.auth import get_current_admin

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    total_employees = db.query(Employee).count()
    assigned_employees = db.query(SeatAssignment).count()
    unassigned_employees = total_employees - assigned_employees
    
    total_seats = db.query(Seat).count()
    available_seats = db.query(Seat).filter(Seat.status == SeatStatus.AVAILABLE).count()
    
    return DashboardStats(
        total_employees=total_employees,
        assigned_employees=assigned_employees,
        unassigned_employees=unassigned_employees,
        total_seats=total_seats,
        available_seats=available_seats
    )
