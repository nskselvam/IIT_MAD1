from flask import request, flash,render_template,session, redirect
from sqlalchemy import text
from extensions import db
from models.courseModel import Course
from models.examinationModel import Examination

def course_dashboard_ast():
    if session.get('role') != 1:
        return redirect('/login')
    action = request.args.get('action')

    if request.method == 'POST' and action == 'add':
        code = request.form.get('code')
        name = request.form.get('name')
        description = request.form.get('description')
        course_dup = db.session.execute(text("select * from course where code=:code"), {'code': code}).fetchone()
        if course_dup:
            flash('Course with this code already exists.', 'danger')
        elif code and name:
            new_course = Course(code=code, name=name, description=description)
            db.session.add(new_course)
            db.session.commit()
            flash('Course added successfully.', 'success')
        else:
            flash('Code and Name are required fields.', 'danger')
        return redirect('/admin/course_dashboard')

    if request.method == 'POST' and 'delete' in request.form:
        course_to_delete = Course.query.get(request.form.get('delete'))
        if course_to_delete is None:
            flash('Course not found.', 'danger')
        elif Examination.query.filter_by(course_id=course_to_delete.id).first():
            flash('Cannot delete: this course has examinations.', 'danger')
        else:
            db.session.delete(course_to_delete)
            db.session.commit()
            flash('Course deleted successfully.', 'success')
        return redirect('/admin/course_dashboard')

    if request.method == 'POST' and action == 'edit':
        course_to_edit = Course.query.get(request.args.get('id'))
        if course_to_edit:
            code = request.form.get('code')
            name = request.form.get('name')
            if code and name:
                course_to_edit.code = code
                course_to_edit.name = name
                course_to_edit.description = request.form.get('description')
                db.session.commit()
                flash('Course updated successfully.', 'success')
            else:
                flash('Code and Name are required fields.', 'danger')
        else:
            flash('Course not found.', 'danger')
        return redirect('/admin/course_dashboard')

    # GET with action=edit shows the pre-filled edit form
    edit_course = None
    if action == 'edit':
        edit_course = Course.query.get(request.args.get('id'))

    courses = db.session.execute(text("select * from course")).fetchall()
    return render_template('admin_dashboard/course_dashboard.html',
                           courses=courses, edit_course=edit_course, action=action)