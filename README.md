# ERP/SIS Backend

FastAPI-based backend for Educational ERP/Student Information System.

## Features

- ✅ JWT Authentication (Access + Refresh Tokens)
- ✅ Role-Based Access Control (RBAC)
- ✅ PostgreSQL Database
- ✅ Alembic Migrations
- ✅ Clean Architecture

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create PostgreSQL database:**
   ```sql
   CREATE DATABASE erp_db;
   ```

3. **Configure environment:**
   - Update `.env` with your database credentials

4. **Run migrations:**
   ```bash
   alembic upgrade head
   ```

5. **Create first SuperAdmin:**
   ```bash
   python create_superadmin.py
   ```

6. **Start server:**
   ```bash
   uvicorn app.main:app --reload
   ```

7. **Access API docs:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Default SuperAdmin Credentials

- **Email:** superadmin@erp.com
- **Password:** SuperAdmin123

**⚠️ Change these credentials immediately in production!**

## Project Structure

```
erp_backend/
├── app/
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas (DTOs)
│   ├── services/        # Business logic
│   ├── routes/          # API endpoints
│   ├── middleware/      # Custom middleware
│   └── utils/           # Utilities & dependencies
├── alembic/             # Database migrations
└── requirements.txt
```
