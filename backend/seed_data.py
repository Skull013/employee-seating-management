from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import User, Employee, Seat, SeatAssignment, UserRole, SeatStatus
from app.auth import get_password_hash

def seed_database():
    """Seed the database with demo data - IDEMPOTENT"""
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        print("Starting database seeding process...")
        
        # Track what was created vs what already existed
        stats = {
            "users_created": 0,
            "users_existing": 0,
            "employees_created": 0,
            "employees_existing": 0,
            "seats_created": 0,
            "seats_existing": 0,
            "assignments_created": 0,
            "assignments_existing": 0
        }
        
        # Create Admin user - check if exists first
        admin_email = "admin@seatflow.demo"
        admin_user = db.query(User).filter(User.email == admin_email).first()
        
        if not admin_user:
            admin_user = User(
                name="Admin Evaluator",
                email=admin_email,
                password_hash=get_password_hash("SeatFlow@2026"),
                role=UserRole.ADMIN,
                is_active=True
            )
            db.add(admin_user)
            db.flush()
            stats["users_created"] += 1
            print(f"✓ Created admin user: {admin_email}")
        else:
            stats["users_existing"] += 1
            print(f"✓ Admin user already exists: {admin_email}")
        
        # Create Employee users - check each one
        employees_data = [
            {"name": "Rahul Sharma", "email": "rahul@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "Software Engineer"},
            {"name": "Priya Patel", "email": "priya@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "Senior Engineer"},
            {"name": "Amit Kumar", "email": "amit@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "Tech Lead"},
            {"name": "Sneha Reddy", "email": "sneha@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "Frontend Developer"},
            {"name": "Arjun Singh", "email": "arjun@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "Backend Developer"},
            {"name": "Kavya Nair", "email": "kavya@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "DevOps Engineer"},
            {"name": "Rohit Verma", "email": "rohit@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "QA Engineer"},
            {"name": "Anjali Gupta", "email": "anjali@seatflow.demo", "password": "SeatFlow@2026", "dept": "Engineering", "designation": "Data Engineer"},
            
            {"name": "Vikram Mehta", "email": "vikram@seatflow.demo", "password": "SeatFlow@2026", "dept": "Human Resources", "designation": "HR Manager"},
            {"name": "Divya Iyer", "email": "divya@seatflow.demo", "password": "SeatFlow@2026", "dept": "Human Resources", "designation": "Recruiter"},
            {"name": "Ravi Krishnan", "email": "ravi@seatflow.demo", "password": "SeatFlow@2026", "dept": "Human Resources", "designation": "HR Associate"},
            {"name": "Meera Joshi", "email": "meera@seatflow.demo", "password": "SeatFlow@2026", "dept": "Human Resources", "designation": "HR Coordinator"},
            
            {"name": "Karthik Reddy", "email": "karthik@seatflow.demo", "password": "SeatFlow@2026", "dept": "Finance", "designation": "Financial Analyst"},
            {"name": "Neha Kapoor", "email": "neha@seatflow.demo", "password": "SeatFlow@2026", "dept": "Finance", "designation": "Accountant"},
            {"name": "Sanjay Pillai", "email": "sanjay@seatflow.demo", "password": "SeatFlow@2026", "dept": "Finance", "designation": "Finance Manager"},
            {"name": "Pooja Desai", "email": "pooja@seatflow.demo", "password": "SeatFlow@2026", "dept": "Finance", "designation": "Accounts Payable"},
            {"name": "Aditya Malhotra", "email": "aditya@seatflow.demo", "password": "SeatFlow@2026", "dept": "Finance", "designation": "Tax Consultant"},
            
            {"name": "Simran Kaur", "email": "simran@seatflow.demo", "password": "SeatFlow@2026", "dept": "Marketing", "designation": "Marketing Manager"},
            {"name": "Manish Rao", "email": "manish@seatflow.demo", "password": "SeatFlow@2026", "dept": "Marketing", "designation": "Content Writer"},
            {"name": "Ritika Bansal", "email": "ritika@seatflow.demo", "password": "SeatFlow@2026", "dept": "Marketing", "designation": "Social Media Manager"},
            {"name": "Gaurav Saxena", "email": "gaurav@seatflow.demo", "password": "SeatFlow@2026", "dept": "Marketing", "designation": "SEO Specialist"},
            {"name": "Tanya Mishra", "email": "tanya@seatflow.demo", "password": "SeatFlow@2026", "dept": "Marketing", "designation": "Brand Manager"},
            
            {"name": "Siddharth Agarwal", "email": "siddharth@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Operations Manager"},
            {"name": "Ishita Bose", "email": "ishita@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Office Coordinator"},
            {"name": "Nikhil Choudhary", "email": "nikhil@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Facilities Manager"},
            {"name": "Aarti Jain", "email": "aarti@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Admin Assistant"},
            {"name": "Varun Yadav", "email": "varun@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Logistics Coordinator"},
            {"name": "Shruti Pandey", "email": "shruti@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Operations Analyst"},
            {"name": "Harsh Bhardwaj", "email": "harsh@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Supply Chain Manager"},
            {"name": "Nidhi Sinha", "email": "nidhi@seatflow.demo", "password": "SeatFlow@2026", "dept": "Operations", "designation": "Process Manager"},
        ]
        
        employee_objects = []
        for emp_data in employees_data:
            # Check if user exists by email
            existing_user = db.query(User).filter(User.email == emp_data["email"]).first()
            
            if not existing_user:
                user = User(
                    name=emp_data["name"],
                    email=emp_data["email"],
                    password_hash=get_password_hash(emp_data["password"]),
                    role=UserRole.EMPLOYEE,
                    is_active=True
                )
                db.add(user)
                db.flush()
                stats["users_created"] += 1
                
                employee = Employee(
                    user_id=user.id,
                    department=emp_data["dept"],
                    designation=emp_data["designation"]
                )
                db.add(employee)
                db.flush()
                stats["employees_created"] += 1
                employee_objects.append(employee)
            else:
                stats["users_existing"] += 1
                # Get the associated employee record
                existing_employee = db.query(Employee).filter(Employee.user_id == existing_user.id).first()
                if existing_employee:
                    stats["employees_existing"] += 1
                    employee_objects.append(existing_employee)
                else:
                    # User exists but no employee record - create it
                    employee = Employee(
                        user_id=existing_user.id,
                        department=emp_data["dept"],
                        designation=emp_data["designation"]
                    )
                    db.add(employee)
                    db.flush()
                    stats["employees_created"] += 1
                    employee_objects.append(employee)
        
        db.flush()
        print(f"✓ Users: {stats['users_created']} created, {stats['users_existing']} already exist")
        print(f"✓ Employees: {stats['employees_created']} created, {stats['employees_existing']} already exist")
        
        # Create seats - check each one by seat_number
        zones = {
            1: ["A", "B", "C"],
            2: ["A", "B", "C"],
        }
        
        seat_objects = []
        for floor, floor_zones in zones.items():
            for zone in floor_zones:
                for num in range(1, 21):
                    seat_number = f"{zone}-{num:02d}"
                    
                    # Check if seat already exists
                    existing_seat = db.query(Seat).filter(Seat.seat_number == seat_number).first()
                    
                    if not existing_seat:
                        seat = Seat(
                            seat_number=seat_number,
                            floor=floor,
                            zone=zone,
                            status=SeatStatus.AVAILABLE
                        )
                        db.add(seat)
                        db.flush()
                        stats["seats_created"] += 1
                        seat_objects.append(seat)
                    else:
                        stats["seats_existing"] += 1
                        seat_objects.append(existing_seat)
        
        db.flush()
        print(f"✓ Seats: {stats['seats_created']} created, {stats['seats_existing']} already exist")
        
        # Assign seats to first 24 employees (leaving some unassigned) - only if not already assigned
        assignments_to_create = min(24, len(employee_objects), len(seat_objects))
        
        for i in range(assignments_to_create):
            employee = employee_objects[i]
            seat = seat_objects[i]
            
            # Check if this employee already has an assignment
            existing_assignment = db.query(SeatAssignment).filter(
                SeatAssignment.employee_id == employee.id
            ).first()
            
            if not existing_assignment:
                # Also check if the seat is already assigned to someone else
                seat_taken = db.query(SeatAssignment).filter(
                    SeatAssignment.seat_id == seat.id
                ).first()
                
                if not seat_taken:
                    assignment = SeatAssignment(
                        employee_id=employee.id,
                        seat_id=seat.id
                    )
                    db.add(assignment)
                    seat.status = SeatStatus.ASSIGNED
                    stats["assignments_created"] += 1
                else:
                    stats["assignments_existing"] += 1
            else:
                stats["assignments_existing"] += 1
        
        db.commit()
        print(f"✓ Seat Assignments: {stats['assignments_created']} created, {stats['assignments_existing']} already exist")
        print("")
        print("=" * 60)
        print("DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print(f"Total users: {stats['users_created'] + stats['users_existing']} ({stats['users_created']} new, {stats['users_existing']} existing)")
        print(f"Total employees: {stats['employees_created'] + stats['employees_existing']} ({stats['employees_created']} new, {stats['employees_existing']} existing)")
        print(f"Total seats: {stats['seats_created'] + stats['seats_existing']} ({stats['seats_created']} new, {stats['seats_existing']} existing)")
        print(f"Total assignments: {stats['assignments_created'] + stats['assignments_existing']} ({stats['assignments_created']} new, {stats['assignments_existing']} existing)")
        print("=" * 60)
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        import traceback
        print(traceback.format_exc())
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
