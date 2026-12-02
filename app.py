import os
from flask import Flask,render_template,session,redirect,url_for,g,flash
from extensions import db
from sqlalchemy import text
from models.Usermodel import User
from models.courseModel import Course
from models.Rubric import Rubric
from models.Slot import Slot
from models.booking import Booking
from models.Evaluation import Evaluation
from models.examinationModel import Examination
from controller.authController import login, logout, student_register as student_register_c, faculty_register as faculty_register_c
from controller.dashboardController import admin_dashboard_as, examiners_page
from controller.CourseController import course_dashboard_ast
from controller.examController import examination_dashboard, exam_edit, exam_delete, exam_status_change, exam_rubrics
from controller.adminController import students_page, slots_page, slot_change_examiner, bookings_page, booking_reschedule, admin_search
from controller.examinerController import examiner_dashboard as examiner_dashboard_c, examiner_slots, examiner_slot_edit, examiner_slot_delete, examiner_slot_students, examiner_evaluations, examiner_evaluate
from controller.studentController import student_dashboard as student_dashboard_c, student_exams, student_exam_slots, student_book, student_bookings, student_cancel_booking, student_results, student_result_detail, student_profile

app = Flask(__name__, template_folder='template')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'emp-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
db.init_app(app)

#creating admin user during app start
with app.app_context():
    db.create_all()
    if not User.query.filter_by(role=1).first():
        print("Creating admin user...")
        admin = User(username='admin',password='priya@2308', role=1 , approval_status=True)
        db.session.add(admin)
        db.session.commit()


@app.route('/')
def home():
    return render_template('entry/index.html')

@app.route('/login',methods=['GET','POST'])
def login_route():
    return login()


@app.route('/admin/admin_dashboard',methods=['GET','POST'])
def admin_dashboard():
    return admin_dashboard_as()

@app.route("/admin/exams", methods=['GET','POST'])
def exams_dashboard():
    return examination_dashboard()

@app.route("/admin/exams/<int:exam_id>/edit", methods=['GET','POST'])
def edit_exam(exam_id):
    return exam_edit(exam_id)

@app.route("/admin/exams/<int:exam_id>/delete", methods=['POST'])
def delete_exam(exam_id):
    return exam_delete(exam_id)

@app.route("/admin/exams/<int:exam_id>/status", methods=['POST'])
def change_exam_status(exam_id):
    return exam_status_change(exam_id)

@app.route("/admin/exams/<int:exam_id>/rubrics", methods=['GET','POST'])
def rubrics(exam_id):
    return exam_rubrics(exam_id)

@app.route('/student_register',methods=['GET','POST'])
def student_register():
    return student_register_c()

@app.route('/faculty_register',methods=['GET','POST'])
def faculty_register():
    return faculty_register_c()

@app.route('/admin/examiners',methods=['GET','POST'])
def admin_examiners():
    return examiners_page()

@app.route('/admin/students')
def admin_students():
    return students_page()

@app.route('/admin/slots')
def admin_slots():
    return slots_page()

@app.route('/admin/slots/<int:slot_id>/examiner',methods=['POST'])
def change_slot_examiner(slot_id):
    return slot_change_examiner(slot_id)

@app.route('/admin/bookings')
def admin_bookings():
    return bookings_page()

@app.route('/admin/bookings/<int:booking_id>/reschedule',methods=['POST'])
def reschedule_booking(booking_id):
    return booking_reschedule(booking_id)

@app.route('/admin/search')
def search():
    return admin_search()

@app.route('/examiner/dashboard')
def examiner_dashboard():
    return examiner_dashboard_c()

@app.route('/examiner/slots',methods=['GET','POST'])
def examiner_slots_route():
    return examiner_slots()

@app.route('/examiner/slots/<int:slot_id>/edit',methods=['GET','POST'])
def edit_slot(slot_id):
    return examiner_slot_edit(slot_id)

@app.route('/examiner/slots/<int:slot_id>/delete',methods=['POST'])
def delete_slot(slot_id):
    return examiner_slot_delete(slot_id)

@app.route('/examiner/slots/<int:slot_id>/students')
def slot_students(slot_id):
    return examiner_slot_students(slot_id)

@app.route('/examiner/evaluations')
def evaluations():
    return examiner_evaluations()

@app.route('/examiner/evaluate/<int:booking_id>',methods=['GET','POST'])
def evaluate(booking_id):
    return examiner_evaluate(booking_id)

@app.route('/student/dashboard')
def student_dashboard():
    return student_dashboard_c()

@app.route('/student/exams')
def student_exams_route():
    return student_exams()

@app.route('/student/exams/<int:exam_id>/slots')
def exam_slots(exam_id):
    return student_exam_slots(exam_id)

@app.route('/student/book/<int:slot_id>',methods=['POST'])
def book_slot(slot_id):
    return student_book(slot_id)

@app.route('/student/bookings')
def bookings():
    return student_bookings()

@app.route('/student/bookings/<int:booking_id>/cancel',methods=['POST'])
def cancel_booking(booking_id):
    return student_cancel_booking(booking_id)

@app.route('/student/results')
def results():
    return student_results()

@app.route('/student/results/<int:booking_id>')
def result_detail(booking_id):
    return student_result_detail(booking_id)

@app.route('/student/profile',methods=['GET','POST'])
def profile():
    return student_profile()

@app.route('/admin/course_dashboard',methods=['GET','POST'])
def course_dashboard():
    return course_dashboard_ast()

@app.route('/logout')
def logout_route():
    return logout()


if __name__ == '__main__':
    app.run(debug=True, port=5004)
