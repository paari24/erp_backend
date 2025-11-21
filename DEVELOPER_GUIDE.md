# 🎓 ERP/SIS Backend - Developer Handoff Guide

**Last Updated:** January 2024
**Project Status:** 5 Core Modules Completed
**Next Developer:** Continue from Staff/Students module

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Tech Stack](#tech-stack)
3. [Architecture & Design Patterns](#architecture--design-patterns)
4. [Folder Structure](#folder-structure)
5. [Database Schema](#database-schema)
6. [Modules Completed](#modules-completed)
7. [Module Dependency Tree](#module-dependency-tree)
8. [Setup Instructions](#setup-instructions)
9. [Code Conventions](#code-conventions)
10. [API Authentication](#api-authentication)
11. [Testing Guidelines](#testing-guidelines)
12. [Next Steps](#next-steps)
13. [Important Notes](#important-notes)

---

## 🎯 Project Overview

### Purpose
Building a complete **Educational ERP/Student Information System (SIS)** backend using FastAPI. This system manages:
- Multi-tenant institutions (schools/colleges)
- Academic years and terms
- Classes, sections, and subjects
- Students (enquiry → admission → profile)
- Staff (teachers and admin)
- Exams and mark entry
- Timetables
- Reports

### Key Features
- **Multi-tenant architecture**: Each institution is isolated
- **Role-Based Access Control (RBAC)**: SuperAdmin, Admin, Staff, Student, Parent
- **JWT Authentication**: Access + refresh tokens
- **Clean Architecture**: Separation of concerns (routes → services → models)
- **Database migrations**: Alembic for version control
- **API Documentation**: Auto-generated Swagger UI

---

## 🛠️ Tech Stack

| Component | Technology | Version |
|-----------|------------|---------|
| **Framework** | FastAPI | >=0.115.0 |
| **Language** | Python | 3.13+ |
| **Database** | PostgreSQL | 13+ |
| **ORM** | SQLAlchemy | >=2.0.36 |
| **Migrations** | Alembic | >=1.14.0 |
| **Validation** | Pydantic | >=2.10.0 |
| **Authentication** | JWT (python-jose) | >=3.3.0 |
| **Password Hashing** | Bcrypt (passlib) | 3.2.2 |

**Important:** Using `bcrypt==3.2.2` specifically due to compatibility with `passlib==1.7.4`

---

## 🏗️ Architecture & Design Patterns

### Clean Architecture Layers

```
┌─────────────────────────────────────────┐
│          API Routes (FastAPI)           │  ← HTTP endpoints
├─────────────────────────────────────────┤
│      Schemas (Pydantic DTOs)            │  ← Request/Response validation
├─────────────────────────────────────────┤
│      Services (Business Logic)          │  ← Core logic & validations
├─────────────────────────────────────────┤
│      Models (SQLAlchemy ORM)            │  ← Database entities
├─────────────────────────────────────────┤
│         Database (PostgreSQL)           │  ← Data persistence
└─────────────────────────────────────────┘
```

### Design Principles

1. **Separation of Concerns**: Each layer has a single responsibility
2. **Dependency Injection**: FastAPI's `Depends()` for DB sessions and auth
3. **Service Layer Pattern**: All business logic in service classes
4. **Repository Pattern**: SQLAlchemy queries isolated in services
5. **DTO Pattern**: Pydantic schemas for API contracts

---

## 📁 Folder Structure

```
erp_backend/
├── alembic/                    # Database migrations
│   ├── versions/               # Migration files (001-006)
│   └── env.py                  # Alembic config (IMPORTANT: Import all models here)
│
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Settings from .env
│   ├── database.py             # SQLAlchemy setup
│   │
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── __init__.py         # Export all models
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── institution.py
│   │   ├── academic_year.py
│   │   ├── class_section.py
│   │   └── subject.py
│   │
│   ├── schemas/                # Pydantic DTOs
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── institution.py
│   │   ├── academic_year.py
│   │   ├── class_section.py
│   │   └── subject.py
│   │
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── institution_service.py
│   │   ├── academic_year_service.py
│   │   ├── class_section_service.py
│   │   └── subject_service.py
│   │
│   ├── routes/                 # API endpoints
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── institutions.py
│   │   ├── academic_years.py
│   │   ├── classes.py
│   │   └── subjects.py
│   │
│   ├── middleware/             # Custom middleware (currently empty)
│   │   └── __init__.py
│   │
│   └── utils/                  # Utilities
│       ├── __init__.py
│       ├── security.py         # JWT & password hashing
│       └── dependencies.py     # Auth dependencies & RBAC
│
├── .env                        # Environment variables (NOT in git)
├── .gitignore
├── alembic.ini                 # Alembic configuration
├── requirements.txt            # Python dependencies
├── create_superadmin.py        # Helper script
├── README.md                   # Basic project info
├── SETUP.md                    # Setup instructions
└── DEVELOPER_GUIDE.md          # This file
```

---

## 🗄️ Database Schema

### Entity Relationship Diagram

```
users ──┬──< user_roles >──┬── roles
        │                  │
        └─── institution_id ───> institutions
                                      │
                                      ├──> academic_years
                                      │         │
                                      │         └──> terms
                                      │
                                      └──> classes
                                            │
                                            ├──> sections
                                            │
                                            └──> class_subjects ──> subjects
                                                      │
                                                      └──> subject_teachers
```

### Table Overview

| Table | Purpose | Foreign Keys | Unique Constraints |
|-------|---------|--------------|-------------------|
| `users` | Authentication & user profiles | `institution_id` (nullable for SuperAdmin) | `email` |
| `roles` | RBAC roles | - | `name` |
| `user_roles` | Many-to-many user-role mapping | `user_id`, `role_id` | - |
| `institutions` | Schools/Colleges | - | `code` |
| `academic_years` | Year management (2024-2025) | `institution_id` | - |
| `terms` | Semesters/Terms | `academic_year_id` | - |
| `classes` | Grade/Standard (LKG-12) | `institution_id`, `academic_year_id` | `(institution_id, academic_year_id, name)` |
| `sections` | Class divisions (A/B/C) | `class_id` | `(class_id, name)` |
| `subjects` | Subject master | - | `name`, `code` |
| `class_subjects` | Subject-to-class mapping | `class_id`, `subject_id` | `(class_id, subject_id)` |
| `subject_teachers` | Teacher assignments | `class_id`, `subject_id` | - |

### Migration Files

| File | Description |
|------|-------------|
| `001_create_users_and_roles_tables.py` | Users, roles, user_roles |
| `002_create_institutions_table.py` | Institutions |
| `003_change_institution_type_to_string.py` | Fix enum issue |
| `004_create_academic_years_and_terms_tables.py` | Academic years, terms |
| `005_create_classes_and_sections_tables.py` | Classes, sections |
| `006_create_subjects_tables.py` | Subjects, class_subjects, subject_teachers |

**Current Migration Version:** 006

---

## ✅ Modules Completed

### 1. Authentication Module ✅
**Files:**
- `models/user.py`, `models/role.py`
- `schemas/auth.py`, `schemas/user.py`
- `services/auth_service.py`
- `routes/auth.py`
- `utils/security.py`, `utils/dependencies.py`

**Features:**
- JWT access tokens (30 min)
- JWT refresh tokens (7 days)
- Password hashing (bcrypt)
- Role-based access control (5 roles)
- Token validation middleware

**Endpoints:**
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/register` (SuperAdmin only)
- `POST /api/v1/auth/refresh`
- `GET /api/v1/auth/me`

**RBAC Roles:**
1. **SuperAdmin** - Full system access, multi-institution
2. **Admin** - Institution administrator
3. **Staff** - Teachers and non-teaching staff
4. **Student** - Student access
5. **Parent** - Parent/guardian access

---

### 2. Institutions Module ✅
**Files:**
- `models/institution.py`
- `schemas/institution.py`
- `services/institution_service.py`
- `routes/institutions.py`

**Features:**
- Multi-tenant support
- Institution CRUD
- Search and filtering
- Soft delete (is_active flag)

**Endpoints:**
- `POST /api/v1/institutions`
- `GET /api/v1/institutions`
- `GET /api/v1/institutions/{id}`
- `PUT /api/v1/institutions/{id}`
- `DELETE /api/v1/institutions/{id}`

**Important Rule:** Only one active academic year per institution

---

### 3. Academic Year Module ✅
**Files:**
- `models/academic_year.py`
- `schemas/academic_year.py`
- `services/academic_year_service.py`
- `routes/academic_years.py`

**Features:**
- Academic year management
- Term/semester support
- Active year enforcement (one per institution)
- Date validation (end_date > start_date)

**Endpoints:**
- `POST /api/v1/academic-years`
- `GET /api/v1/academic-years`
- `GET /api/v1/academic-years/active/{institution_id}`
- `POST /api/v1/academic-years/{id}/terms`
- `GET /api/v1/academic-years/{id}/terms`

**Important Rule:** Only one active academic year per institution

---

### 4. Classes & Sections Module ✅
**Files:**
- `models/class_section.py`
- `schemas/class_section.py`
- `services/class_section_service.py`
- `routes/classes.py`

**Features:**
- Class/grade management (LKG, UKG, Grade 1-12)
- Section divisions (A, B, C)
- Order management (for sorting)
- Capacity limits per section

**Endpoints:**
- `POST /api/v1/classes`
- `GET /api/v1/classes`
- `POST /api/v1/classes/{id}/sections`
- `GET /api/v1/classes/{id}/sections`

**Important Rules:**
- Class name unique per institution per academic year
- Section name unique per class
- Cascade delete: class → sections

---

### 5. Subjects Module ✅
**Files:**
- `models/subject.py`
- `schemas/subject.py`
- `services/subject_service.py`
- `routes/subjects.py`

**Features:**
- Subject master (Math, Science, English, etc.)
- Class-subject mapping
- Subject-teacher assignment
- Optional/elective subjects

**Endpoints:**
- `POST /api/v1/subjects`
- `GET /api/v1/subjects`
- `POST /api/v1/subjects/class-subjects`
- `GET /api/v1/subjects/class-subjects?class_id=`
- `POST /api/v1/subjects/subject-teachers`
- `GET /api/v1/subjects/subject-teachers?class_id=&subject_id=`

**Important Rules:**
- Subject name and code must be unique
- Subject must be mapped to class before teacher assignment
- Cascade delete: subject → class_subjects → subject_teachers

---

## 🔗 Module Dependency Tree

Understanding module dependencies is crucial for building in the correct order:

```
1. Authentication (Base - no dependencies)
   └── Provides: JWT auth, RBAC, user management

2. Institutions (Depends: Auth)
   └── Provides: Multi-tenant foundation

3. Academic Year (Depends: Institutions)
   └── Provides: Year and term management

4. Classes & Sections (Depends: Institutions + Academic Year)
   └── Provides: Grade/class structure

5. Subjects (Depends: Classes)
   └── Provides: Curriculum management

6. Staff (NEXT - Depends: Institutions)
   └── Will provide: Teacher profiles
   └── Will link to: sections.class_teacher_id, subject_teachers.teacher_id

7. Students (Depends: Institutions + Academic Year + Classes)
   └── Will provide: Student enrollment
   └── Will link to: institution, academic_year, class, section

8. Timetable (Depends: Classes + Subjects + Staff)
   └── Will provide: Schedule management

9. Exams (Depends: Academic Year + Classes + Subjects)
   └── Will provide: Exam scheduling and marks
```

**Important:** Always build modules in dependency order!

---

## 🚀 Setup Instructions

### Prerequisites
```bash
# Required
Python 3.13+
PostgreSQL 13+
pip
```

### Initial Setup

1. **Clone Repository**
```bash
git clone https://github.com/paari24/erp_backend.git
cd erp_backend
```

2. **Create Virtual Environment**
```bash
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure Database**
```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE erp_db;
\q
```

5. **Configure Environment**
```bash
# Edit .env file
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/erp_db
SECRET_KEY=your-secret-key-min-32-chars
```

**Important:** Generate a secure SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

6. **Run Migrations**
```bash
alembic upgrade head
```

7. **Create SuperAdmin**
```bash
python create_superadmin.py
```

**Default Credentials:**
- Email: `superadmin@erp.com`
- Password: `SuperAdmin123`

8. **Start Server**
```bash
uvicorn app.main:app --reload
```

9. **Access API Docs**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 📝 Code Conventions

### File Naming
- **Models:** `snake_case.py` (e.g., `academic_year.py`)
- **Classes:** `PascalCase` (e.g., `AcademicYear`)
- **Functions:** `snake_case` (e.g., `create_academic_year`)
- **Routes:** Plural nouns (e.g., `/academic-years`, `/classes`)

### Model Conventions

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from app.database import Base

class ExampleModel(Base):
    """
    Docstring explaining the model's purpose.
    """
    __tablename__ = "example_models"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)

    # Foreign keys with cascade
    parent_id = Column(Integer, ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)

    # Regular fields
    name = Column(String(100), nullable=False)

    # Timestamps (always include these)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    parent = relationship("Parent", backref="examples")
```

### Schema Conventions

```python
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional

class ExampleCreateRequest(BaseModel):
    """Schema for creating a new example"""
    name: str = Field(..., min_length=1, max_length=100)

    @validator('name')
    def validate_name(cls, v):
        """Trim and validate"""
        return v.strip()

class ExampleResponse(BaseModel):
    """Schema for example response"""
    id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True
```

### Service Conventions

```python
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

class ExampleService:
    """Business logic for example operations"""

    @staticmethod
    def create_example(db: Session, request: ExampleCreateRequest) -> Example:
        """
        Create a new example.
        Validates...
        """
        # 1. Validation
        # 2. Business logic
        # 3. Database operations
        # 4. Return result
```

### Route Conventions

```python
from fastapi import APIRouter, Depends, status
from app.utils.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/examples", tags=["Examples"])

@router.post("", response_model=ExampleResponse, status_code=status.HTTP_201_CREATED)
def create_example(
    request: ExampleCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new example (Admin only).
    """
    return ExampleService.create_example(db, request)
```

---

## 🔐 API Authentication

### Getting Access Token

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "superadmin@erp.com",
  "password": "SuperAdmin123"
}
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Using Token in Swagger UI

1. Click **"Authorize"** button (top right)
2. Enter: `Bearer <your_access_token>`
3. Click **"Authorize"**
4. Click **"Close"**

### Using Token in Code/Postman

```http
GET /api/v1/some-endpoint
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Token Expiry
- **Access Token:** 30 minutes
- **Refresh Token:** 7 days

Use `/api/v1/auth/refresh` to get new tokens.

---

## 🧪 Testing Guidelines

### Manual Testing with Swagger
1. Always test with different roles (SuperAdmin, Admin, Staff)
2. Test edge cases (duplicate names, invalid dates, etc.)
3. Test cascade deletes
4. Test pagination limits

### API Testing Flow Example

```
1. Login as SuperAdmin → Get token
2. Create Institution → institution_id=1
3. Create Academic Year for institution_id=1 → year_id=1
4. Create Class for year_id=1 → class_id=1
5. Create Sections for class_id=1
6. Create Subjects
7. Map Subjects to class_id=1
8. (Later) Add Students to class_id=1, section_id=1
```

---

## 🎯 Next Steps - Recommended Build Order

### Immediate Next Modules

#### Option 1: Staff Module (Recommended)
**Priority:** High
**Reason:** Needed to populate `teacher_id` in sections and subject_teachers

**Tables to Create:**
- `staff` (id, institution_id, user_id, employee_code, designation, joining_date, etc.)
- `staff_qualifications` (optional)
- `staff_documents` (optional)

**Once complete:**
- Update `sections.class_teacher_id` to FK → `staff.id`
- Update `subject_teachers.teacher_id` to FK → `staff.id`

---

#### Option 2: Students Module
**Priority:** High
**Reason:** Core functionality

**Tables to Create:**
- `student_enquiries` (lead management)
- `students` (main student profile)
- `student_guardians` (parent/guardian info)
- `student_documents` (certificates, photos)

**Important Fields:**
- `institution_id`, `academic_year_id`, `class_id`, `section_id`
- `admission_number` (unique per institution)
- `roll_number` (unique per class+section)

---

### Future Modules (In Order)

1. **Attendance** (Student daily attendance)
2. **Timetable** (Class schedules using subjects+teachers+time slots)
3. **Exams** (Exam scheduling, mark entry, report cards)
4. **Fee Management** (Fee structure, payments, receipts)
5. **Library** (Book management, issue/return)
6. **Transport** (Bus routes, stops, student mapping)
7. **Reports & Analytics** (Dashboard, charts, exports)

---

## ⚠️ Important Notes

### Database Constraints

1. **Always use CASCADE delete** for foreign keys
   ```python
   ForeignKey("parent.id", ondelete="CASCADE")
   ```

2. **Add UNIQUE constraints** where needed
   ```python
   __table_args__ = (
       UniqueConstraint('field1', 'field2', name='uq_name'),
   )
   ```

3. **Always add indexes** to foreign keys and frequently queried fields

---

### Alembic Migration Workflow

**When adding a new model:**

1. Create the model in `app/models/`
2. Export it in `app/models/__init__.py`
3. **Import it in `alembic/env.py`** (CRITICAL!)
4. Create migration:
   ```bash
   alembic revision --autogenerate -m "description"
   ```
5. Review generated migration file
6. Run migration:
   ```bash
   alembic upgrade head
   ```

**Common Migration Issues:**

- **Enum errors:** Use `String` instead of `Enum` in models
- **Percent signs in URLs:** Escape with `%%` in `alembic/env.py`
- **Missing imports:** Always check `alembic/env.py` imports all models

---

### Common Pitfalls

1. **Forgetting to import models in alembic/env.py**
   - Symptom: Migration doesn't detect model changes
   - Fix: Add import to `alembic/env.py`

2. **Not reading files before editing**
   - Symptom: Edit tool fails
   - Fix: Always use Read tool first

3. **Incorrect foreign key references**
   - Symptom: Migration fails
   - Fix: Verify table names match `__tablename__`

4. **Password encoding in URLs**
   - Symptom: Database connection fails
   - Fix: URL-encode special characters (`@` → `%40`)

5. **bcrypt version mismatch**
   - Symptom: Password hashing fails
   - Fix: Use `bcrypt==3.2.2` specifically

---

### Environment Variables

**Required in .env:**
```env
# Database (URL-encode password special chars)
DATABASE_URL=postgresql://user:pass@localhost:5432/erp_db

# JWT (use secrets.token_urlsafe(32))
SECRET_KEY=your-secret-key-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# App
APP_NAME=ERP/SIS Backend
DEBUG=True
```

---

### Git Workflow

**Excluded from Git** (in .gitignore):
- `venv/`
- `.env`
- `__pycache__/`
- `*.pyc`

**Included in Git:**
- All `.py` files
- `requirements.txt`
- `alembic/versions/*.py`
- Documentation (`.md` files)

---

## 📚 Additional Resources

### Code References
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **SQLAlchemy Docs:** https://docs.sqlalchemy.org/
- **Alembic Tutorial:** https://alembic.sqlalchemy.org/en/latest/tutorial.html
- **Pydantic Docs:** https://docs.pydantic.dev/

### Project-Specific
- **Setup Guide:** See `SETUP.md`
- **API Documentation:** http://localhost:8000/docs (when running)
- **Database Diagrams:** Use tools like DBeaver or pgAdmin

---

## 🤝 Contributing

### When Adding New Modules

1. **Follow the pattern:**
   - Create model in `models/`
   - Create schemas in `schemas/`
   - Create service in `services/`
   - Create routes in `routes/`
   - Create migration
   - Update `main.py` and `alembic/env.py`

2. **Document your changes:**
   - Update this guide
   - Add API examples
   - Update dependency tree if needed

3. **Test thoroughly:**
   - Test all CRUD operations
   - Test with different roles
   - Test cascade deletes
   - Test edge cases

---

## 📞 Contact & Handoff

### Current State Summary
- **Modules:** 5/15 complete (33%)
- **Database:** 006 migrations applied
- **API Endpoints:** ~35 endpoints working
- **Authentication:** Fully functional
- **Multi-tenant:** Fully functional

### Recommended Next Actions

1. **Immediate:** Build Staff module (link to sections and subjects)
2. **Then:** Build Students module (core enrollment)
3. **Then:** Build Attendance module
4. **Later:** Exams, Timetable, Fee Management

### Questions?

If you need clarification on any part of this codebase:
1. Check Swagger UI docs: http://localhost:8000/docs
2. Read the model docstrings
3. Look at existing modules as examples
4. Refer to `SETUP.md` for setup issues

---

**Good luck with the project! 🚀**

*Last updated: January 2024*
