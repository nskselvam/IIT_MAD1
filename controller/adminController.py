from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.Usermodel import User
from models.examinationModel import Examination
from models.Slot import Slot
from models.booking import Booking


def not_admin():
    return session.get('role') != 1


def students_page():
    if not_admin():
        return redirect('/login')
    students = User.query.filter_by(role=3).all()
    return render_template('admin_dashboard/students.html', students=students)


def slots_page():
    if not_admin():
        return redirect('/login')
    slots = Slot.query.all()
    examiners = User.query.filter_by(role=2, approval_status=True).all()
    return render_template('admin_dashboard/slots.html', slots=slots, examiners=examiners)


def slot_change_examiner(slot_id):
    # for exceptional situations
    if not_admin():
        return redirect('/login')
    slot = Slot.query.get(slot_id)
    examiner_id = request.form.get('examiner_id')
    if slot and examiner_id:
        slot.examiner_id = int(examiner_id)
        db.session.commit()
        flash("Examiner changed for slot #" + str(slot.id) + ".", "success")
    else:
        flash("Slot not found.", "danger")
    return redirect('/admin/slots')


def bookings_page():
    if not_admin():
        return redirect('/login')
    bookings = Booking.query.all()
    open_slots = Slot.query.filter(Slot.available_seats > 0).all()
    return render_template('admin_dashboard/bookings.html', bookings=bookings, open_slots=open_slots)


def booking_reschedule(booking_id):
    if not_admin():
        return redirect('/login')
    booking = Booking.query.get(booking_id)
    new_slot = Slot.query.get(request.form.get('slot_id', 0))

    if booking is None:
        flash("Booking not found.", "danger")
    elif new_slot is None or new_slot.id == booking.slot_id:
        flash("Please pick a different slot.", "danger")
    elif new_slot.exam_id != booking.slot.exam_id:
        flash("New slot must belong to the same examination.", "danger")
    elif new_slot.available_seats < 1:
        flash("The selected slot is full.", "danger")
    else:
        old_slot = booking.slot
        old_slot.available_seats += 1
        old_slot.status = "Available"
        new_slot.available_seats -= 1
        if new_slot.available_seats == 0:
            new_slot.status = "Full"
        booking.slot_id = new_slot.id
        db.session.commit()
        flash("Booking #" + str(booking.id) + " rescheduled.", "success")
    return redirect('/admin/bookings')


def admin_search():
    if not_admin():
        return redirect('/login')
    q = request.args.get('q', '').strip()
    results = {"students": [], "examiners": [], "exams": [], "bookings": []}
    if q:
        id_match = int(q) if q.isdigit() else -1
        results["students"] = User.query.filter(
            User.role == 3,
            (User.username.contains(q)) | (User.id == id_match) | (User.stud_number == q)
        ).all()
        results["examiners"] = User.query.filter(
            User.role == 2,
            (User.username.contains(q)) | (User.id == id_match)
        ).all()
        results["exams"] = Examination.query.filter(
            (Examination.name.contains(q)) | (Examination.id == id_match)
        ).all()
        results["bookings"] = Booking.query.filter(Booking.id == id_match).all()
    return render_template('admin_dashboard/search.html', q=q, results=results)
