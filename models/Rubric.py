from extensions import db
import datetime

class Rubric(db.Model):
    __tablename__ = "rubrics"

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("examinations.id"), nullable=False)
    criterion = db.Column(db.String(100), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Integer, nullable=False)  # percentage
    description = db.Column(db.Text)

    exam = db.relationship("Examination")

    def __repr__(self):
        return f"<Rubric {self.criterion} ({self.max_marks} marks, Weightage: {self.weightage}%)>"
