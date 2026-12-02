from extensions import db
import datetime



class Evaluation(db.Model):
    __tablename__ = "evaluations"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False)
    rubric_id = db.Column(db.Integer, db.ForeignKey("rubrics.id"), nullable=False)
    marks = db.Column(db.Integer, nullable=False)

    booking = db.relationship("Booking")
    rubric = db.relationship("Rubric")

    def __repr__(self):
        return f"<Evaluation Booking: {self.booking_id}, Rubric: {self.rubric_id}, Marks: {self.marks}>"
