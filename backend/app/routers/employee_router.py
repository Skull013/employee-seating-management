from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from app.database import get_db
from app.models import User, Employee, UserRole, SeatAssignment
from app.schemas import (
    EmployeeCreate, EmployeeResponse, EmployeeUpdate, EmployeeInfo, SeatInfo
)
from app.auth import get_current_admin, get_password_hash

router = APIRouter(prefix="/api/employees", tags=["employees"])


def get_employee_response(employee: Employee) -> EmployeeResponse:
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


@router.get("", response_model=List[EmployeeResponse])
def get_employees(
    search: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    has_seat: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    query = db.query(Employee).join(User)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                User.name.ilike(search_filter),
                User.email.ilike(search_filter)
            )
        )
    
    if department:
        query = query.filter(Employee.department == department)
    
    employees = query.all()
    
    if has_seat is not None:
        if has_seat:
            employees = [emp for emp in employees if emp.seat_assignment is not None]
        else:
            employees = [emp for emp in employees if emp.seat_assignment is None]
    
    return [get_employee_response(emp) for emp in employees]


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    return get_employee_response(employee)


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == employee_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create user
    user = User(
        name=employee_data.name,
        email=employee_data.email,
        password_hash=get_password_hash(employee_data.password),
        role=UserRole.EMPLOYEE,
        is_active=True
    )
    db.add(user)
    db.flush()
    
    # Create employee
    employee = Employee(
        user_id=user.id,
        department=employee_data.department,
        designation=employee_data.designation
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    
    return get_employee_response(employee)


@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    user = employee.user
    
    if employee_data.name is not None:
        user.name = employee_data.name
    
    if employee_data.email is not None:
        # Check if new email is already taken
        existing = db.query(User).filter(
            User.email == employee_data.email,
            User.id != user.id
        ).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        user.email = employee_data.email
    
    if employee_data.department is not None:
        employee.department = employee_data.department
    
    if employee_data.designation is not None:
        employee.designation = employee_data.designation
    
    db.commit()
    db.refresh(employee)
    
    return get_employee_response(employee)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found"
        )
    
    # Unassign seat if assigned
    if employee.seat_assignment:
        seat = employee.seat_assignment.seat
        seat.status = "AVAILABLE"
        db.delete(employee.seat_assignment)
    
    # Delete employee and user
    user = employee.user
    db.delete(employee)
    db.delete(user)
    db.commit()
