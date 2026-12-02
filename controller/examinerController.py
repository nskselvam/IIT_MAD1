from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.Usermodel import User
from models.examinationModel import Examination
from models.Rubric import Rubric
from models.Slot import Slot
from models.booking import Booking
from models.Evaluation import Evaluation


def current_examiner():
    # returns the logged in, approved examiner (or None)
    if session.get('role') != 2:
        return None
    user = User.query.get(session.get('user_id'))
    if user is None or not user.approval_status:
        return None
    return user


def examiner_dashboard():
    if session.get('role') != 2:
        return redirect('/login')
    user = User.query.get(session.get('user_id'))
    if not user.approval_status:
        return render_template('examiner_dashboard/pending_approval.html')

    my_slots = Slot.query.filter_by(examiner_id=user.id).all()
    slot_ids = [s.id for s in my_slots]
    exam_ids = list(set(s.exam_id for s in my_slots))
    assigned_exams = Examination.query.filter(Examination.id.in_(exam_ids)).all()
    booked = Booking.query.filter(Booking.slot_id.in_(slot_ids), Booking.status == "Booked").count()

    stats = {
        "exams": len(assigned_exams),
        "slots": len(my_slots),
        "booked": booked,
        "pending": booked,  # bookings not yet evaluated
    }
    open_exams = Examination.query.filter_by(status="Slot Creation").all()
    return render_template('examiner_dashboard/dashboard.html', stats=stats,
                           assigned_exams=assigned_exams, open_exams=open_exams)


def examiner_slots():
    user = current_examiner()
    if user is None:
        return redirect('/login')

    if request.method == 'POST':
        exam = Examination.query.get(request.form.get('exam_id', 0))
        if exam is None or exam.status != "Slot Creation":
            flash("Slots can be created only while slot creation is open.", "danger")
        else:
            capacity = int(request.form.get('capacity', 1))
            slot = Slot(exam_id=exam.id, examiner_id=user.id,
                        date=request.form.get('date'),
                        start_time=request.form.get('start_time'),
                        end_time=request.form.get('end_time'),
                        capacity=capacity, available_seats=capacity)
            db.session.add(slot)
            db.session.commit()
            flash("Slot created.", "success")
        return redirect('/examiner/slots')

    my_slots = Slot.query.filter_by(examiner_id=user.id).all()
    open_exams = Examination.query.filter_by(status="Slot Creation").all()
    return render_template('examiner_dashboard/slots.html', slots=my_slots, open_exams=open_exams)


def examiner_slot_edit(slot_id):
    user = current_examiner()
    if user is None:
        return redirect('/login')
    slot = Slot.query.get(slot_id)
    if slot is None or slot.examiner_id != user.id:
        flash("You can edit only your own slots.", "danger")
        return redirect('/examiner/slots')
    if slot.exam.status != "Slot Creation":
        flash("Slots can be changed only before booking starts.", "danger")
        return redirect('/examiner/slots')

    if request.method == 'POST':
        slot.date = request.form.get('date')
        slot.start_time = request.form.get('start_time')
        slot.end_time = request.form.get('end_time')
        slot.capacity = int(request.form.get('capacity', 1))
        slot.available_seats = slot.capacity  # no bookings exist before booking starts
        db.session.commit()
        flash("Slot updated.", "success")
        return redirect('/examiner/slots')
    return render_template('examiner_dashboard/slot_edit.html', slot=slot)


def examiner_slot_delete(slot_id):
    user = current_examiner()
    if user is None:
        return redirect('/login')
    slot = Slot.query.get(slot_id)
    if slot is None or slot.examiner_id != user.id:
        flash("You can remove only your own slots.", "danger")
    elif slot.exam.status != "Slot Creation":
        flash("Slots can be removed only before booking starts.", "danger")
    else:
        db.session.delete(slot)
        db.session.commit()
        flash("Slot removed.", "success")
    return redirect('/examiner/slots')


def examiner_slot_students(slot_id):
    user = current_examiner()
    if user is None:
        return redirect('/login')
    slot = Slot.query.get(slot_id)
    if slot is None or slot.examiner_id != user.id:
        flash("You can view only your own slots.", "danger")
        return redirect('/examiner/slots')
    bookings = Booking.query.filter(Booking.slot_id == slot.id,
                                    Booking.status != "Cancelled").all()
    return render_template('examiner_dashboard/slot_students.html', slot=slot, bookings=bookings)


def examiner_evaluations():
    user = current_examiner()
    if user is None:
        return redirect('/login')
    slot_ids = [s.id for s in Slot.query.filter_by(examiner_id=user.id).all()]
    pending = Booking.query.filter(Booking.slot_id.in_(slot_ids), Booking.status == "Booked").all()
    done = Booking.query.filter(Booking.slot_id.in_(slot_ids), Booking.status == "Completed").all()
    return render_template('examiner_dashboard/evaluations.html', pending=pending, done=done)


def examiner_evaluate(booking_id):
    user = current_examiner()
    if user is None:
        return redirect('/login')
    booking = Booking.query.get(booking_id)
    if booking is None:
        flash("Booking not found.", "danger")
        return redirect('/examiner/evaluations')

    # examiners can evaluate only students booked into their own slots
    if booking.slot.examiner_id != user.id:
        flash("You can evaluate only students booked into your own slots.", "danger")
        return redirect('/examiner/evaluations')
    if booking.status == "Completed":
        flash("This student is already evaluated.", "info")
        return redirect('/examiner/evaluations')

    rubrics = Rubric.query.filter_by(exam_id=booking.slot.exam_id).all()
    if not rubrics:
        flash("This examination has no rubrics yet. Ask the admin to add them.", "danger")
        return redirect('/examiner/evaluations')

    if request.method == 'POST':
        total = 0
        for r in rubrics:
            marks = int(request.form.get('marks_' + str(r.id), 0))
            if marks < 0 or marks > r.max_marks:
                flash("Marks for " + r.criterion + " must be between 0 and " + str(r.max_marks) + ".", "danger")
                return redirect('/examiner/evaluate/' + str(booking.id))
            db.session.add(Evaluation(booking_id=booking.id, rubric_id=r.id, marks=marks))
            total += marks
        booking.total_marks = total
        booking.remarks = request.form.get('remarks')
        booking.status = "Completed"
        db.session.commit()
        flash("Evaluation submitted for " + booking.student.username + ".", "success")
        return redirect('/examiner/evaluations')

    return render_template('examiner_dashboard/evaluate.html', booking=booking, rubrics=rubrics)
