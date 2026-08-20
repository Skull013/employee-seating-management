# SeatFlow - Employee Seating Management System

A complete, production-ready employee seating management system with AI-powered natural language seat assignment capabilities.

## 🚀 QUICK START - READ THIS FIRST!

### ⚡ Run the Application
```bash
cd "C:\Users\ausu\Desktop\Employee Seating Management"
reset-and-start.bat
```
Wait 1-2 minutes, then open: **http://localhost:5173**

**Login:** `admin@seatflow.demo` / `SeatFlow@2026`

### 📖 Documentation Guide
- **[HOW_TO_RUN.md](HOW_TO_RUN.md)** ← Start here! Complete step-by-step guide
- **[FIX_LOGIN_ISSUE.md](FIX_LOGIN_ISSUE.md)** ← Login button not working?
- **[QUICK_START.md](QUICK_START.md)** ← Quick reference and commands
- **[COMMANDS.md](COMMANDS.md)** ← All available commands
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** ← Detailed diagnostics

### ⚠️ Important
If login doesn't work, run `verify-setup.bat` to check if everything is properly set up.

---

## 🌟 Features

### Core Functionality
- **Seating Management**: Visual interactive office seating map with real-time status
- **Employee Management**: Complete CRUD operations for employee records
- **AI Assistant**: Natural language processing for seat assignments using Google Gemini
- **Role-Based Access**: Separate admin and employee dashboards with proper authorization
- **Real-Time Notifications**: In-app notifications for seat changes
- **Activity Logging**: Complete audit trail of all seating changes
- **Search & Filters**: Advanced filtering by department, floor, zone, and status

### AI Assistant Capabilities
- Move employees between seats using natural language
- Assign unassigned employees to available seats
- Query employee seat locations
- List available seats by floor or zone
- Smart validation and confirmation workflow
- Handles natural language variations

## 🏗️ Architecture

```
Browser
  ↓
React + TypeScript + Vite
  ↓
Axios HTTP Client
  ↓
FastAPI REST API
  ↓
Business Logic / Pydantic Validation
  ↓
SQLAlchemy ORM
  ↓
PostgreSQL Database

AI Flow:
Admin → FastAPI → Gemini API → Structured Intent → Validation → PostgreSQL
```

## 🛠️ Technology Stack

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- React Router
- Axios
- Lucide React (icons)

### Backend
- Python 3.11
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- PostgreSQL
- Google Gemini API

### Authentication
- JWT tokens
- Argon2 password hashing
- Role-based authorization

### DevOps
- Docker
- Docker Compose
- Nginx
- Railway (deployment)

## 📊 Database Schema

### Users
- Stores authentication and basic user information
- Password hashing with Argon2
- Role: ADMIN or EMPLOYEE

### Employees
- Links to Users table
- Department and designation information

### Seats
- Seat number, floor, zone
- Status: AVAILABLE or ASSIGNED

### Seat Assignments
- Links employees to seats
- One-to-one relationship (one employee per seat)

### Notifications
- Employee notifications for seat changes
- Read/unread status

### Audit Logs
- Complete history of seat changes
- Tracks source (ADMIN_UI or AI_ASSISTANT)
- Performed by information

## 🚀 Local Setup

### Prerequisites
- Docker and Docker Compose
- Google Gemini API key

### Quick Start

1. **Clone the repository**
```bash
git clone <repository-url>
cd seatflow
```

2. **Set up environment variables**
```bash
# Backend
cp backend/.env.example backend/.env

# Edit backend/.env and add your Gemini API key:
# GEMINI_API_KEY=your_actual_gemini_api_key_here

# Frontend
cp frontend/.env.example frontend/.env
```

3. **Start with Docker Compose**
```bash
docker-compose up --build
```

This will:
- Start PostgreSQL database
- Run database migrations
- Seed demo data
- Start FastAPI backend on http://localhost:8000
- Start React frontend on http://localhost:5173

4. **Access the application**
- Frontend: http://localhost:5173
- API Documentation: http://localhost:8000/docs

### Demo Credentials

The application includes pre-seeded demo accounts:

**Admin Account:**
- Email: `admin@seatflow.demo`
- Password: `SeatFlow@2026`

**Employee Account:**
- Email: `rahul@seatflow.demo`
- Password: `SeatFlow@2026`

## 🧪 Testing

```bash
cd backend
python -m pytest tests/ -v
```

Tests cover:
- Authentication (login, logout, protected routes)
- Employee CRUD operations
- Seat management
- Assignment validation
- AI command processing

## 🤖 AI Assistant Usage

The AI Assistant supports natural language commands such as:

**Seat Assignments:**
- "Move Rahul to B-05"
- "Assign Priya to C-12"
- "Please move Rahul Sharma to B-05"
- "Can you assign B-05 to Rahul?"

**Queries:**
- "Where is Rahul sitting?"
- "Show available seats on floor 1"
- "Which seats are free in Zone A?"

**Unassignments:**
- "Unassign Rahul"
- "Remove Priya from her seat"

### AI Flow
1. User enters natural language prompt
2. Gemini interprets intent and extracts entities
3. FastAPI validates employee and seat existence
4. System checks business rules (availability, duplicates)
5. Confirmation dialog shown to user
6. Upon confirmation, atomic transaction executed
7. Audit log created, notification sent

### AI Security
- Gemini **NEVER** accesses database directly
- Gemini **NEVER** executes SQL
- All database operations through FastAPI
- Complete validation before execution
- Transaction safety with rollback

## 📡 API Endpoints

### Authentication
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### Employees
- `GET /api/employees` - List employees (with search/filters)
- `GET /api/employees/{id}` - Get employee details
- `POST /api/employees` - Create employee
- `PUT /api/employees/{id}` - Update employee
- `DELETE /api/employees/{id}` - Delete employee

### Seats
- `GET /api/seats` - List seats (with filters)
- `GET /api/seats/{id}` - Get seat details
- `POST /api/seats` - Create seat

### Assignments
- `POST /api/assignments` - Assign employee to seat
- `PUT /api/assignments/{id}` - Change employee seat
- `DELETE /api/assignments/{id}` - Unassign employee

### AI Assistant
- `POST /api/ai/command` - Process natural language command
- `POST /api/ai/confirm` - Confirm and execute AI command

### Notifications
- `GET /api/notifications` - Get user notifications
- `PATCH /api/notifications/{id}/read` - Mark as read

### Dashboard & Activity
- `GET /api/dashboard/stats` - Dashboard statistics
- `GET /api/audit-logs` - Activity logs

### Employee Dashboard
- `GET /api/employee/me` - Get own employee info
- `GET /api/employee/seat-history` - Get seat history

## 🚢 Railway Deployment

### Prerequisites
1. Railway account
2. PostgreSQL database provisioned on Railway
3. Environment variables configured

### Deployment Steps

1. **Create new Railway project**

2. **Add PostgreSQL service**
   - Railway will provide DATABASE_URL

3. **Deploy backend**
```bash
cd backend
railway up
```

4. **Set environment variables** in Railway dashboard:
```
DATABASE_URL=<from Railway PostgreSQL>
GEMINI_API_KEY=<your key>
JWT_SECRET=<generate secure secret>
FRONTEND_URL=<your frontend Railway URL>
```

5. **Deploy frontend**
```bash
cd frontend
railway up
```

6. **Set frontend environment variable**:
```
VITE_API_URL=<your backend Railway URL>
```

7. **Run database migrations and seeding**
```bash
# In Railway backend service
python seed_data.py
```

### Post-Deployment
- Test login with demo credentials
- Verify AI Assistant with Gemini integration
- Check all CRUD operations
- Ensure notifications work
- Validate audit logging

## 🔒 Security Features

- **Password Security**: Argon2 hashing
- **JWT Authentication**: Secure token-based auth
- **Role-Based Access Control**: Admin vs Employee permissions
- **Input Validation**: Pydantic schemas
- **SQL Injection Protection**: SQLAlchemy ORM
- **CORS Configuration**: Proper origin restrictions
- **Environment Variables**: Secrets not in code
- **AI Safety**: Gemini isolated from database

## 🎨 UI/UX Design

- Professional light theme
- Clean, modern interface
- Consistent design system
- Responsive layout (desktop, tablet, mobile)
- Accessible color contrast
- Intuitive navigation
- Real-time feedback
- Loading states and error handling

## 📈 Future Improvements

- Real-time WebSocket updates
- Advanced analytics dashboard
- Floor plan visualization
- Bulk seat assignments
- Employee self-service requests
- Seat preferences and booking
- Integration with calendar systems
- Mobile app
- Multi-office support
- Advanced reporting

## 📝 License

This project is created for assessment purposes.

## 👥 Support

For issues or questions, please contact the development team.

---

**Built with ❤️ for modern office management**
