from extensions import db
import datetime


class Slot(db.Model):
    __tablename__ = "slots"

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    date = db.Column(db.String(10), nullable=False)
    start_time = db.Column(db.String(5), nullable=False)  # HH:MM
    end_time = db.Column(db.String(5), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="Available")  # Available / Full / Cancelled / Completed

    exam = db.relationship("Examination")
    examiner = db.relationship("User")

    def __repr__(self):
        return f"<Slot Exam: {self.exam_id}, Examiner: {self.examiner_id}, Date: {self.date}, Time: {self.start_time}-{self.end_time}, Status: {self.status}>"