from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import (
    auth_router,
    employee_router,
    seat_router,
    assignment_router,
    notification_router,
    audit_router,
    dashboard_router,
    employee_dashboard_router,
    ai_router
)

app = FastAPI(
    title="SeatFlow API",
    description="Employee Seating Management System with AI Assistant",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_router.router)
app.include_router(employee_router.router)
app.include_router(seat_router.router)
app.include_router(assignment_router.router)
app.include_router(notification_router.router)
app.include_router(audit_router.router)
app.include_router(dashboard_router.router)
app.include_router(employee_dashboard_router.router)
app.include_router(ai_router.router)


@app.get("/")
def root():
    return {
        "message": "SeatFlow API - Employee Seating Management System",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
