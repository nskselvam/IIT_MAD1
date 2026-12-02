from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.Usermodel import User


def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            session['user_id'] = user.id
            session['role'] = user.role
            session['name'] = user.username
            if user.role == 1:
                flash("Admin user logged in successfully.", "success")
                return redirect('/admin/admin_dashboard')
            elif user.role == 2:
                return redirect('/examiner/dashboard')
            else:
                return redirect('/student/dashboard')
        else:
            flash("User not found or incorrect password.", "danger")
    return render_template('registration/login.html')


def register_user(role):
    username = request.form.get('username')
    password = request.form.get('password')
    confirm = request.form.get('confirm_password')
    department = request.form.get('department')
    phone = request.form.get('phone')
    student_number = request.form.get('student_number')

    if not username or not password or not department:
        flash("Please fill all the required fields.", "danger")
        return None
    if len(password) < 10:
        flash("Password must be at least 10 characters.", "danger")
        return None
    if password != confirm:
        flash("Passwords do not match.", "danger")
        return None
    if User.query.filter_by(username=username).first():
        flash("This username is already registered.", "danger")
        return None

    user = User(username=username, password=password, role=role, dept=department,
                phone_no=phone, stud_number=student_number if role == 3 else None,
                approval_status=(role == 3))  # examiners wait for admin approval
    db.session.add(user)
    db.session.commit()
    return user


def student_register():
    if request.method == 'POST':
        if register_user(3):
            flash("Account created. Please sign in.", "success")
            return redirect('/login')
    return render_template('registration/student_register.html')


def faculty_register():
    if request.method == 'POST':
        if register_user(2):
            flash("Account created. You can sign in after admin approval.", "success")
            return redirect('/login')
    return render_template('registration/faculty_register.html')


def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect('/')
