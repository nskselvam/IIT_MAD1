from extensions import db
import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.Integer, nullable=False)
    dept = db.Column(db.Text(), nullable=True)
    phone_no = db.Column(db.String(15), nullable=True)
    stud_number = db.Column(db.String(20), nullable=True)
    approval_status = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.now)


    def __repr__(self):
        return f"<User {self.username}>"
    