from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.Usermodel import User
from models.courseModel import Course
from models.examinationModel import Examination
from models.Slot import Slot
from models.booking import Booking


def not_admin():
    return session.get('role') != 1


def admin_dashboard_as():
    if not_admin():
        flash("Please log in to access the admin dashboard.", "warning")
        return redirect('/login')

    stats = {
        "courses": Course.query.count(),
        "exams": Examination.query.count(),
        "examiners": User.query.filter_by(role=2).count(),
        "students": User.query.filter_by(role=3).count(),
        "slots": Slot.query.count(),
        "bookings": Booking.query.count(),
    }
    pending = User.query.filter_by(role=2, approval_status=False).count()
    recent_bookings = Booking.query.order_by(Booking.id.desc()).limit(5).all()
    return render_template('admin_dashboard/admin_dashboard.html', stats=stats,
                           pending=pending, recent_bookings=recent_bookings)


def examiners_page():
    if not_admin():
        flash("Please log in to access the admin dashboard.", "warning")
        return redirect('/login')

    action = request.args.get('action')

    if action == 'add_examiner' and request.method == 'POST':
        username = request.form.get('full_name')
        password = request.form.get('password')
        department = request.form.get('department')
        if User.query.filter_by(username=username).first():
            flash("This username is already registered.", "danger")
        elif not username or not password or len(password) < 10:
            flash("Name and a password of 10+ characters are required.", "danger")
        else:
            examiner = User(username=username, password=password, dept=department,
                            role=2, approval_status=True)
            db.session.add(examiner)
            db.session.commit()
            flash("Examiner added and approved.", "success")
        return redirect('/admin/examiners')

    if action == 'approve_examiner' and request.method == 'POST':
        user_id = request.args.get('user_id')
        if user_id:
            db.session.execute(text("UPDATE user SET approval_status = 1 WHERE id = :user_id"), {"user_id": user_id})
            db.session.commit()
            flash("Examiner approved successfully.", "success")
        return redirect('/admin/examiners')

    if action == 'deactivate_examiner' and request.method == 'POST':
        user_id = request.args.get('user_id')
        if user_id:
            db.session.execute(text("UPDATE user SET approval_status = 0 WHERE id = :user_id"), {"user_id": user_id})
            db.session.commit()
            flash("Examiner deactivated successfully.", "success")
        return redirect('/admin/examiners')

    examiners = User.query.filter_by(role=2).all()
    return render_template('admin_dashboard/examiners.html', examiners=examiners)
