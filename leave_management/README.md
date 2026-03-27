# Enterprise Leave Management System

This project is a simple FastAPI backend for the ELMS case study.

## Features

- JWT based login
- Password hashing
- Role based access control for admin, manager, and employee
- Department management
- Leave application and approval flow
- Company and department leave reports
- Pagination for admin and manager leave lists
- Request logging and global exception handling
- Basic pytest coverage for auth and leave flows

## Project Structure

The folder structure follows the PDF:

- `app/core` for config, security, and pagination
- `app/database` for SQLAlchemy setup
- `app/models` for ORM models
- `app/schemas` for request and response validation
- `app/repositories` for database access
- `app/services` for business logic
- `app/controllers` for request handling
- `app/routers` for API routes
- `app/dependencies` for RBAC
- `app/middleware` for logging and exception handling
- `tests` for test cases

## Run The App

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:

- `http://127.0.0.1:8000/docs`

## Default Admin

The app creates a default admin on startup using the values from `.env`.

- Email: `admin@elms.local`
- Password: `Admin@123`

## Test

```bash
pytest -q
```
