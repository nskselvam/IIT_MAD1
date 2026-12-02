from extensions import db
import datetime

class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("slots.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=datetime.datetime.now)
    status = db.Column(db.String(20), default="Booked")  # Booked / Cancelled / Completed
    remarks = db.Column(db.Text)  # filled in by the examiner
    total_marks = db.Column(db.Integer)

    student = db.relationship("User")
    slot = db.relationship("Slot")

    def __repr__(self):
        return f"<Booking Student: {self.student_id}, Slot: {self.slot_id}, Date: {self.booking_date}, Status: {self.status}>"