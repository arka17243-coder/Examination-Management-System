
# from flask_sqlalchemy import SQLAlchemy
# from flask_login import UserMixin
# from datetime import datetime
# db = SQLAlchemy()


# class User(UserMixin, db.Model):
#     __tablename__ = "users"

#     user_id = db.Column(db.String(20), primary_key=True)
#     username = db.Column(db.String(80), unique=True, nullable=False)
#     email = db.Column(db.String(120), unique=True, nullable=True)
#     password = db.Column(db.String(256), nullable=False)
#     full_name = db.Column(db.String(120), nullable=False)
#     mobile_no = db.Column(db.String(20), default="")
#     role = db.Column(db.String(10), nullable=False, default="user")  
#     status = db.Column(db.String(15), nullable=False, default="Pending")  # active, blacklisted
#     department = db.Column(db.String(15),nullable=True)
# #  created_at = db.Column(db.DateTime, default=datetime.utcnow)

#     # Relationships
   

#     def __repr__(self):
#         return f"<User {self.username}>"

# class Course(db.Model):
#     __tablename__ = "courses"

#     course_id = db.Column(db.String(20),primary_key=True)
#     course_code = db.Column(db.String(80),primary_key=True)
#     course_name = db.Column(db.String(80),unique=True,nullable=False)
#     Description = db.Column(db.String(120),unique=True)
#     status = db.Column(db.String(15), nullable=False, default="Pending") 
    
#     def __repr__(self):
#         return f"<Course {self.course_code}>"

# class Exam(db.Model):
#      __tablename__ = "exams"
#      exam_id = db.Column(db.String(20),primary_key=True)
#      exam_name=db.Column(db.String(50),nullable=False,default="demo")
#      exam_type=db.Column(db.String(20),nullable=False,default='demo')
#      duration=db.Column(db.Numeric(15),nullable=False,default=10)
#      max_marks=db.Column(db.Numeric(3),nullable=False,default=100)
#      sc_start_date=db.Column(db.Date,nullable=False)
#      sc_end_date=db.Column(db.Date,nullable=False)
#      sb_start_date=db.Column(db.Date,nullable=False)
#      sb_end_date=db.Column(db.Date,nullable=False)   
#      status = db.Column(db.String(15), nullable=False, default="Slot Creation") 
#      def __repr__(self):
#          return f"<Exam {self.exam_id}>"


# class Rubrics(db.Model):
#     __tablename__ = "rubrics"

#     rubrics_id = db.Column(db.String(10),primary_key=True)
#     rubrics_criteria = db.Column(db.String(100),unique=True,nullable=True)
#     rubrics_weightage = db.Column(db.Numeric(50),unique=False,nullable=True)
#     description = db.Column(db.String(100),unique=False,nullable=True)

#     def __repr__(self):
#              return f"<Rubrics {self.rubrics_id}>"

# class Slots(db.Model):
#      __tablename__ = "slots"
#      slot_id = db.Column(db.String(10),primary_key=True)
#      exam_date = db.Column(db.Date,unique=True,nullable=True)
#      max_capacity = db.Column(db.Numeric(10),unique=False,nullable=True)
#      start_time = db.Column(db.Time,unique=True,nullable=True)
#      end_time = db.Column(db.Time,unique=True,nullable=True)
#      status = db.Column(db.String(15), nullable=False, default="Booking Completed") 

#      def __repr__(self):
#           return f"<Slots  {self.slot_id}>"
# class Bookings(db.Model):
#      __tablename__ = "bookings"

#      booking_id = db.Column(db.String(20),primary_key=True)
#      booked_on = db.Column(db.DateTime,unique=True)
#      status = db.Column(db.String(15), nullable=False, default="Booking Pending")

#      def __repr__(self):
#           return f"<Bookings {self.booking_id}>"


from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


# Additional Table: Links Students to Courses (Many-to-Many)

class User(UserMixin, db.Model):
    __tablename__ = "users"

    user_id = db.Column(db.String(20), primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    mobile_no = db.Column(db.String(20), default="")
    role = db.Column(db.String(15), nullable=False, default="Student")  # Admin, Examiner, Student
    status = db.Column(db.String(15), nullable=False, default="Pending")  # active, blacklisted,pending
    department = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
  

    # Required by Flask-Login since primary key is 'user_id' instead of 'id'
    def get_id(self):
        return str(self.user_id)

    # Relationships
    assigned_exams = db.relationship("Exam", back_populates="examiner")

    assigned_slots = db.relationship(
        "Slots", back_populates="examiner", foreign_keys="Slots.examiner_id"
    )
    bookings = db.relationship(
        "Bookings", back_populates="student", foreign_keys="Bookings.student_id"
    )
  

    def __repr__(self):
        return f"<User {self.full_name}>"




class Course(db.Model):
    __tablename__ = "courses"

    course_id = db.Column(db.String(20), primary_key=True) 
    course_name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(15), nullable=False, default="Pending")

    # Relationships
    exams = db.relationship("Exam", back_populates="course", cascade="all, delete-orphan")
   

    def __repr__(self):
        return f"<Course {self.course_id}>"


class Exam(db.Model):
    __tablename__ = "exams"

    exam_id = db.Column(db.String(20), primary_key=True)
    course_id = db.Column(db.String(20), db.ForeignKey("courses.course_id", ondelete="CASCADE"), nullable=False)
    exam_name = db.Column(db.String(50), nullable=False, default="demo")
    exam_type = db.Column(db.String(20), nullable=False, default="demo")
    duration = db.Column(db.Integer, nullable=False, default=10)
    max_marks = db.Column(db.Integer, nullable=False, default=100)
    sc_start_date = db.Column(db.Date, nullable=False)
    sc_end_date = db.Column(db.Date, nullable=False)
    sb_start_date = db.Column(db.Date, nullable=False)
    sb_end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Slot Creation")
    examiner_id = db.Column(db.String(20), db.ForeignKey("users.user_id", ondelete="SET NULL"), nullable=True)

    # Relationships
    course = db.relationship("Course", back_populates="exams")
    examiner = db.relationship("User", back_populates="assigned_exams")
    rubrics = db.relationship("Rubrics", back_populates="exam", cascade="all, delete-orphan")
    slots = db.relationship("Slots", back_populates="exam", cascade="all, delete-orphan")
    bookings = db.relationship("Bookings",backref="exam",lazy=True)
    def __repr__(self):
        return f"<Exam {self.exam_id}>"


class Rubrics(db.Model):
    __tablename__ = "rubrics"

    rubrics_id = db.Column(db.String(20), primary_key=True)
    exam_id = db.Column(db.String(20), db.ForeignKey("exams.exam_id", ondelete="CASCADE"), nullable=False)
    rubrics_max_marks = db.Column(db.Integer, nullable=False, default=100)
    rubrics_criteria = db.Column(db.String(100), nullable=False)
    rubrics_weightage = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=False)

    # Relationships
    exam = db.relationship("Exam", back_populates="rubrics")

    def __repr__(self):
        return f"<Rubrics {self.rubrics_id}>"


class Slots(db.Model):
    __tablename__ = "slots"

    slot_id = db.Column(db.String(20), primary_key=True)
    exam_id = db.Column(db.String(20), db.ForeignKey("exams.exam_id", ondelete="CASCADE"), nullable=False)
    examiner_id = db.Column(db.String(20), db.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False)
    exam_date = db.Column(db.Date, nullable=False)
    max_capacity = db.Column(db.Integer, nullable=False, default=1)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Open")

    # Relationships
    exam = db.relationship("Exam", back_populates="slots")
    examiner = db.relationship("User", back_populates="assigned_slots", foreign_keys=[examiner_id])
    bookings = db.relationship("Bookings", back_populates="slot", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Slots {self.slot_id}>"


class Bookings(db.Model):
    __tablename__ = "bookings"

    booking_id = db.Column(db.String(20), primary_key=True)
    student_id = db.Column(db.String(20), db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    slot_id = db.Column(db.String(20), db.ForeignKey("slots.slot_id", ondelete="CASCADE"), nullable=False)
    booked_on = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Booking Pending")
    exam_id = db.Column(db.String(20), db.ForeignKey("exams.exam_id", ondelete="CASCADE"), nullable=False)
    # Relationships
    student = db.relationship("User", back_populates="bookings", foreign_keys=[student_id])
    slot = db.relationship("Slots", back_populates="bookings")
    
    __table_args__ = (
        db.UniqueConstraint("student_id", "slot_id", name="uq_student_slot_booking"),
    )

    def __repr__(self):
        return f"<Bookings {self.booking_id}>"


    
class Result(db.Model):
    __tablename__ = "results"

    result_id = db.Column(db.String(20), primary_key=True)

    booking_id = db.Column(db.String(20),db.ForeignKey("bookings.booking_id", ondelete="CASCADE"),nullable=False,unique=True)
    student_id = db.Column(db.String(20),db.ForeignKey("users.user_id", ondelete="CASCADE"),nullable=False)
    exam_id = db.Column(db.String(20),db.ForeignKey("exams.exam_id", ondelete="CASCADE"),nullable=False)
    marks_obtained = db.Column(db.Float, nullable=True)
    status = db.Column(db.String(20),nullable=False,default="Draft")
    feedback = db.Column(db.String(255), nullable=True)
    published_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    student = db.relationship("User", foreign_keys=[student_id])
    exam = db.relationship("Exam")
    booking = db.relationship("Bookings")

    def __repr__(self):
        return f"<Result {self.result_id}>"

