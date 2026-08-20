import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db
from app.models import User, Employee, UserRole
from app.auth import get_password_hash

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def test_admin():
    db = TestingSessionLocal()
    user = User(
        name="Test Admin",
        email="admin@test.com",
        password_hash=get_password_hash("testpass123"),
        role=UserRole.ADMIN,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    db.close()
    return user


@pytest.fixture
def test_employee():
    db = TestingSessionLocal()
    user = User(
        name="Test Employee",
        email="employee@test.com",
        password_hash=get_password_hash("testpass123"),
        role=UserRole.EMPLOYEE,
        is_active=True
    )
    db.add(user)
    db.flush()
    
    employee = Employee(
        user_id=user.id,
        department="Engineering",
        designation="Software Engineer"
    )
    db.add(employee)
    db.commit()
    db.close()
    return user


def test_successful_admin_login(test_admin):
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@test.com", "password": "testpass123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "admin@test.com"
    assert data["user"]["role"] == "ADMIN"


def test_successful_employee_login(test_employee):
    response = client.post(
        "/api/auth/login",
        json={"email": "employee@test.com", "password": "testpass123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "employee@test.com"
    assert data["user"]["role"] == "EMPLOYEE"


def test_invalid_email_login():
    response = client.post(
        "/api/auth/login",
        json={"email": "nonexistent@test.com", "password": "wrongpass"}
    )
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]


def test_invalid_password_login(test_admin):
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@test.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]


def test_get_current_user(test_admin):
    # Login first
    login_response = client.post(
        "/api/auth/login",
        json={"email": "admin@test.com", "password": "testpass123"}
    )
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "admin@test.com"


def test_unauthorized_access():
    response = client.get("/api/auth/me")
    assert response.status_code == 403
