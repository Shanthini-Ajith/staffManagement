# Staff Management System

A comprehensive Django REST Framework-based Staff Management System for managing employees, departments, leave requests, and attendance tracking.

## Tech Stack

- **Backend**: Django 4.2.7
- **API Framework**: Django REST Framework 3.14.0
- **Authentication**: JWT (djangorestframework-simplejwt 5.3.0)
- **Database**: PostgreSQL (with SQLite fallback for development)
- **CORS**: django-cors-headers 4.3.0
- **Filtering**: django-filter 23.3
- **Container**: Docker & Docker Compose
- **WSGI Server**: Gunicorn 21.2.0

## Project Structure

```
staffManagement/
├── manage.py                          # Django management script
├── requirements.txt                   # Python dependencies
├── Dockerfile                         # Docker configuration
├── docker-compose.yml                 # Docker Compose services
├── .env.example                       # Environment variables template
├── .gitignore                         # Git ignore rules
├── README.md                          # This file
│
├── staff_management/                  # Main project configuration
│   ├── __init__.py
│   ├── settings.py                    # Django settings
│   ├── urls.py                        # URL routing
│   ├── asgi.py                        # ASGI configuration
│   └── wsgi.py                        # WSGI configuration
│
├── accounts/                          # User authentication app
│   ├── __init__.py
│   ├── apps.py                        # App configuration
│   ├── models.py                      # Custom User model
│   ├── serializers.py                 # User serializers
│   ├── views.py                       # Auth views
│   ├── urls.py                        # Auth URL routing
│   ├── permissions.py                 # Custom permissions
│   ├── admin.py                       # Admin configuration
│   └── migrations/
│
└── staff/                             # Staff management app
    ├── __init__.py
    ├── apps.py                        # App configuration
    ├── models.py                      # Department, StaffProfile, Leave, Attendance
    ├── serializers.py                 # API serializers
    ├── views.py                       # API views
    ├── urls.py                        # URL routing
    ├── filters.py                     # Custom filters
    ├── admin.py                       # Admin configuration
    └── migrations/
```

## API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register/` | Register new user | No |
| POST | `/api/auth/login/` | Login and get JWT tokens | No |
| POST | `/api/auth/refresh/` | Refresh access token | No |
| GET/PUT | `/api/auth/profile/` | Get/update user profile | Yes |
| PUT | `/api/auth/change-password/` | Change password | Yes |

### Department Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/departments/` | List all departments | Yes |
| POST | `/api/departments/` | Create department | Admin |
| GET | `/api/departments/{id}/` | Get department details | Yes |
| PUT | `/api/departments/{id}/` | Update department | Admin |
| DELETE | `/api/departments/{id}/` | Delete department | Admin |

### Staff Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/staff/` | List all staff | Yes |
| POST | `/api/staff/` | Create staff | Admin |
| GET | `/api/staff/{id}/` | Get staff details | Yes |
| PUT | `/api/staff/{id}/` | Update staff | Manager/Admin/Owner |
| DELETE | `/api/staff/{id}/` | Delete staff | Admin |
| GET | `/api/staff/{id}/attendance_summary/` | Get attendance summary | Yes |
| GET | `/api/staff/{id}/leave_summary/` | Get leave summary | Yes |

### Leave Request Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/leaves/` | List leave requests | Yes |
| POST | `/api/leaves/` | Create leave request | Yes |
| GET | `/api/leaves/{id}/` | Get leave request details | Yes |
| PUT | `/api/leaves/{id}/` | Update leave request | Owner/Manager |
| DELETE | `/api/leaves/{id}/` | Delete leave request | Owner/Admin |
| POST | `/api/leaves/{id}/approve/` | Approve leave request | Manager |
| POST | `/api/leaves/{id}/reject/` | Reject leave request | Manager |

### Attendance Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/attendance/` | List attendance records | Yes |
| POST | `/api/attendance/` | Create attendance record | Manager/Admin |
| GET | `/api/attendance/{id}/` | Get attendance details | Yes |
| PUT | `/api/attendance/{id}/` | Update attendance | Manager/Admin |
| DELETE | `/api/attendance/{id}/` | Delete attendance | Admin |
| POST | `/api/attendance/{id}/check_in/` | Record check-in | Yes |
| POST | `/api/attendance/{id}/check_out/` | Record check-out | Yes |

### Dashboard Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/api/dashboard/stats/` | Get dashboard statistics | Yes |

## Setup Instructions

### Prerequisites

- Python 3.11+
- pip and virtualenv
- PostgreSQL 12+ (optional, SQLite used by default)
- Docker and Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
   ```bash
   cd staffManagement
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create .env file**
   ```bash
   cp .env.example .env
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Collect static files**
   ```bash
   python manage.py collectstatic --noinput
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

   Server will be available at `http://localhost:8000`

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Create superuser in container**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

3. **Access the application**
   - API: `http://localhost:8000`
   - Admin Panel: `http://localhost:8000/admin/`

4. **Stop services**
   ```bash
   docker-compose down
   ```

## User Roles and Permissions

The system supports three user roles:

### Admin
- Full access to all endpoints
- Can manage users, departments, staff, leaves, and attendance
- Can approve/reject leave requests
- Can view all statistics

### Manager
- Can view and manage their department's staff
- Can approve/reject leave requests
- Can view attendance records
- Can view department statistics

### Employee
- Can view their own profile
- Can submit leave requests
- Can check-in/check-out
- Can view their own attendance and leave records

## Authentication

The system uses JWT (JSON Web Tokens) for authentication.

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Using Access Token
```bash
curl -X GET http://localhost:8000/api/staff/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### Refresh Token
```bash
curl -X POST http://localhost:8000/api/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."}'
```

## Features

### User Management
- Custom user model with email-based authentication
- Role-based access control (Admin, Manager, Employee)
- User registration and password management
- User profile with department assignment

### Department Management
- Create and manage departments
- Organize staff by department
- Track department-wise staff count

### Staff Management
- Maintain comprehensive staff profiles
- Auto-generated employee IDs
- Track designation and salary
- Emergency contact information
- Staff status tracking

### Leave Management
- Multiple leave types (Sick, Casual, Earned, Unpaid)
- Leave request workflow (Pending, Approved, Rejected)
- Automatic calculation of leave duration
- Manager approval workflow

### Attendance Management
- Daily attendance tracking
- Check-in and check-out records
- Multiple attendance statuses (Present, Absent, Half Day, On Leave)
- Attendance duration calculation

### Dashboard
- Real-time statistics
- Staff overview
- Leave request summary
- Attendance overview

## Database Models

### User (Custom)
- email (unique, primary authentication)
- phone
- role (Admin, Manager, Employee)
- department (optional FK to Department)
- is_active
- date_joined

### Department
- name (unique)
- description
- created_at
- updated_at

### StaffProfile
- user (OneToOne)
- employee_id (auto-generated, unique)
- designation
- date_of_joining
- salary
- address
- emergency_contact
- is_active
- created_at
- updated_at

### LeaveRequest
- staff (FK to StaffProfile)
- leave_type (Sick, Casual, Earned, Unpaid)
- start_date
- end_date
- reason
- status (Pending, Approved, Rejected)
- reviewed_by (FK to User, nullable)
- reviewed_at (nullable)
- created_at
- updated_at

### Attendance
- staff (FK to StaffProfile)
- date
- check_in (time, nullable)
- check_out (time, nullable)
- status (Present, Absent, Half Day, On Leave)
- created_at
- updated_at

## Pagination

All list endpoints use page-number pagination with 10 items per page.

Query parameters:
- `page`: Page number (default: 1)

Example:
```bash
GET /api/staff/?page=2
```

## Filtering

Supported filters vary by endpoint:

### Staff Filtering
- `department`: Filter by department ID
- `is_active`: Filter by active status
- `designation`: Filter by designation

### Leave Request Filtering
- `status`: Filter by leave status
- `leave_type`: Filter by leave type
- `staff`: Filter by staff member
- `date_from`: Filter by start date (ISO format)
- `date_to`: Filter by end date (ISO format)

### Attendance Filtering
- `staff`: Filter by staff member
- `date`: Filter by specific date
- `status`: Filter by attendance status

Example:
```bash
GET /api/staff/?department=1&is_active=true
GET /api/leaves/?status=PENDING&leave_type=SICK
GET /api/attendance/?staff=1&date=2024-01-15
```

## Search

Staff endpoints support search by:
- email
- name
- employee_id

Example:
```bash
GET /api/staff/?search=EMP001
```

## Error Responses

All error responses follow standard HTTP status codes and JSON format:

```json
{
  "detail": "Error message",
  "code": "error_code"
}
```

Common status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Server Error

## Development Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Run tests
python manage.py test

# Run development server
python manage.py runserver

# Access Django shell
python manage.py shell

# Create sample data
python manage.py shell < scripts/create_sample_data.py
```

## Production Deployment

1. **Set environment variables securely**
   - `SECRET_KEY`: Generate a strong secret key
   - `DEBUG`: Set to False
   - `ALLOWED_HOSTS`: Configure allowed hosts
   - `DATABASE_URL`: Use PostgreSQL connection string

2. **Run migrations**
   ```bash
   python manage.py migrate
   ```

3. **Collect static files**
   ```bash
   python manage.py collectstatic --noinput
   ```

4. **Start gunicorn server**
   ```bash
   gunicorn staff_management.wsgi:application --bind 0.0.0.0:8000
   ```

## Troubleshooting

### Database Connection Issues
- Verify DATABASE_URL is correct
- For PostgreSQL, ensure pg_isready returns success
- Check database credentials

### Migration Errors
- Delete `__pycache__` directories
- Remove old migration files if needed
- Run `python manage.py migrate --fake-initial` if migrations are out of sync

### Static Files Not Loading
- Run `python manage.py collectstatic`
- Check STATIC_ROOT and STATIC_URL settings

### JWT Token Issues
- Ensure SECRET_KEY is set
- Verify token hasn't expired
- Check token format in Authorization header

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please create an issue in the repository.
