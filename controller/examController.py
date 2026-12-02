from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.examinationModel import Examination
from models.Rubric import Rubric
from models.Slot import Slot

EXAM_TYPES = ["Viva","Practical","Project Demo","Assessment"]
EXAM_STATUSES = ["Draft","Slot Creation","Booking Open","Closed","Completed"]


def not_admin():
    return session.get('role') != 1


def examination_dashboard():
    if not_admin():
        return redirect('/login')
    examinations = Examination.query.all()
    courses = db.session.execute(text("SELECT * FROM course")).fetchall()

    type_datas = EXAM_TYPES
    exam_statuses = EXAM_STATUSES

    if request.method == "POST":
        name = request.form.get("name")
        course_id = request.form.get("course_id")
        exam_type = request.form.get("exam_type")
        duration = request.form.get("duration")
        max_marks = request.form.get("max_marks")
        slot_creation = request.form.get("slot_creation_start")
        slot_end = request.form.get("slot_creation_end")
        booking_start = request.form.get("booking_start")
        booking_end = request.form.get("booking_end")

        db.session.execute(text("INSERT INTO examinations (name, course_id, exam_type, duration, max_marks, slot_creation_start, slot_creation_end, booking_start, booking_end, status) VALUES (:name, :course_id, :exam_type, :duration, :max_marks, :slot_creation, :slot_end, :booking_start, :booking_end, 'Draft')"), {"name": name, "course_id": course_id, "exam_type": exam_type, "duration": duration, "max_marks": max_marks, "slot_creation": slot_creation, "slot_end": slot_end, "booking_start": booking_start, "booking_end": booking_end})
        db.session.commit()
        flash("Examination added successfully!")
        return redirect("/admin/exams")



    return render_template('admin_dashboard/Examination_Dashboard.html', exams=examinations, courses=courses, exam_types=type_datas, exam_statuses=exam_statuses)


def exam_status_change(exam_id):
    if not_admin():
        return redirect('/login')
    exam = Examination.query.get(exam_id)
    status = request.form.get("status")
    if not exam:
        flash("Examination not found.", "danger")
    elif status not in EXAM_STATUSES:
        flash("Invalid status.", "danger")
    else:
        exam.status = status
        db.session.commit()
        flash("Examination status updated.", "success")
    return redirect("/admin/exams")


def exam_delete(exam_id):
    if not_admin():
        return redirect('/login')
    exam = Examination.query.get(exam_id)
    if not exam:
        flash("Examination not found.", "danger")
    elif Slot.query.filter_by(exam_id=exam.id).first():
        flash("Cannot delete: this examination has slots.", "danger")
    else:
        Rubric.query.filter_by(exam_id=exam_id).delete()
        db.session.delete(exam)
        db.session.commit()
        flash("Examination deleted.", "success")
    return redirect("/admin/exams")


def exam_edit(exam_id):
    if not_admin():
        return redirect('/login')
    exam = Examination.query.get(exam_id)
    if not exam:
        flash("Examination not found.", "danger")
        return redirect("/admin/exams")

    courses = db.session.execute(text("SELECT * FROM course")).fetchall()

    if request.method == "POST":
        name = request.form.get("name")
        course_id = request.form.get("course_id")
        exam_type = request.form.get("exam_type")
        duration = request.form.get("duration")
        max_marks = request.form.get("max_marks")
        if name and course_id and duration and max_marks:
            exam.name = name
            exam.course_id = course_id
            exam.exam_type = exam_type
            exam.duration = duration
            exam.max_marks = max_marks
            exam.slot_creation_start = request.form.get("slot_creation_start")
            exam.slot_creation_end = request.form.get("slot_creation_end")
            exam.booking_start = request.form.get("booking_start")
            exam.booking_end = request.form.get("booking_end")
            db.session.commit()
            flash("Examination updated successfully.", "success")
            return redirect("/admin/exams")
        flash("Name, course, duration and max marks are required.", "danger")

    return render_template('admin_dashboard/edit_exam.html', exam=exam, courses=courses, exam_types=EXAM_TYPES)


def exam_rubrics(exam_id):
    if not_admin():
        return redirect('/login')
    exam = Examination.query.get(exam_id)
    if not exam:
        flash("Examination not found.", "danger")
        return redirect("/admin/exams")

    if request.method == "POST" and 'delete' in request.form:
        rubric = Rubric.query.get(request.form.get("delete"))
        if rubric and rubric.exam_id == exam.id:
            db.session.delete(rubric)
            db.session.commit()
            flash("Rubric deleted.", "success")
        else:
            flash("Rubric not found.", "danger")
        return redirect(f"/admin/exams/{exam_id}/rubrics")

    if request.method == "POST":
        criterion = request.form.get("criterion")
        max_marks = request.form.get("max_marks")
        weightage = request.form.get("weightage")
        description = request.form.get("description")
        if criterion and max_marks and weightage:
            rubric = Rubric(exam_id=exam.id, criterion=criterion, max_marks=max_marks,
                            weightage=weightage, description=description)
            db.session.add(rubric)
            db.session.commit()
            flash("Rubric added.", "success")
        else:
            flash("Criterion, max marks and weightage are required.", "danger")
        return redirect(f"/admin/exams/{exam_id}/rubrics")

    rubrics = Rubric.query.filter_by(exam_id=exam.id).all()
    return render_template('admin_dashboard/rubrics.html', exam=exam, rubrics=rubrics)
