from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.Usermodel import User
from models.courseModel import Course
from models.examinationModel import Examination
from models.Slot import Slot
from models.booking import Booking
from models.Evaluation import Evaluation


def not_student():
    return session.get('role') != 3


def student_dashboard():
    if not_student():
        return redirect('/login')
    my_id = session.get('user_id')
    available_exams = Examination.query.filter_by(status="Booking Open").count()
    my_bookings = Booking.query.filter_by(student_id=my_id).all()
    upcoming = [b for b in my_bookings if b.status == "Booked"]
    results = [b for b in my_bookings if b.status == "Completed"]

    stats = {
        "available": available_exams,
        "upcoming": len(upcoming),
        "total": len(my_bookings),
        "results": len(results),
    }
    return render_template('student_dashboard/dashboard.html', stats=stats, upcoming=upcoming)


def student_exams():
    if not_student():
        return redirect('/login')
    q = request.args.get('q', '').strip()
    exam_type = request.args.get('type', '')
    course_id = request.args.get('course_id', '')

    exams_query = Examination.query.filter_by(status="Booking Open")
    if q:
        exams_query = exams_query.filter(Examination.name.contains(q))
    if exam_type:
        exams_query = exams_query.filter_by(exam_type=exam_type)
    if course_id:
        exams_query = exams_query.filter_by(course_id=int(course_id))

    courses = Course.query.all()
    exam_types = ["Viva","Practical","Project Demo","Assessment"]
    return render_template('student_dashboard/exams.html', exams=exams_query.all(),
                           courses=courses, exam_types=exam_types,
                           q=q, exam_type=exam_type, course_id=course_id)


def student_exam_slots(exam_id):
    if not_student():
        return redirect('/login')
    exam = Examination.query.get(exam_id)
    if exam is None:
        flash("Examination not found.", "danger")
        return redirect('/student/exams')
    slots = Slot.query.filter_by(exam_id=exam.id, status="Available").all()
    already_booked = Booking.query.join(Slot).filter(
        Booking.student_id == session.get('user_id'),
        Booking.status == "Booked",
        Slot.exam_id == exam.id).first() is not None
    return render_template('student_dashboard/exam_slots.html', exam=exam, slots=slots,
                           already_booked=already_booked)


def student_book(slot_id):
    if not_student():
        return redirect('/login')
    slot = Slot.query.get(slot_id)
    if slot is None:
        flash("Slot not found.", "danger")
        return redirect('/student/exams')
    exam = slot.exam

    # booking allowed only during the booking period
    if exam.status != "Booking Open":
        flash("Booking is not open for this examination.", "danger")
        return redirect('/student/exams')

    # prevent overbooking beyond capacity
    if slot.available_seats < 1 or slot.status != "Available":
        flash("This slot is already full.", "danger")
        return redirect('/student/exams/' + str(exam.id) + '/slots')

    # prevent duplicate bookings for the same examination
    duplicate = Booking.query.join(Slot).filter(
        Booking.student_id == session.get('user_id'),
        Booking.status == "Booked",
        Slot.exam_id == exam.id).first()
    if duplicate:
        flash("You already have a booking for this examination.", "danger")
        return redirect('/student/bookings')

    booking = Booking(student_id=session.get('user_id'), slot_id=slot.id)
    slot.available_seats -= 1
    # close the slot automatically when capacity is reached
    if slot.available_seats == 0:
        slot.status = "Full"
    db.session.add(booking)
    db.session.commit()
    flash("Slot booked: " + exam.name + " on " + slot.date + " at " + slot.start_time + ".", "success")
    return redirect('/student/bookings')


def student_bookings():
    if not_student():
        return redirect('/login')
    history = Booking.query.filter_by(student_id=session.get('user_id')).order_by(Booking.id.desc()).all()
    return render_template('student_dashboard/bookings.html', bookings=history)


def student_cancel_booking(booking_id):
    if not_student():
        return redirect('/login')
    booking = Booking.query.get(booking_id)
    if booking is None or booking.student_id != session.get('user_id'):
        flash("You can cancel only your own bookings.", "danger")
    elif booking.status != "Booked":
        flash("Only active bookings can be cancelled.", "danger")
    elif booking.slot.exam.status != "Booking Open":
        flash("The booking deadline has passed, cancellation is not possible.", "danger")
    else:
        booking.status = "Cancelled"
        booking.slot.available_seats += 1
        booking.slot.status = "Available"
        db.session.commit()
        flash("Booking cancelled.", "success")
    return redirect('/student/bookings')


def student_results():
    if not_student():
        return redirect('/login')
    completed = Booking.query.filter_by(student_id=session.get('user_id'),
                                        status="Completed").all()
    return render_template('student_dashboard/results.html', results=completed)


def student_result_detail(booking_id):
    if not_student():
        return redirect('/login')
    booking = Booking.query.get(booking_id)
    if booking is None or booking.student_id != session.get('user_id') or booking.status != "Completed":
        flash("Result not found.", "danger")
        return redirect('/student/results')
    evaluations = Evaluation.query.filter_by(booking_id=booking.id).all()
    return render_template('student_dashboard/result_detail.html', booking=booking,
                           evaluations=evaluations)


def student_profile():
    if not_student():
        return redirect('/login')
    user = User.query.get(session.get('user_id'))
    if request.method == 'POST':
        username = request.form.get('username')
        if not username:
            flash("Name cannot be empty.", "danger")
            return redirect('/student/profile')
        if username != user.username and User.query.filter_by(username=username).first():
            flash("This username is already taken.", "danger")
            return redirect('/student/profile')
        user.username = username
        user.dept = request.form.get('department')
        user.phone_no = request.form.get('phone')
        user.stud_number = request.form.get('student_number')
        db.session.commit()
        session['name'] = user.username
        flash("Profile updated.", "success")
        return redirect('/student/profile')
    return render_template('student_dashboard/profile.html', user=user)
