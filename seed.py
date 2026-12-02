import os
import random

from app import app
from extensions import db
from models.Usermodel import User
from models.courseModel import Course
from models.examinationModel import Examination
from models.Rubric import Rubric
from models.Slot import Slot
from models.booking import Booking
from models.Evaluation import Evaluation

DEPARTMENTS = ["Computer Science", "Mathematics", "Physics", "Electronics", "Data Science"]
COURSE_NAMES = [
    ("CS101", "Introduction to Python"), ("CS102", "Data Structures"),
    ("CS103", "Algorithms"), ("CS104", "Databases"),
    ("CS105", "Operating Systems"), ("CS106", "Computer Networks"),
    ("CS107", "Web Development"), ("CS108", "Machine Learning"),
    ("MA101", "Linear Algebra"), ("MA102", "Calculus"),
    ("MA103", "Statistics"), ("MA104", "Discrete Mathematics"),
    ("PH101", "Mechanics"), ("PH102", "Electromagnetism"),
    ("EC101", "Digital Circuits"), ("EC102", "Microprocessors"),
    ("DS101", "Data Visualisation"), ("DS102", "Big Data"),
    ("CS109", "Software Engineering"), ("CS110", "Cyber Security"),
]
EXAM_TYPES = ["Viva", "Practical", "Project Demo", "Assessment"]


def seed():
    random.seed(42)

    # ---------- users: 20 students + 20 examiners ----------
    students, examiners = [], []
    for i in range(1, 21):
        name = "student%02d" % i
        user = User.query.filter_by(username=name).first()
        if user is None:
            user = User(username=name, password="studentpass%02d" % i, role=3,
                        dept=DEPARTMENTS[i % len(DEPARTMENTS)],
                        phone_no="90000000%02d" % i,
                        stud_number="S20%03d" % i, approval_status=True)
            db.session.add(user)
        students.append(user)
    for i in range(1, 21):
        name = "examiner%02d" % i
        user = User.query.filter_by(username=name).first()
        if user is None:
            user = User(username=name, password="examinerpass%02d" % i, role=2,
                        dept=DEPARTMENTS[i % len(DEPARTMENTS)],
                        phone_no="80000000%02d" % i,
                        approval_status=(i <= 15))  # last 5 wait for approval
            db.session.add(user)
        examiners.append(user)
    db.session.commit()

    # ---------- courses: 20 ----------
    courses = []
    for code, name in COURSE_NAMES:
        course = Course.query.filter_by(code=code).first()
        if course is None:
            course = Course(code=code, name=name,
                            description="Course on " + name.lower() + ".")
            db.session.add(course)
        courses.append(course)
    db.session.commit()

    # ---------- examinations: 20 ----------
    # exams 1-5 Completed, 6-13 Booking Open, 14-17 Slot Creation, 18-20 Draft
    exams = []
    for i in range(20):
        name = courses[i].name + " " + EXAM_TYPES[i % 4]
        exam = Examination.query.filter_by(name=name).first()
        if exam is None:
            if i < 5:
                status = "Completed"
            elif i < 13:
                status = "Booking Open"
            elif i < 17:
                status = "Slot Creation"
            else:
                status = "Draft"
            exam = Examination(course_id=courses[i].id, name=name,
                               exam_type=EXAM_TYPES[i % 4], duration=30 + (i % 4) * 15,
                               max_marks=30,
                               slot_creation_start="2026-11-01", slot_creation_end="2026-11-15",
                               booking_start="2026-11-16", booking_end="2026-12-15",
                               status=status)
            db.session.add(exam)
        exams.append(exam)
    db.session.commit()

    if Rubric.query.count() > 0:
        print("Rubrics/slots/bookings already seeded, skipping the rest.")
        return

    # ---------- rubrics: 20 (2 for each of the first 10 exams) ----------
    rubrics_by_exam = {}
    for i in range(10):
        r1 = Rubric(exam_id=exams[i].id, criterion="Concept understanding",
                    max_marks=20, weightage=60, description="Depth of understanding.")
        r2 = Rubric(exam_id=exams[i].id, criterion="Communication",
                    max_marks=10, weightage=40, description="Clarity of explanation.")
        db.session.add_all([r1, r2])
        rubrics_by_exam[exams[i].id] = [r1, r2]
    db.session.commit()

    # ---------- slots: 20 ----------
    slots = []
    # 5 completed slots (exams 1-5), both seats used
    for i in range(5):
        slot = Slot(exam_id=exams[i].id, examiner_id=examiners[i].id,
                    date="2026-11-%02d" % (20 + i), start_time="10:00", end_time="11:00",
                    capacity=2, available_seats=0, status="Completed")
        db.session.add(slot)
        slots.append(slot)
    # 15 open slots (exams 6-12 get two each, exam 13 gets one)
    for i in range(5, 13):
        for j in range(2 if i < 12 else 1):
            slot = Slot(exam_id=exams[i].id, examiner_id=examiners[i].id,
                        date="2026-12-%02d" % (10 + j), start_time="%02d:00" % (9 + j),
                        end_time="%02d:00" % (10 + j),
                        capacity=3, available_seats=3, status="Available")
            db.session.add(slot)
            slots.append(slot)
    db.session.commit()

    # ---------- bookings: 20 + evaluations: 20 ----------
    # 10 completed bookings (2 students per completed slot) with evaluations
    booking_no = 0
    for i in range(5):
        for j in range(2):
            student = students[booking_no]
            r1, r2 = rubrics_by_exam[exams[i].id]
            m1, m2 = random.randint(12, 20), random.randint(6, 10)
            booking = Booking(student_id=student.id, slot_id=slots[i].id,
                              status="Completed", total_marks=m1 + m2,
                              remarks="Good effort, keep practising.")
            db.session.add(booking)
            db.session.flush()
            db.session.add(Evaluation(booking_id=booking.id, rubric_id=r1.id, marks=m1))
            db.session.add(Evaluation(booking_id=booking.id, rubric_id=r2.id, marks=m2))
            booking_no += 1
    # 8 active bookings on the first slot of exams 6-13
    open_first_slots = [s for s in slots[5:] if s.start_time == "09:00"]
    for i, slot in enumerate(open_first_slots[:8]):
        student = students[10 + i]
        booking = Booking(student_id=student.id, slot_id=slot.id, status="Booked")
        slot.available_seats -= 1
        db.session.add(booking)
    # 2 cancelled bookings (seats already restored)
    for i in range(2):
        booking = Booking(student_id=students[18 + i].id,
                          slot_id=open_first_slots[i].id, status="Cancelled")
        db.session.add(booking)
    db.session.commit()

    print("Seeded:")
    print("  users:", User.query.count())
    print("  courses:", Course.query.count())
    print("  examinations:", Examination.query.count())
    print("  rubrics:", Rubric.query.count())
    print("  slots:", Slot.query.count())
    print("  bookings:", Booking.query.count())
    print("  evaluations:", Evaluation.query.count())


if __name__ == "__main__":
    with app.app_context():
        seed()
