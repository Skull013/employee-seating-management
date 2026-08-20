from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Enum as SQLEnum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    EMPLOYEE = "EMPLOYEE"


class SeatStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"
    ASSIGNED = "ASSIGNED"


class NotificationType(str, enum.Enum):
    SEAT_ASSIGNMENT = "SEAT_ASSIGNMENT"
    SEAT_CHANGE = "SEAT_CHANGE"
    SEAT_UNASSIGNMENT = "SEAT_UNASSIGNMENT"


class AuditSource(str, enum.Enum):
    ADMIN_UI = "ADMIN_UI"
    AI_ASSISTANT = "AI_ASSISTANT"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(SQLEnum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship("Employee", back_populates="user", uselist=False)


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    department = Column(String, nullable=False)
    designation = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="employee")
    seat_assignment = relationship("SeatAssignment", back_populates="employee", uselist=False)
    notifications = relationship("Notification", back_populates="employee")
    audit_logs = relationship("AuditLog", back_populates="employee")


class Seat(Base):
    __tablename__ = "seats"

    id = Column(Integer, primary_key=True, index=True)
    seat_number = Column(String, unique=True, nullable=False, index=True)
    floor = Column(Integer, nullable=False)
    zone = Column(String, nullable=False)
    status = Column(SQLEnum(SeatStatus), default=SeatStatus.AVAILABLE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    seat_assignment = relationship("SeatAssignment", back_populates="seat", uselist=False)


class SeatAssignment(Base):
    __tablename__ = "seat_assignments"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), unique=True, nullable=False)
    seat_id = Column(Integer, ForeignKey("seats.id"), unique=True, nullable=False)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship("Employee", back_populates="seat_assignment")
    seat = relationship("Seat", back_populates="seat_assignment")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    type = Column(SQLEnum(NotificationType), nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    employee = relationship("Employee", back_populates="notifications")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String, nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    from_seat_id = Column(Integer, ForeignKey("seats.id"), nullable=True)
    to_seat_id = Column(Integer, ForeignKey("seats.id"), nullable=True)
    performed_by = Column(String, nullable=False)
    source = Column(SQLEnum(AuditSource), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    employee = relationship("Employee", back_populates="audit_logs")
    from_seat = relationship("Seat", foreign_keys=[from_seat_id])
    to_seat = relationship("Seat", foreign_keys=[to_seat_id])
