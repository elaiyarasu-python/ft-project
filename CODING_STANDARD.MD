# CODING_STANDARD.md

# SNF Tracking API Coding Standards

## Purpose

This document defines coding standards for the SNF Tracking API project.

Goals:

* Maintain clean and consistent code.
* Improve readability and maintainability.
* Simplify onboarding for new developers.
* Reduce bugs and code duplication.
* Follow a predictable project structure.

---

# Technology Stack

* FastAPI
* SQLAlchemy 2.x
* PostgreSQL
* Redis
* Alembic
* JWT Authentication
* Google Authentication
* Pytest

---

# Project Structure

Every module should follow the same structure.

```text
app/
└── api/
    └── users/
        ├── router.py
        ├── controller.py
        ├── service.py
        ├── repository.py
        ├── schema.py
        ├── models.py
        └── exceptions.py
```

---

# Architecture

```text
Router
 ↓
Controller
 ↓
Service
 ↓
Repository
 ↓
Database
```

## Router

Responsibilities:

* Register routes
* Define HTTP methods
* Define route metadata

Do Not:

* Write business logic
* Write database queries

---

## Controller

Responsibilities:

* Receive requests
* Validate dependencies
* Call service methods
* Return responses

Do Not:

* Write business logic
* Write database queries

---

## Service

Responsibilities:

* Business logic
* Validation
* Application workflows

---

## Repository

Responsibilities:

* Database operations
* Query handling
* Data retrieval

---

# Naming Conventions

## Module Names

Use snake_case:

```text
users
patient_notes
facility_master
```

## Classes

Use PascalCase:

```python
UserService
UserRepository
UserCreateSchema
```

## Functions

Use snake_case:

```python
create_user()
update_user()
get_user_by_id()
```

---

# API Standards

Base URL:

```text
/api/v1
```

Examples:

```text
/api/v1/auth/login
/api/v1/users
/api/v1/facilities
```

---

# Response Standards

## Success Response

```json
{
  "status": true,
  "message": "User created successfully",
  "result": {}
}
```

## List Response

```json
{
  "status": true,
  "message": "Records fetched successfully",
  "result": {
    "total_count": 100,
    "total_pages": 10,
    "page": 1,
    "limit": 10,
    "data": []
  }
}
```

## Error Response

```json
{
  "status": false,
  "message": "Validation Error",
  "error": {}
}
```

---

# Database Standards

## Primary Key

Use Integer IDs.

```python
id = Column(Integer, primary_key=True)
```

## Common Fields

Recommended for all tables:

```python
created_at
updated_at
created_by
updated_by
is_active
is_deleted
```

---

# Soft Delete

Use:

```python
is_deleted = True
```

Avoid hard deletes unless absolutely necessary.

---

# Pydantic Standards

Use Pydantic V2.

Every schema should contain:

```python
from pydantic import ConfigDict

model_config = ConfigDict(
    extra="forbid"
)
```

---

# Type Hints

Type hints are mandatory.

Example:

```python
def get_user(
    user_id: int
) -> User:
    pass
```

---

# Authentication

Supported Authentication:

* JWT
* Google Authentication

Authentication and Authorization should remain separate.

---

# Authorization

Use Role and Permission based access.

Examples:

```text
User.View
User.Create
User.Update
User.Delete

Facility.View
Facility.Create
Facility.Update
Facility.Delete
```

---

# Logging Standards

Use:

```python
logger.info()
logger.warning()
logger.error()
```

Avoid:

```python
print()
```

inside application code.

---

# Exception Handling

Avoid:

```python
except Exception:
    pass
```

Always raise meaningful exceptions.

Example:

```python
raise ValueError("User not found")
```

or custom project exceptions.

---

# SQLAlchemy Standards

* Use SQLAlchemy ORM.
* Keep queries inside repository layer.
* Avoid database access in routers and controllers.
* Use Alembic for schema changes.

---

# Alembic Standards

Create Migration:

```bash
alembic revision --autogenerate -m "create_users_table"
```

Run Migration:

```bash
alembic upgrade head
```

Every database change must have a migration.

---

# Testing Standards

Use:

```text
pytest
```

Suggested Structure:

```text
tests/
└── unit/
    └── api/
        └── users/
```

Test:

* Schema validation
* Service logic
* Repository queries
* API endpoints

---

# Code Quality

Recommended Tools:

```bash
pip install black ruff isort
```

Before creating PR:

```bash
ruff check .
black .
isort .
```

---

# Git Branching

Branches:

```text
main
develop
feature/*
bugfix/*
hotfix/*
```

Examples:

```text
feature/user-management
feature/auth-module
bugfix/login-issue
hotfix/production-fix
```

---

# Pull Request Checklist

Before creating a PR:

* Code follows project structure.
* Type hints added.
* No print statements.
* No commented dead code.
* Migration added if required.
* Tests updated.
* API responses follow standards.
* Permissions added where required.

---

# Do Not

❌ Business Logic in Router

❌ Business Logic in Controller

❌ Direct Database Access in Router

❌ Direct Database Access in Controller

❌ Hardcoded Secrets

❌ print() Statements

❌ Missing Type Hints

❌ Database Changes Without Migration

---

# Keep It Simple

Write code that is:

* Easy to read
* Easy to test
* Easy to maintain

Prefer clarity over cleverness.

If another developer cannot understand the code within a few minutes, simplify it.

---

End of Document
