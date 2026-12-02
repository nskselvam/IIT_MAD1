# Examination Management Portal (EMP)

A web application for managing examinations in an educational institution. Admins
create courses, examinations and rubrics, examiners create time slots and evaluate
students, and students book slots and view their published results.

Built for the IITM Application Development 1 project.

## Frameworks

- **Flask** — application back-end
- **Jinja2 + HTML + CSS + Bootstrap 5** — front-end templating
- **Flask-SQLAlchemy + SQLite** — database (created programmatically on first run)

## Project structure

```text
IIT_MAD1/
├── app.py                  # Flask app, routes, admin seeding
├── extensions.py           # shared SQLAlchemy instance
├── seed.py                 # demo data generator (~20 rows per table)
├── pyrequire.txt           # dependencies
├── controller/
│   ├── authController.py       # login, registration, logout
│   ├── dashboardController.py  # admin dashboard stats, examiner management
│   ├── adminController.py      # students, slots, bookings, reschedule, search
│   ├── CourseController.py     # course CRUD
│   ├── examController.py       # examination CRUD, status, rubrics
│   ├── examinerController.py   # examiner dashboard, slots, evaluations
│   └── studentController.py    # student dashboard, booking, results, profile
├── models/
│   ├── Usermodel.py        # User (admin / examiner / student)
│   ├── courseModel.py      # Course
│   ├── examinationModel.py # Examination
│   ├── Rubric.py           # Rubric
│   ├── Slot.py             # Slot
│   ├── booking.py          # Booking
│   └── Evaluation.py       # Evaluation
├── template/
│   ├── entry/              # landing page
│   ├── registration/       # login, student & examiner registration
│   ├── admin_dashboard/    # admin pages
│   ├── examiner_dashboard/ # examiner pages
│   └── student_dashboard/  # student pages
├── static/css/style.css
└── instance/site.db        # SQLite database (auto-created)
```

## Setup and running

```bash
# 1. create and activate a virtual environment
python3 -m venv .env
source .env/bin/activate

# 2. install dependencies
pip install -r pyrequire.txt

# 3. run the app (the database and admin user are created automatically)
python3 app.py
```

The app runs at **http://127.0.0.1:5004** (port 5004 avoids the macOS AirPlay
service on port 5000).

### Optional: demo data

```bash
python3 seed.py
```

Adds ~20 rows to every table: 20 students, 20 examiners (5 pending approval),
20 courses, 20 examinations in various statuses, 20 rubrics, 20 slots,
20 bookings and 20 evaluations. Safe to re-run — existing data is skipped.

## Default accounts

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `priya@2308` |
| Student (seeded) | `student01` … `student20` | `studentpass01` … `studentpass20` |
| Examiner (seeded) | `examiner01` … `examiner20` | `examinerpass01` … `examinerpass20` |

Roles are stored as integers: `1` = admin, `2` = examiner, `3` = student.

## Features

### Authentication
- Login for all three roles with role-based redirects
- Self-registration for students (active immediately) and examiners (need admin approval)
- Pre-seeded admin superuser — no admin registration

### Admin
- Dashboard with totals: courses, examinations, examiners, students, slots, bookings
- Create / edit / delete courses (delete blocked while examinations exist)
- Create / edit / delete examinations (delete blocked while slots exist)
- Manage rubrics per examination (criterion, max marks, weightage)
- Open/close examiner slot creation and student booking via exam status
  (`Draft → Slot Creation → Booking Open → Closed → Completed`)
- Add, approve or deactivate examiners
- View all students, slots and bookings
- Reschedule a booking to another slot of the same examination
- Change the examiner assigned to a slot
- Search students, examiners, examinations and bookings by name or ID

### Examiner
- Dashboard: assigned examinations, my slots, students booked, pending evaluations
- Approval-pending page until the admin approves the account
- Create slots only while slot creation is open
- Edit or remove own slots before booking starts
- View students booked into own slots
- Evaluate only own students, rubric by rubric, with per-criterion mark limits
- Submit total marks and remarks (booking becomes Completed)

### Student
- Dashboard: available examinations, upcoming bookings, totals, published results
- Search and filter examinations by name, type and course
- Book available slots — only while booking is open, no overbooking
  (slots auto-close at capacity), no duplicate booking per examination
- Cancel a booking before the deadline (seat is released)
- Full booking history
- Published results with per-rubric marks and examiner feedback
- Edit profile

## Database design

```text
User 1 ──< Slot (examiner)        Course 1 ──< Examination 1 ──< Rubric
User 1 ──< Booking (student)      Examination 1 ──< Slot 1 ──< Booking 1 ──< Evaluation >── 1 Rubric
```

| Table | Key fields |
|---|---|
| user | username, password, role, dept, phone_no, stud_number, approval_status |
| course | code, name, description, status |
| examinations | course_id, name, exam_type, duration, max_marks, slot/booking dates, status |
| rubrics | exam_id, criterion, max_marks, weightage, description |
| slots | exam_id, examiner_id, date, start/end time, capacity, available_seats, status |
| bookings | student_id, slot_id, booking_date, status, remarks, total_marks |
| evaluations | booking_id, rubric_id, marks |
