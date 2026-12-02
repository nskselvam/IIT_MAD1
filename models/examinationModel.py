from extensions import db
import datetime

class Examination(db.Model):
    __tablename__ = "examinations"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    exam_type = db.Column(db.String(30), nullable=False)  # Viva / Practical / Project Demo / Assessment
    duration = db.Column(db.Integer, nullable=False)  # in minutes
    max_marks = db.Column(db.Integer, nullable=False)
    slot_creation_start = db.Column(db.String(10))  # dates stored as YYYY-MM-DD
    slot_creation_end = db.Column(db.String(10))
    booking_start = db.Column(db.String(10))
    booking_end = db.Column(db.String(10))
    status = db.Column(db.String(20), default="Draft")  # Draft / Slot Creation / Booking Open / Closed / Completed
    course = db.relationship("Course")

    def __repr__(self):
        return f"<Examination {self.name} ({self.exam_type})>"
