# 🚀 ERP/SIS Backend Setup Guide

Complete step-by-step guide to get your ERP/SIS backend running.

---

## 📋 Prerequisites

- Python 3.10 or higher
- PostgreSQL 13 or higher
- pip (Python package manager)

---

## 🔧 Step-by-Step Setup

### **Step 1: Install Dependencies**

```bash
pip install -r requirements.txt
```

### **Step 2: Create PostgreSQL Database**

Open PostgreSQL and create a new database:

```sql
CREATE DATABASE erp_db;
```

Or use command line:

```bash
psql -U postgres
CREATE DATABASE erp_db;
\q
```

### **Step 3: Configure Environment Variables**

Edit the `.env` file and update your database credentials:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/erp_db
SECRET_KEY=your-super-secret-key-change-this-in-production-min-32-chars
```

⚠️ **IMPORTANT**: Change the `SECRET_KEY` to a secure random string!

Generate a secure key using Python:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### **Step 4: Run Database Migrations**

```bash
alembic upgrade head
```

This will:
- Create `users`, `roles`, and `user_roles` tables
- Insert default roles (SuperAdmin, Admin, Staff, Student, Parent)

### **Step 5: Create First SuperAdmin**

```bash
python create_superadmin.py
```

You should see:
```
✅ SuperAdmin created successfully!

==================================================
📧 Email:    superadmin@erp.com
🔑 Password: SuperAdmin123
==================================================

⚠️  IMPORTANT: Change this password immediately after first login!
```

### **Step 6: Start the Server**

```bash
uvicorn app.main:app --reload
```

Or specify host and port:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **Step 7: Test the API**

Open your browser and visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

---

## 🧪 Testing Authentication

### **1. Login**

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@erp.com",
    "password": "SuperAdmin123"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### **2. Get Current User Profile**

```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### **3. Register New User (SuperAdmin only)**

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@school.com",
    "password": "SecurePass123",
    "full_name": "School Admin",
    "phone": "+1234567890",
    "role_ids": [2],
    "institution_id": 1
  }'
```

---

## 📁 Project Structure

```
erp_backend/
├── app/
│   ├── models/              # SQLAlchemy models (User, Role)
│   ├── schemas/             # Pydantic DTOs (request/response)
│   ├── services/            # Business logic layer
│   ├── routes/              # API endpoints
│   ├── middleware/          # Custom middleware
│   ├── utils/               # Utilities (security, dependencies)
│   ├── config.py            # App configuration
│   ├── database.py          # Database connection
│   └── main.py              # FastAPI app entry point
├── alembic/
│   ├── versions/            # Migration files
│   └── env.py               # Alembic configuration
├── .env                     # Environment variables
├── alembic.ini              # Alembic config
├── requirements.txt         # Python dependencies
└── create_superadmin.py     # Helper script
```

---

## 🔐 Default Roles

The system comes with 5 predefined roles:

| Role | ID | Description |
|------|----|----|
| **SuperAdmin** | 1 | Full system access across all institutions |
| **Admin** | 2 | Institution administrator |
| **Staff** | 3 | Teaching and non-teaching staff |
| **Student** | 4 | Student with access to academic data |
| **Parent** | 5 | Parent/Guardian access |

---

## 🛡️ Security Features

✅ Password hashing with bcrypt
✅ JWT access tokens (30 min expiry)
✅ JWT refresh tokens (7 days expiry)
✅ Role-based access control (RBAC)
✅ Password strength validation
✅ Token type validation
✅ Input validation with Pydantic

---

## 🐛 Troubleshooting

### **Database Connection Error**

If you see `could not connect to server`:
1. Make sure PostgreSQL is running
2. Check your database credentials in `.env`
3. Verify the database exists: `psql -U postgres -l`

### **Module Not Found Error**

If you see `ModuleNotFoundError`:
1. Make sure you're in the project root directory
2. Activate your virtual environment (if using one)
3. Run `pip install -r requirements.txt` again

### **Alembic Migration Error**

If migrations fail:
1. Drop the database and recreate it
2. Run migrations again: `alembic upgrade head`

---

## 📚 Next Steps

After authentication is working, you can build:

1. **Institutions Module** - Multi-tenant support
2. **Academic Year Module** - Year/term management
3. **Classes & Sections** - Grade levels and divisions
4. **Students Module** - Student lifecycle (enquiry → admission → profile)
5. **Staff Module** - Employee management
6. **Exams Module** - Exam creation, scheduling, marks
7. **Reports Module** - Academic reports and analytics

---

## 💡 Tips

- Use the interactive API docs at `/docs` for testing
- All protected routes require `Authorization: Bearer <token>` header
- Tokens expire - use `/auth/refresh` to get new tokens
- Only SuperAdmin can register new users
- Change default credentials in production!

---

🎉 **You're all set! Happy coding!**
