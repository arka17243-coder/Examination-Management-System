

# # def login_required(f):
# #     @wraps(f)
# #     def decorated(*a, **kw):
# #         if "user_id" not in session:
# #             flash("Please log in first.", "warning")
# #             return redirect(url_for("auth.index"))
# #         return f(*a, **kw)
# #     return decorated

# # def role_required(*roles):
# #     def wrapper(f):
# #         @wraps(f)
# #         @login_required
# #         def decorated(*a, **kw):
# #             if session.get("role") not in roles:
# #                 flash("Access denied.", "danger")
# #                 return redirect(url_for("auth.index"))
# #             return f(*a, **kw)
# #         return decorated
# #     return wrapper



# @student_bp.route("/<string:username>")
# def student_dashboard(username):
#     curr_student = User.query.filter_by(role='student' , username=username).first()
#     uid = session["user_id"]
#     # uid = session["user_id"]
#     # resent_results = Trek.query.filter(Trek.status.in_(["Open", "Approved"])).order_by(Trek.start_date).limit(6).all()
#     # my_bookings = (
#     #     db.session.query(Booking, Trek)
#     #     .join(Trek, Booking.trek_id == Trek.id)
#     #     .filter(Booking.user_id == uid, Booking.status == "Booked")
#     #     .order_by(Booking.booking_date.desc()).all()
#     # )
#     stats = {
#        "pub_exams" : Exam.query.filter(Exam.status=='Booking Open').count(),
#      "assigned_exams" :0,
#         "bookings" : 0,
#       "result":0
#     }
#     return render_template("Student/dashboard.html",uid=uid,username=username,curr_student=curr_student,stats=stats)


# # @user_bp.route("/treks")
# # @role_required("user")
# # def user_treks():
# #     query = Trek.query.filter(Trek.status.in_(["Open", "Approved"]))
# #     diff = request.args.get("difficulty", "")
# #     loc = request.args.get("location", "").strip()
# #     search = request.args.get("search", "").strip()
# #     if diff:
# #         query = query.filter_by(difficulty=diff)
# #     if loc:
# #         query = query.filter(Trek.location.ilike(f"%{loc}%"))
# #     if search:
# #         query = query.filter(db.or_(Trek.name.ilike(f"%{search}%"), Trek.location.ilike(f"%{search}%")))
# #     treks = query.order_by(Trek.start_date).all()
# #     locations = db.session.query(Trek.location).filter(Trek.status.in_(["Open", "Approved"])).distinct().order_by(Trek.location).all()
# #     return render_template("user/treks.html", treks=treks, locations=[l[0] for l in locations],
# #                            filters={"difficulty": diff, "location": loc, "search": search})


# # @user_bp.route("/treks/<int:tid>")
# # @role_required("user")
# # def user_trek_detail(tid):
# #     trek = Trek.query.get_or_404(tid)
# #     uid = session["user_id"]
# #     already_booked = Booking.query.filter_by(user_id=uid, trek_id=tid, status="Booked").first()

# #     return render_template("user/trek_detail.html", trek=trek, already_booked=bool(already_booked))

# # @user_bp.route("/treks/<int:tid>/book", methods=["POST"])
# # @role_required("user")
# # def user_book_trek(tid):
# #     trek = Trek.query.get_or_404(tid)
# #     if trek.status not in ("Open", "Approved"):
# #         flash("This trek is not available for booking.", "warning")
# #         return redirect(url_for("user.user_trek_detail", tid=tid))
# #     if trek.available_slots <= 0:
# #         flash("No slots available.", "danger")
# #         return redirect(url_for("user.user_trek_detail", tid=tid))
# #     if Booking.query.filter_by(user_id=session["user_id"], trek_id=tid, status="Booked").first():
# #         flash("You already booked this trek.", "warning")
# #         return redirect(url_for("user.user_trek_detail", tid=tid))
# #     booking = Booking(user_id=session["user_id"], trek_id=tid, status="Booked")
# #     db.session.add(booking)
# #     trek.available_slots -= 1
# #     db.session.commit()
# #     flash("Trek booked successfully!", "success")
# #     return redirect(url_for("user.user_bookings"))


# # @user_bp.route("/bookings")
# # @role_required("user")
# # def user_bookings():
# #     bookings = (
# #         db.session.query(Booking, Trek)
# #         .join(Trek, Booking.trek_id == Trek.id)
# #         .filter(Booking.user_id == session["user_id"])
# #         .order_by(Booking.booking_date.desc()).all()
# #     )
# #     return render_template("user/bookings.html", bookings=bookings)


# # @user_bp.route("/bookings/<int:bid>/cancel", methods=["POST"])
# # @role_required("user")
# # def user_cancel_booking(bid):
# #     booking = Booking.query.filter_by(id=bid, user_id=session["user_id"]).first()
# #     if booking and booking.status == "Booked":
# #         booking.status = "Cancelled"
# #         trek = Trek.query.get(booking.trek_id)
# #         trek.available_slots += 1
# #         db.session.commit()
# #         flash("Booking cancelled.", "info")
# #     return redirect(url_for("user.user_bookings"))


# # @user_bp.route("/history")
# # @role_required("user")
# # def user_history():
# #     history = (
# #         db.session.query(Booking, Trek)
# #         .join(Trek, Booking.trek_id == Trek.id)
# #         .filter(Booking.user_id == session["user_id"],
# #                 Booking.status.in_(["Completed", "Cancelled"]))
# #         .order_by(Booking.booking_date.desc()).all()
# #     )
# #     return render_template("user/history.html", history=history)


# @student_bp.route("/<string:username>/profile", methods=["GET", "POST"])
# def student_profile(username):
#     curr_student = User.query.filter_by(role='student' , username=username).first()
# #     user = User.query.get(session["user_id"])
# #     if request.method == "POST":
# #         fname = request.form["full_name"].strip()
# #         email = request.form["email"].strip()

# #         if not fname or not email:
# #             flash("Full name and email are required.", "danger")
# #             return redirect(url_for("user.user_profile"))
# #         if "@" not in email or "." not in email:
# #             flash("Invalid email format.", "danger")
# #             return redirect(url_for("user.user_profile"))

# #         existing_email = User.query.filter(User.email == email, User.id != user.id).first()
# #         if existing_email:
# #             flash("Email is already in use by another account.", "danger")
# #             return redirect(url_for("user.user_profile"))

# #         user.full_name = fname
# #         user.phone = request.form.get("phone", "").strip()
# #         user.bio = request.form.get("bio", "").strip()
# #         user.email = email
# #         db.session.commit()
# #         flash("Profile updated.", "success")
# #         return redirect(url_for("user.user_profile"))
#     return render_template("Student/profile.html", username=username,curr_student=curr_student)
# #"active": Booking.query.filter_by(user_id=uid, status="Booked").count(),
# #     "completed": Booking.query.filter_by(user_id=uid, status="Completed").count(),
from flask import Blueprint, render_template, request, redirect, url_for, flash, session,abort
from model import db, User ,Exam ,Course, Slots, Bookings, Result
from datetime import date, datetime
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from secrets import token_hex

# from flask import (
#     Blueprint,
#     render_template,
#     request,
#     redirect,
#     url_for,
#     flash,
#     session,
#     abort,
# )

# from model import db, User, Exam, Course, Slots, Bookings, Result

# from datetime import date, datetime
# from sqlalchemy import func
# from sqlalchemy.exc import IntegrityError
# from secrets import token_hex
# student_bp = Blueprint("student", __name__,url_prefix="/student")
student_bp = Blueprint("student", __name__, url_prefix="/student")


# =====================================================
# COMMON HELPER FUNCTIONS
# =====================================================


def get_student(username):

    student = User.query.filter_by(username=username, role="student").first_or_404()

   

    return student


def generate_id(prefix):

    return prefix + token_hex(9).upper()


# =====================================================
# 1. STUDENT DASHBOARD
# =====================================================


@student_bp.route("/<string:username>")
def student_dashboard(username):

    curr_student = get_student(username)

    uid = curr_student.user_id
    today = date.today()

    # Total published / booking-open examinations
    published_exams = Exam.query.filter_by(status="Booking Open").count()

    # Total student bookings
    total_bookings = Bookings.query.filter_by(student_id=uid).count()

    # Upcoming booked examinations
    upcoming_exams = (
        db.session.query(func.count(func.distinct(Bookings.exam_id)))
        .join(Slots, Bookings.slot_id == Slots.slot_id)
        .filter(
            Bookings.student_id == uid,
            Bookings.status != "Cancelled",
            Slots.exam_date >= today,
        )
        .scalar()
    )

    # Total published results
    published_results = Result.query.filter_by(
        student_id=uid, status="Published"
    ).count()

    stats = {
        "pub_exams": published_exams,
        "bookings": total_bookings,
        "assigned_exams": upcoming_exams,
        "result": published_results,
    }

    # Recent bookings
    recent_bookings = (
        Bookings.query.filter_by(student_id=uid)
        .order_by(Bookings.booked_on.desc())
        .limit(5)
        .all()
    )

    # Recent published results
    recent_results = (
        Result.query.filter_by(student_id=uid, status="Published")
        .order_by(Result.published_at.desc())
        .limit(5)
        .all()
    )

    return render_template(
        "Student/dashboard.html",
        curr_student=curr_student,
        username=username,
        stats=stats,
        recent_bookings=recent_bookings,
        recent_results=recent_results,
    )


# =====================================================
# 2. EXAMINATIONS
# =====================================================


@student_bp.route("/<string:username>/examinations")
def student_examinations(username):

    curr_student = get_student(username)

    search = request.args.get("search", "").strip()
    exam_type = request.args.get("exam_type", "").strip()

    # Only booking-open examinations
    query = Exam.query.filter_by(status="Booking Open")

    # Search by examination name
    if search:
        query = query.filter(Exam.exam_name.ilike(f"%{search}%"))

    # Filter by examination type
    if exam_type:
        query = query.filter_by(exam_type=exam_type)

    exams = query.order_by(Exam.sb_start_date).all()

    # Distinct exam types for the dropdown
    exam_types = sorted(
        {e.exam_type for e in Exam.query.filter_by(status="Booking Open").all() if e.exam_type}
    )

    # Only open slots are bookable
    available_slots = Slots.query.filter(
        Slots.status == "Booking Open", Slots.exam_date >= date.today()
    ).all()

    return render_template(
        "Student/publised_exam.html",
        curr_student=curr_student,
        exams=exams,
        available_slots=available_slots,
        search=search,
        exam_type=exam_type,
        exam_types=exam_types,
    )

@student_bp.route("/<username>/upcoming", methods=["GET"])
def student_upcoming_exams(username):
    student = get_student(username)
    now = datetime.now()

    upcoming_bookings = (
        Bookings.query
        .join(Slots, Bookings.slot_id == Slots.slot_id)
        .filter(
            Bookings.student_id == student.user_id,
            Bookings.status != "Cancelled",
            Slots.exam_date >= date.today(),
        )
        .order_by(
            Slots.exam_date.asc(),
            Slots.start_time.asc(),
        )
        .all()
    )

    return render_template(
        "Student/upcoming_exam.html",
        curr_student=student,
        upcoming_bookings=upcoming_bookings,
        now_date=now.date(),
        now_time=now.time(),
    )

# BOOK AN EXAMINATION SLOT
# =====================================================


@student_bp.route("/<string:username>/book/<string:slot_id>", methods=["POST"])
def student_book_exam(username, slot_id):

    curr_student = get_student(username)

    slot = Slots.query.get_or_404(slot_id)

    exam = Exam.query.get_or_404(slot.exam_id)

    # Check examination availability
    if exam.status != "Booking Open":

        flash("This examination is not open for booking.", "warning")

        return redirect(url_for("student.student_examinations", username=username))

    # Check slot availability
    if slot.status != "Booking Open" or slot.exam_date < date.today():
        flash("This examination slot is unavailable.", "danger")
        return redirect(url_for("student.student_examinations", username=username))

    # Check booking window
    today = date.today()

    if not (exam.sb_start_date <= today <= exam.sb_end_date):

        flash("The booking period is closed.", "warning")

        return redirect(url_for("student.student_examinations", username=username))

    # Check whether student already has an active booking
    existing_booking = Bookings.query.filter(
        Bookings.student_id == curr_student.user_id,
        Bookings.exam_id == exam.exam_id,
        Bookings.status != "Cancelled",
    ).first()

    if existing_booking:

        flash("You have already booked this examination.", "warning")

        return redirect(url_for("student.student_bookings", username=username))
    cancelled_booking = Bookings.query.filter_by(
        student_id=curr_student.user_id,
        slot_id=slot.slot_id,
        status="Cancelled",
    ).first()

    if cancelled_booking:
        cancelled_booking.status = "Booked"
        cancelled_booking.booked_on = datetime.utcnow()
        db.session.commit()
        flash("Examination re-booked successfully!", "success")
        return redirect(url_for("student.student_bookings", username=username))
    # Check available capacity
    booked_count = Bookings.query.filter(
        Bookings.slot_id == slot.slot_id, Bookings.status != "Cancelled"
    ).count()

    if booked_count >= slot.max_capacity:

        flash("This slot is already full.", "danger")

        return redirect(url_for("student.student_examinations", username=username))

    # Create booking
    booking = Bookings(
        booking_id=generate_id("B"),
        student_id=curr_student.user_id,
        exam_id=exam.exam_id,
        slot_id=slot.slot_id,
        booked_on=datetime.utcnow(),
        status="Booked",
    )

    try:

        db.session.add(booking)
        db.session.commit()

        flash("Examination booked successfully!", "success")

    except IntegrityError:

        db.session.rollback()

        flash("Booking already exists or could not be completed.", "danger")

    return redirect(url_for("student.student_bookings", username=username))

@student_bp.route("/<username>/exam/<exam_id>/slots", methods=["GET"])
def student_exam_slots(username, exam_id):

    student = get_student(username)

    exam = Exam.query.filter_by(
        exam_id=exam_id,
        status="Booking Open"
    ).first_or_404()

    slots = (
        Slots.query.filter(
            Slots.exam_id == exam_id,
            Slots.status == "Booking Open",
            Slots.exam_date >= date.today(),
        )
        .order_by(Slots.exam_date.asc(), Slots.start_time.asc())
        .all()
    )

    return render_template(
        "Student/exam_slot_book.html",
        curr_student=student,
        exam=exam,
        slots=slots
    )


# =====================================================
# 3. STUDENT BOOKINGS
# =====================================================


# @student_bp.route("/<string:username>/bookings")
# def student_bookings(username):

#     curr_student = get_student(username)

#     status_filter = request.args.get("status", "").strip()

#     query = Bookings.query.filter_by(student_id=curr_student.user_id)

#     # Filter bookings by status
#     if status_filter:

#         query = query.filter_by(status=status_filter)

#     bookings = query.order_by(Bookings.booked_on.desc()).all()

#     return render_template(
#         "Student/booking.html",
#         curr_student=curr_student,
#         bookings=bookings,
#         status_filter=status_filter,
#     )


@student_bp.route("/<username>/bookings", methods=["GET"])
def student_bookings(username):

    curr_student = get_student(username)

    # Search and status filters
    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()

    # Fetch student's bookings
    query = Bookings.query.filter_by(
        student_id=curr_student.user_id
    )

    # Filter by examination name
    if search:
        query = query.join(Bookings.exam).filter(
            Exam.exam_name.ilike(f"%{search}%")
        )

    # Filter by booking status
    if status_filter:
        query = query.filter(
            Bookings.status == status_filter
        )

    bookings = query.order_by(
        Bookings.booked_on.desc()
    ).all()

    # Booking statistics
    booking_stats = {
        "booked": Bookings.query.filter_by(
            student_id=curr_student.user_id,
            status="Booked"
        ).count(),

        "completed": Bookings.query.filter_by(
            student_id=curr_student.user_id,
            status="Completed"
        ).count(),

        "cancelled": Bookings.query.filter_by(
            student_id=curr_student.user_id,
            status="Cancelled"
        ).count(),

        "pending": Bookings.query.filter(
            Bookings.student_id == curr_student.user_id,
            Bookings.status.in_([
                "Booking Pending",
                "Evaluation Pending"
            ])
        ).count()
    }

    # Available status filters
    statuses = [
        row[0] for row in
        db.session.query(Bookings.status)
        .filter_by(student_id=curr_student.user_id)
        .distinct()
        .all()
        if row[0]
    ]

    return render_template(
        "Student/booking.html",
        curr_student=curr_student,
        bookings=bookings,
        booking_stats=booking_stats,
        statuses=statuses,
        selected_status=status_filter,
        search=search
    )

# =====================================================
# CANCEL EXAMINATION BOOKING
# =====================================================


@student_bp.route(
    "/<string:username>/bookings/<string:booking_id>/cancel", methods=["POST"]
)
def student_cancel_booking(username, booking_id):

    curr_student = get_student(username)

    booking = Bookings.query.filter_by(
        booking_id=booking_id, student_id=curr_student.user_id
    ).first_or_404()

    if booking.status == "Cancelled":

        flash("This booking is already cancelled.", "warning")

    elif booking.status not in ["Booked", "Booking Pending"]:

        flash("This booking cannot be cancelled.", "warning")

    else:

        booking.status = "Cancelled"

        db.session.commit()

        flash("Booking cancelled successfully.", "success")

    return redirect(url_for("student.student_bookings", username=username))

@student_bp.route("/<string:username>/exam/<string:booking_id>/attain", methods=["POST"])
def student_attain_exam(username, booking_id):
    curr_student = get_student(username)
    booking = Bookings.query.filter_by(
        booking_id=booking_id,
        student_id=curr_student.user_id,
    ).first_or_404()

    slot = Slots.query.get_or_404(booking.slot_id)
    now = datetime.now()

    if booking.status != "Booked":
        flash("This booking cannot be attained.", "warning")
        return redirect(url_for("student.student_upcoming_exams", username=username))

    if not (slot.exam_date == now.date() and slot.start_time <= now.time() <= slot.end_time):
        flash("You can only attain the exam between its start time and end time.", "warning")
        return redirect(url_for("student.student_upcoming_exams", username=username))

    booking.status = "Evaluation Pending"
    db.session.commit()
    flash(f"Exam {booking.exam.exam_name} attained successfully!", "success")
    return redirect(url_for("student.student_bookings", username=username))

@student_bp.route("/<string:username>/scorecard")
def student_scorecard(username):

    curr_student = get_student(username)

    results = (
        Result.query.filter_by(student_id=curr_student.user_id, status="Published")
        .order_by(Result.published_at.desc())
        .all()
    )

    # Calculate average percentage
    total_marks = sum(result.marks_obtained or 0 for result in results)

    total_max_marks = sum(result.exam.max_marks for result in results)

    average_percentage = (
        round((total_marks / total_max_marks) * 100, 2) if total_max_marks > 0 else 0
    )

    return render_template(
        "Student/scorecard.html",
        curr_student=curr_student,
        results=results,
        total_marks=total_marks,
        total_max_marks=total_max_marks,
        average_percentage=average_percentage,
    )



@student_bp.route("/<string:username>/profile", methods=["GET", "POST"])
def student_profile(username):

    curr_student = get_student(username)

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()

        email = request.form.get("email", "").strip()

        mobile_no = request.form.get("mobile_no", "").strip()

        # Validate required fields
        if not full_name or not email:

            flash("Name and email are required.", "danger")

            return redirect(url_for("student.student_profile", username=username))

        # Basic email validation
        if "@" not in email or "." not in email:

            flash("Please enter a valid email.", "danger")

            return redirect(url_for("student.student_profile", username=username))

        # Check duplicate email
        existing_email = User.query.filter(
            User.email == email, User.user_id != curr_student.user_id
        ).first()

        if existing_email:

            flash("Email is already registered.", "danger")

            return redirect(url_for("student.student_profile", username=username))

        # Update profile
        curr_student.full_name = full_name
        curr_student.email = email
        curr_student.mobile_no = mobile_no

        db.session.commit()

        flash("Profile updated successfully!", "success")

        return redirect(url_for("student.student_profile", username=username))

    return render_template(
        "Student/profile.html", curr_student=curr_student, username=username
    )

