from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from app.models import UserRole, SeatStatus, NotificationType, AuditSource


# User Schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: UserRole


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Auth Schemas
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Employee Schemas
class EmployeeBase(BaseModel):
    department: str
    designation: str


class EmployeeCreate(EmployeeBase):
    name: str
    email: EmailStr
    password: str


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    designation: Optional[str] = None


class SeatInfo(BaseModel):
    id: int
    seat_number: str
    floor: int
    zone: str
    status: SeatStatus

    class Config:
        from_attributes = True


class EmployeeResponse(BaseModel):
    id: int
    user_id: int
    name: str
    email: str
    department: str
    designation: str
    current_seat: Optional[SeatInfo] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Seat Schemas
class SeatBase(BaseModel):
    seat_number: str
    floor: int
    zone: str


class SeatCreate(SeatBase):
    pass


class EmployeeInfo(BaseModel):
    id: int
    name: str
    email: str
    department: str
    designation: str

    class Config:
        from_attributes = True


class SeatResponse(BaseModel):
    id: int
    seat_number: str
    floor: int
    zone: str
    status: SeatStatus
    employee: Optional[EmployeeInfo] = None
    assigned_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Assignment Schemas
class AssignmentCreate(BaseModel):
    employee_id: int
    seat_id: int


class AssignmentUpdate(BaseModel):
    seat_id: int


class AssignmentResponse(BaseModel):
    id: int
    employee_id: int
    seat_id: int
    assigned_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Notification Schemas
class NotificationResponse(BaseModel):
    id: int
    employee_id: int
    title: str
    message: str
    type: NotificationType
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Audit Log Schemas
class AuditLogResponse(BaseModel):
    id: int
    action: str
    employee_name: str
    from_seat: Optional[str] = None
    to_seat: Optional[str] = None
    performed_by: str
    source: AuditSource
    created_at: datetime

    class Config:
        from_attributes = True


# Dashboard Schemas
class DashboardStats(BaseModel):
    total_employees: int
    assigned_employees: int
    unassigned_employees: int
    total_seats: int
    available_seats: int


# AI Assistant Schemas
class AIIntent(BaseModel):
    intent: str
    employee_name: Optional[str] = None
    employee_id: Optional[int] = None
    target_seat: Optional[str] = None
    floor: Optional[int] = None
    department: Optional[str] = None
    query: Optional[str] = None


class AICommandRequest(BaseModel):
    prompt: str


class AICommandResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None
    requires_confirmation: bool = False
    confirmation_data: Optional[dict] = None


class AIConfirmRequest(BaseModel):
    intent: AIIntent
