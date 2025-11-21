# ERP/SIS — Pending Modules: Full JSON Prompts + Step-by-Step Flows

**Project context (short):** FastAPI + PostgreSQL + Alembic + SQLAlchemy backend; Next.js + Tailwind + Axios frontend; JWT Auth + RBAC. Completed modules: Authentication, Institutions, Academic Year, Classes & Sections, Subjects.

---

## Overview
This document contains *ready-to-use JSON prompts* for each pending module (Staff, Students, Timetable, Exams) plus a step-by-step flow for implementing each module across backend, frontend, migrations, testing, and handoff. Use these JSON prompts directly in your workflow to generate code, tasks, or automation.

---

# 1. STAFF MODULE

```json
{
  "module": "Staff",
  "description": "Manage teacher and administrative staff profiles, roles, qualifications, departments, and employment details. Enables assigning class teachers and subject teachers.",
  "backend": {
    "tech": ["FastAPI","PostgreSQL","Alembic","SQLAlchemy"],
    "tables": {
      "staff": {
        "id": "UUID (PK)",
        "institution_id": "UUID (FK → institutions.id)",
        "first_name": "String",
        "last_name": "String",
        "display_name": "String (optional)",
        "email": "String (unique)",
        "phone": "String",
        "role": "String (Teacher, Admin, Counsellor, etc.)",
        "designation": "String",
        "department": "String",
        "employee_id": "String (unique, optional)",
        "date_of_joining": "Date",
        "date_of_leaving": "Date (optional)",
        "is_active": "Boolean",
        "qualifications": "JSONB (optional)",
        "address": "JSONB (optional)",
        "created_at": "Timestamp",
        "updated_at": "Timestamp"
      },
      "staff_roles": {
        "id": "UUID (PK)",
        "staff_id": "UUID (FK → staff.id)",
        "role_name": "String",
        "permissions": "JSONB (optional)"
      }
    },
    "endpoints": {
      "staff": [
        "POST /staff",
        "GET /staff",
        "GET /staff/{id}",
        "PUT /staff/{id}",
        "DELETE /staff/{id}",
        "GET /staff?institution_id=&role=&is_active="
      ],
      "staff_roles": [
        "POST /staff/{staff_id}/roles",
        "GET /staff/{staff_id}/roles",
        "DELETE /staff_roles/{id}"
      ]
    },
    "rules": [
      "email must be unique",
      "employee_id if provided must be unique",
      "RBAC: only admin can create/update/delete staff; appropriate roles can view",
      "Soft-delete (is_active=false) recommended instead of hard delete"
    ]
  },
  "frontend": {
    "tech": ["Next.js","Tailwind","Axios"],
    "screens": {
      "staff_list": "Table: Name, Role, Department, Employee ID, Active, Actions",
      "staff_create": "Form: personal details, employment details, qualifications, address",
      "staff_profile": "Full profile view + edit + roles management",
      "assignments": "Quick-assign UI to set teacher_id in sections and subject_teachers"
    }
  },
  "team_allocation": {
    "Paari": "Backend models, services, migrations",
    "Vignesh": "Frontend pages, assign widgets",
    "Senthil": "Test cases, data migration checks"
  },
  "next_step_options": ["Generate Alembic migrations","Start Staff Backend","Start Staff UI","Populate sample staff data"]
}
```

### Implementation Step-by-step Flow — Staff
1. **DB design & migrations**: Create `staff` and `staff_roles` tables. Add indexes for `institution_id`, `email`, `employee_id`.
2. **Models & schemas**: SQLAlchemy models + Pydantic schemas (create, update, response).
3. **Services & CRUD**: Service layer for create/read/update/soft-delete.
4. **Routers**: FastAPI routers with RBAC dependencies (admin-only for CUD).
5. **Alembic migration**: Generate and validate migration script.
6. **Frontend list & create**: Implement staff list page, create/edit forms, profile page.
7. **Assignments**: Add ability in section edit and subject-teacher assignment to search & select staff.
8. **Testing**: Unit tests for services, integration tests for endpoints.
9. **Data import**: Optional CSV import endpoint for onboarding staff.
10. **Handoff**: Document API and mock data for QA.

---

# 2. STUDENTS MODULE

```json
{
  "module": "Students",
  "description": "Manage student lifecycle: Enquiry → Admission → Active Student Profile → Transfer/Alumni. Handles parent/guardian details, documents, medical info, and class/section assignment.",
  "backend": {
    "tech": ["FastAPI","PostgreSQL","Alembic","SQLAlchemy"],
    "tables": {
      "student_enquiries": {
        "id": "UUID (PK)",
        "institution_id": "UUID (FK)",
        "name": "String",
        "contact_phone": "String",
        "contact_email": "String (optional)",
        "interested_class": "UUID (class_id optional)",
        "source": "String (walk-in, website, referral)",
        "notes": "Text",
        "status": "String (new, contacted, closed)",
        "created_at": "Timestamp",
        "updated_at": "Timestamp"
      },
      "students": {
        "id": "UUID (PK)",
        "institution_id": "UUID (FK)",
        "academic_year_id": "UUID (FK)",
        "admission_no": "String (unique per institution and year)",
        "first_name": "String",
        "last_name": "String (optional)",
        "date_of_birth": "Date",
        "gender": "String",
        "class_id": "UUID (FK)",
        "section_id": "UUID (FK)",
        "parent_guardians": "JSONB (array of objects with name, relation, phone, email)",
        "address": "JSONB",
        "documents": "JSONB (file references)",
        "medical_info": "JSONB",
        "admission_date": "Date",
        "is_active": "Boolean",
        "created_at": "Timestamp",
        "updated_at": "Timestamp"
      },
      "student_status_history": {
        "id": "UUID (PK)",
        "student_id": "UUID (FK)",
        "status": "String (enrolled, promoted, transferred, alumni)",
        "notes": "Text",
        "effective_date": "Date"
      }
    },
    "endpoints": {
      "enquiries": [
        "POST /enquiries",
        "GET /enquiries",
        "PUT /enquiries/{id}"
      ],
      "students": [
        "POST /students",
        "GET /students",
        "GET /students/{id}",
        "PUT /students/{id}",
        "DELETE /students/{id}",
        "GET /students?institution_id=&class_id=&section_id=&academic_year_id="
      ],
      "status_history": [
        "GET /students/{id}/status-history",
        "POST /students/{id}/status-history"
      ]
    },
    "rules": [
      "admission_no must be unique within institution + academic_year",
      "class_id and section_id must belong to the same institution + academic year",
      "RBAC: staff with admission role or admin can create admissions",
      "Validation for parent contact details and essential documents"
    ]
  },
  "frontend": {
    "tech": ["Next.js","Tailwind","Axios"],
    "screens": {
      "enquiry_list": "Table of enquiries with quick convert-to-admission action",
      "student_create": "Admission form mapping enquiry -> student with document upload",
      "student_list": "List with filters: institution, academic year, class, section, active",
      "student_profile": "Full profile with timeline, documents, status history, fees link"
    }
  },
  "team_allocation": {
    "Paari": "Backend models, services, admission rules",
    "Vignesh": "Admission UI + profile pages",
    "Senthil": "End-to-end tests, data validation"
  },
  "next_step_options": ["Start Students Backend","Start Students UI","CSV import for students","Integrate with Fees module (future)"]
}
```

### Implementation Step-by-step Flow — Students
1. **DB design & constraints**: Create `student_enquiries`, `students`, `student_status_history`. Add unique constraint for `admission_no (institution_id, academic_year_id)`.
2. **Models & schemas**: SQLAlchemy models and Pydantic schemas; careful nested schemas for parent_guardians and documents.
3. **Admission flow service**: Create a service that converts an enquiry into a student record (atomic transaction): generates admission_no, assigns default status, optional document upload handling.
4. **Routers & RBAC**: Admission endpoints protected; staff with admission permission can create.
5. **File storage integration**: Decide on S3/FTP/local storage for documents; store references in JSONB.
6. **Frontend forms**: Enquiry list with actions; admission form with validation and uploads; profile page.
7. **Search & filters**: Implement server-side filtering with pagination.
8. **Testing**: Unit tests for admission service and endpoints, integration tests for file uploads.
9. **Data migration**: If importing legacy student data, create a mapping & script.
10. **Handoff**: Provide sample CSV, API docs, and test accounts.

---

# 3. TIMETABLE MODULE

```json
{
  "module": "Timetable",
  "description": "Manage class schedules: periods, weekday slots, subject allocations, teachers, rooms (optional), and time slots. Supports per-class/per-section timetables and copy/clone functionality.",
  "backend": {
    "tech": ["FastAPI","PostgreSQL","Alembic","SQLAlchemy"],
    "tables": {
      "time_slots": {
        "id": "UUID (PK)",
        "institution_id": "UUID (FK)",
        "name": "String (e.g. '08:30-09:15')",
        "start_time": "Time",
        "end_time": "Time",
        "order_no": "Integer"
      },
      "timetables": {
        "id": "UUID (PK)",
        "institution_id": "UUID (FK)",
        "academic_year_id": "UUID (FK)",
        "class_id": "UUID (FK)",
        "section_id": "UUID (FK optional)",
        "name": "String (e.g. 'Grade 5 - A - Term1')",
        "created_by": "UUID (user id)",
        "created_at": "Timestamp",
        "updated_at": "Timestamp"
      },
      "timetable_entries": {
        "id": "UUID (PK)",
        "timetable_id": "UUID (FK → timetables.id)",
        "day_of_week": "Integer (0=Sunday..6=Saturday)",
        "time_slot_id": "UUID (FK → time_slots.id)",
        "subject_id": "UUID (FK → subjects.id)",
        "teacher_id": "UUID (FK → staff.id)",
        "room": "String (optional)",
        "notes": "Text"
      }
    },
    "endpoints": {
      "time_slots": ["POST /time-slots","GET /time-slots"],
      "timetables": ["POST /timetables","GET /timetables?class_id=&section_id=","GET /timetables/{id}","PUT /timetables/{id}","DELETE /timetables/{id}"],
      "timetable_entries": ["POST /timetables/{id}/entries","GET /timetables/{id}/entries","PUT /timetable-entries/{id}","DELETE /timetable-entries/{id}"]
    },
    "rules": [
      "A teacher cannot be double-booked for the same time_slot + day across timetables (validation check)",
      "time_slot start_time < end_time",
      "class_id and section_id must reference existing class/section for the academic year",
      "RBAC: timetable creation/edit by admin or timetable-manager role"
    ]
  },
  "frontend": {
    "tech": ["Next.js","Tailwind","Axios"],
    "screens": {
      "time_slot_list": "Manage time slots (create/edit/order)",
      "timetable_builder": "Drag-and-drop or grid UI to place subjects + teachers into time slots per weekday",
      "timetable_view": "Read-only weekly view for students/teachers",
      "conflict_report": "Show conflicts (double bookings) with quick-resolve actions"
    }
  },
  "team_allocation": {
    "Paari": "Backend models, constraint checks",
    "Vignesh": "Timetable UI builder",
    "Senthil": "Conflict resolution tests"
  },
  "next_step_options": ["Start Timetable Backend","Start Timetable UI","Integrate with Notifications for substitutions"]
}
```

### Implementation Step-by-step Flow — Timetable
1. **DB & timeslots**: Create `time_slots`, `timetables`, `timetable_entries`. Add indexes for fast lookups.
2. **Conflict validation**: Implement service to check double-booking across timetables and within timetable when saving entries.
3. **Models & schemas**: Pydantic models for bulk timetable entries and import/export.
4. **Routers**: CRUD and bulk endpoints for entries; endpoints to fetch teacher-specific or student-specific timetable.
5. **Frontend UI**: Build timetable grid (weekday × time_slots) with add/edit entry modal. Consider drag-and-drop library or simpler slot picker.
6. **Copy & clone**: Feature to copy timetable from another section or academic year and adapt teacher availability.
7. **Notifications**: Optional — push changes to teachers/students via notifications.
8. **Testing**: Unit tests for conflict detection, integration tests for timetable CRUD.
9. **Data import**: CSV or spreadsheet importer for legacy timetables.
10. **Handoff**: Documentation of constraints and example timetables.

---

# 4. EXAMS MODULE

```json
{
  "module": "Exams",
  "description": "Exam creation, scheduling, marks entry, grading, report card generation, and export. Supports term-level and subject-level configurations.",
  "backend": {
    "tech": ["FastAPI","PostgreSQL","Alembic","SQLAlchemy"],
    "tables": {
      "exams": {
        "id": "UUID (PK)",
        "institution_id": "UUID (FK)",
        "academic_year_id": "UUID (FK)",
        "term_id": "UUID (FK optional)",
        "name": "String (e.g. 'Term 1 - Midterm')",
        "start_date": "Date",
        "end_date": "Date",
        "notes": "Text",
        "is_published": "Boolean",
        "created_at": "Timestamp",
        "updated_at": "Timestamp"
      },
      "exam_subjects": {
        "id": "UUID (PK)",
        "exam_id": "UUID (FK → exams.id)",
        "class_id": "UUID (FK)",
        "subject_id": "UUID (FK)",
        "max_marks": "Integer",
        "passing_marks": "Integer",
        "exam_date": "Date",
        "start_time": "Time",
        "end_time": "Time",
        "room": "String (optional)"
      },
      "exam_marks": {
        "id": "UUID (PK)",
        "exam_id": "UUID (FK)",
        "exam_subject_id": "UUID (FK)",
        "student_id": "UUID (FK)",
        "marks_obtained": "Numeric",
        "remarks": "Text",
        "entered_by": "UUID (user id)",
        "entered_at": "Timestamp",
        "is_finalized": "Boolean"
      }
    },
    "endpoints": {
      "exams": ["POST /exams","GET /exams","GET /exams/{id}","PUT /exams/{id}","DELETE /exams/{id}"],
      "exam_subjects": ["POST /exams/{exam_id}/subjects","GET /exams/{exam_id}/subjects","PUT /exam-subjects/{id}","DELETE /exam-subjects/{id}"],
      "exam_marks": ["POST /exams/{exam_id}/marks/bulk","GET /exams/{exam_id}/marks?class_id=&subject_id=","PUT /exam-marks/{id}","POST /exams/{exam_id}/marks/finalize"]
    },
    "rules": [
      "exam_date must be within exam start_date and end_date range",
      "max_marks > 0",
      "RBAC: exam creation by exam-manager or admin; marks entry by assigned teachers or exam staff",
      "Finalization step locks marks for editing"
    ]
  },
  "frontend": {
    "tech": ["Next.js","Tailwind","Axios"],
    "screens": {
      "exam_list": "Create & list exams, publish/unpublish",
      "exam_subjects_setup": "Assign subjects, dates, marks to an exam",
      "marks_entry": "Bulk mark entry UI with spreadsheet-like interface and validation",
      "results_report": "Generate class-level and student-level reports, export PDF/Excel"
    }
  },
  "team_allocation": {
    "Paari": "Backend exam engine, validations",
    "Vignesh": "Marks entry UI, reports",
    "Senthil": "Finalization tests and sample reports"
  },
  "next_step_options": ["Start Exams Backend","Start Marks Entry UI","Integrate with Timetable and Notifications"]
}
```

### Implementation Step-by-step Flow — Exams
1. **DB design**: Create `exams`, `exam_subjects`, `exam_marks` tables with necessary constraints and indexes.
2. **Models & schemas**: Pydantic schemas for bulk marks operations and report filters.
3. **Exam lifecycle services**: Create service methods for exam creation, subject assignment, marks bulk-entry, and finalization.
4. **Routers & RBAC**: Protect routes so only permitted roles can create exams, enter marks, finalize.
5. **Marks entry UI**: Implement spreadsheet-like interface with inline validation and autosave drafts.
6. **Finalization & audit**: log who finalized marks and when; provide rollback or admin-unlock feature.
7. **Reports**: Generate student report cards and class summaries; support PDF/Excel export.
8. **Integration**: Cross-check exam schedules with Timetable to avoid clashes; notify teachers and students.
9. **Testing**: Unit tests for calculations (percentages, grades), integration tests for bulk marks.
10. **Handoff**: Provide sample exam templates and exportable CSV headers.

---

## Cross-module Integration Notes
- **RBAC**: Ensure roles (admin, exam-manager, timetable-manager, admission-officer, teacher) are defined and enforced across modules.
- **Audit logs**: Add an `audit_logs` table and use it for critical actions: admission created, marks finalized, timetable changed.
- **Search & Pagination**: Use consistent query params across endpoints: `page`, `page_size`, `q`, and filters (institution_id, academic_year_id, class_id, section_id).
- **Reference integrity**: Use foreign keys but design soft-delete strategies and cascading behaviours carefully (e.g., don't cascade delete students when classes deleted).
- **Sample data**: Maintain a `seed` script to populate institutions, academic years, classes, sections, sample subjects, and a small staff and student set for QA.

---

## Recommended Implementation Timeline (example for 3-person team working 2 hours/day each)
- Staff module: 3–4 working days
- Students module: 5–8 working days
- Timetable module: 6–9 working days
- Exams module: 6–10 working days

Adjust estimates per complexity, UI polish, and integration needs.

---

## Appendices
- **API conventions**: Use snake_case for DB columns, kebab-case for URLs, consistent error responses (HTTP 400 with `{"detail":"message"}`), and pagination metadata in responses.
- **Migration strategy**: Use Alembic revision per module and run in staging before prod.
- **Testing checklist**: Unit tests, schema validation, RBAC checks, integration tests for cross-module flows.

---

*End of document.*

