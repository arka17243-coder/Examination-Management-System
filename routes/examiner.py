# from flask import Blueprint, render_template, request, redirect, url_for, flash, session
# from model import db, User ,Exam, Course , Bookings , Slots
# from functools import wraps

# examiner_bp = Blueprint("examiner", __name__, url_prefix="/examiner")


# @examiner_bp.route("/<string:username>")
# def examiner_dashboard(username):
#     curr_examiner = User.query.filter_by(role='examiner' , username=username).first()
#     stats = {
#        "assigned_exams" : Exam.query.filter( Exam.examiner_id == curr_examiner.user_id).count(),
#         "bookings": Bookings.query.count(),
#          "slots": Slots.query.count(),
#          "evaluations" : 0
#     }


    
#     return render_template("Examiner/dashboard.html",username=username,stats=stats,curr_examiner=curr_examiner)

# @examiner_bp.route("/<string:username>/exams")
# def add_exam_slot(username):
#     curr_examiner = User.query.filter_by(role='examiner' , username=username).first()
#     return render_template("Examiner/add_exam_slot.html",curr_examiner=curr_examiner)

# @examiner_bp.route("/<string:username>/bookings")
# def bookings(username):
#    curr_examiner = User.query.filter_by(role='examiner' , username=username).first()
#    return render_template("Examiner/bookings.html",curr_examiner=curr_examiner)


# @examiner_bp.route("/<string:username>/slot")
# def slots(username):
#     curr_examiner = User.query.filter_by(role='examiner' , username=username).first()
#     return render_template("Examiner/slots.html",curr_examiner=curr_examiner)



# @examiner_bp.route("/<string:username>/evaluation")
# def evaluations(username):
#     curr_examiner = User.query.filter_by(role='examiner' , username=username).first()
#     return render_template("Examiner/evaluation.html",curr_examiner=curr_examiner)




# @examiner_bp.route("/<string:username>/profile")
# def profile(username):
#     curr_examiner = User.query.filter_by(role='examiner' , username=username).first()
#     return render_template("Examiner/profile.html",curr_examiner=curr_examiner)








from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from model import db, User, Exam, Course, Bookings, Slots, Result, Rubrics
from functools import wraps
from datetime import datetime

examiner_bp = Blueprint("examiner", __name__, url_prefix="/examiner")


# ── Dashboard ────────────────────────────────────────────────────────
@examiner_bp.route("/<string:username>")
def examiner_dashboard(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    bookings_count = (
        Bookings.query.join(Slots, Bookings.slot_id == Slots.slot_id)
        .filter(Slots.examiner_id == curr_examiner.user_id)
        .count()
    )
    evaluated_count = (
        Result.query.join(Bookings, Result.booking_id == Bookings.booking_id)
        .join(Slots, Bookings.slot_id == Slots.slot_id)
        .filter(Slots.examiner_id == curr_examiner.user_id, Result.status == "Published")
        .count()
    )

    stats = {
        "assigned_exams": Exam.query.filter(Exam.examiner_id == curr_examiner.user_id).count(),
        "bookings": bookings_count,
        "slots": Slots.query.filter_by(examiner_id=curr_examiner.user_id).count(),
        "evaluations": max(bookings_count - evaluated_count, 0),
    }

    upcoming_slots = (
        Slots.query.filter_by(examiner_id=curr_examiner.user_id)
        .order_by(Slots.exam_date.asc())
        .limit(5)
        .all()
    )

    return render_template(
        "Examiner/dashboard.html",
        username=username,
        stats=stats,
        curr_examiner=curr_examiner,
        upcoming_slots=upcoming_slots,
    )


# ── Assigned Examinations ────────────────────────────────────────────
@examiner_bp.route("/<string:username>/exams", methods=["GET", "POST"])
def add_exam_slot(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:       
        return redirect(url_for("auth.login"))

    q = request.args.get("q", "").strip()
    query = Exam.query.filter_by(examiner_id=curr_examiner.user_id)
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
            (Exam.exam_id.ilike(search_pattern))
            | (Exam.course_id.ilike(search_pattern))
            | (Exam.exam_name.ilike(search_pattern))
            | (Exam.exam_type.ilike(search_pattern))
        )
    assigned_exams = query.all()

    return render_template(
        "Examiner/add_exam_slot.html",
        curr_examiner=curr_examiner,
        assigned_exams=assigned_exams,
        q=q,
    )


# ── Bookings ─────────────────────────────────────────────────────────
@examiner_bp.route("/<string:username>/bookings")
def bookings(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    q = request.args.get("q", "").strip()
    query = (
        db.session.query(Bookings, User, Exam, Slots)
        .join(User, Bookings.student_id == User.user_id)
        .join(Exam, Bookings.exam_id == Exam.exam_id)
        .join(Slots, Bookings.slot_id == Slots.slot_id)
        .filter(Slots.examiner_id == curr_examiner.user_id)
    )
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
            (Bookings.booking_id.ilike(search_pattern))
            | (User.full_name.ilike(search_pattern))
            | (User.username.ilike(search_pattern))
            | (Exam.exam_name.ilike(search_pattern))
            | (Bookings.slot_id.ilike(search_pattern))
        )
    student_bookings = query.order_by(Bookings.booked_on.desc()).all()

    return render_template(
        "Examiner/bookings.html",
        curr_examiner=curr_examiner,
        student_bookings=student_bookings,
        q=q,
    )


# ── Slots ────────────────────────────────────────────────────────────
@examiner_bp.route("/<string:username>/slot", methods=["GET", "POST"])
def slots(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    q = request.args.get("q", "").strip()
    query = Slots.query.filter_by(examiner_id=curr_examiner.user_id)
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
            (Slots.slot_id.ilike(search_pattern))
            | (Slots.exam_id.ilike(search_pattern))
            | (Slots.status.ilike(search_pattern))
        )
    all_slots = query.order_by(Slots.exam_date.asc()).all()
    assigned_exams = Exam.query.filter_by(examiner_id=curr_examiner.user_id).all()

    return render_template(
        "Examiner/slots.html",
        curr_examiner=curr_examiner,
        all_slots=all_slots,
        assigned_exams=assigned_exams,
        q=q,
    )


@examiner_bp.route("/<string:username>/slot/add", methods=["GET", "POST"])
def add_slot(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        exam_id = request.form.get("exam_id")
        exam_date = datetime.strptime(request.form["examdate"], "%Y-%m-%d").date()
        max_capacity = int(request.form["maxcapacity"])
        start_time = datetime.strptime(request.form["starttime"], "%H:%M").time()
        end_time = datetime.strptime(request.form["endtime"], "%H:%M").time()
        status = request.form.get("status", "Booking Opened")

        slot_count = Slots.query.count()
        next_number = 1001 + slot_count
        slot_id = f"SLT{next_number}"

        new_slot = Slots(
            slot_id=slot_id,
            exam_id=exam_id,
            examiner_id=curr_examiner.user_id,
            exam_date=exam_date,
            max_capacity=max_capacity,
            start_time=start_time,
            end_time=end_time,
            status=status,
        )
        db.session.add(new_slot)
        db.session.commit()
        flash("Slot created successfully!", "success")
        return redirect(url_for("examiner.slots", username=username))

    return redirect(url_for("examiner.slots", username=username))


@examiner_bp.route("/<string:username>/slot/<string:slot_id>/edit", methods=["GET", "POST"])
def edit_exam_slot(username, slot_id):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    curr_slot = Slots.query.filter_by(slot_id=slot_id, examiner_id=curr_examiner.user_id).first()
    if not curr_slot:
        flash("Slot not found.", "danger")
        return redirect(url_for("examiner.slots", username=username))

    all_slots = Slots.query.filter_by(examiner_id=curr_examiner.user_id).all()
    if request.method == "POST":
        curr_slot.exam_date = datetime.strptime(request.form["examdate"], "%Y-%m-%d").date()
        curr_slot.max_capacity = int(request.form["maxcapacity"])
        curr_slot.start_time = datetime.strptime(request.form["starttime"], "%H:%M").time()
        curr_slot.end_time = datetime.strptime(request.form["endtime"], "%H:%M").time()
        curr_slot.status = request.form.get("status", curr_slot.status)
        db.session.commit()
        flash("Slot updated successfully!", "success")
        return redirect(url_for("examiner.slots", username=username))

    return render_template(
        "Examiner/edit_exam_slot.html",
        curr_examiner=curr_examiner,
        curr_slot=curr_slot,
        all_slots=all_slots,
    )


@examiner_bp.route("/<string:username>/slot/<string:slot_id>/delete", methods=["POST"])
def delete_slot(username, slot_id):
    slot = Slots.query.filter_by(slot_id=slot_id).first_or_404()
    db.session.delete(slot)
    db.session.commit()
    flash("Slot deleted successfully!", "success")
    return redirect(url_for("examiner.slots", username=username))


# ── Evaluations ──────────────────────────────────────────────────────
# ── Evaluations (Single Page with Rubrics) ───────────────────────────
@examiner_bp.route("/<string:username>/evaluation", methods=["GET", "POST"])
def evaluations(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        booking_id = request.form.get("booking_id", "").strip()
        feedback = request.form.get("feedback", "").strip()
        status = request.form.get("status", "Draft").strip()

        booking = (
            Bookings.query.join(Slots, Bookings.slot_id == Slots.slot_id)
            .filter(Bookings.booking_id == booking_id, Slots.examiner_id == curr_examiner.user_id)
            .first()
        )
        if booking:
            exam = Exam.query.get(booking.exam_id)
            rubrics = Rubrics.query.filter_by(exam_id=booking.exam_id).all()

            if rubrics:
                total_marks = 0.0
                for r in rubrics:
                    score_str = request.form.get(f"rubric_score_{r.rubrics_id}", "").strip()
                    if score_str:
                        score = float(score_str)
                        score = min(max(score, 0.0), float(r.rubrics_max_marks))
                        if r.rubrics_max_marks and r.rubrics_weightage:
                            total_marks += (score / float(r.rubrics_max_marks)) * float(r.rubrics_weightage)
                        else:
                            total_marks += score
                marks_obtained = min(round(total_marks, 2), float(exam.max_marks))
            else:
                marks_str = request.form.get("marks_obtained", "").strip()
                marks_obtained = float(marks_str) if marks_str else None

            result = Result.query.filter_by(booking_id=booking.booking_id).first()
            if not result:
                next_number = 1001 + Result.query.count()
                result = Result(
                    result_id=f"RES{next_number}",
                    booking_id=booking.booking_id,
                    student_id=booking.student_id,
                    exam_id=booking.exam_id,
                )
                db.session.add(result)

            result.marks_obtained = marks_obtained
            result.feedback = feedback
            result.status = status
            if status == "Published":
                result.published_at = datetime.utcnow()
                booking.status = "Evaluated"

            db.session.commit()
            flash(f"Evaluation saved for {booking.student.full_name} (Total: {marks_obtained}).", "success")

        return redirect(url_for("examiner.evaluations", username=username))

    q = request.args.get("q", "").strip()
    query = (
        db.session.query(Bookings, User, Exam, Slots)
        .join(User, Bookings.student_id == User.user_id)
        .join(Exam, Bookings.exam_id == Exam.exam_id)
        .join(Slots, Bookings.slot_id == Slots.slot_id)
        .filter(Slots.examiner_id == curr_examiner.user_id)
    )
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
            (Bookings.booking_id.ilike(search_pattern))
            | (User.full_name.ilike(search_pattern))
            | (Exam.exam_name.ilike(search_pattern))
            | (Exam.exam_id.ilike(search_pattern))
        )

    all_bookings = query.order_by(Bookings.booked_on.desc()).all()
    booking_ids = [b.booking_id for b, _, _, _ in all_bookings]
    exam_ids = list({e.exam_id for _, _, e, _ in all_bookings})

    results_map = (
        {r.booking_id: r for r in Result.query.filter(Result.booking_id.in_(booking_ids)).all()}
        if booking_ids
        else {}
    )
    rubrics_map = {
        eid: Rubrics.query.filter_by(exam_id=eid).all()
        for eid in exam_ids
    }

    return render_template(
        "Examiner/evaluation.html",
        curr_examiner=curr_examiner,
        all_bookings=all_bookings,
        results_map=results_map,
        rubrics_map=rubrics_map,
        q=q,
    )
# ── Profile ──────────────────────────────────────────────────────────
@examiner_bp.route("/<string:username>/profile", methods=["GET", "POST"])
def profile(username):
    curr_examiner = User.query.filter_by(role="examiner", username=username).first()
    if not curr_examiner:
        flash("Examiner not found.", "danger")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        curr_examiner.full_name = request.form.get("full_name", curr_examiner.full_name).strip()
        curr_examiner.email = request.form.get("email", curr_examiner.email).strip()
        curr_examiner.mobile_no = request.form.get("phone", curr_examiner.mobile_no).strip()
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        if password:
            if password == confirm_password:
                curr_examiner.password = generate_password_hash(password)
            else:
                flash("Passwords do not match.", "danger")
                return redirect(url_for("examiner.profile", username=username))
        db.session.commit()
        flash("Profile updated successfully!", "success")
        return redirect(url_for("examiner.profile", username=username))

    return render_template(
        "Examiner/profile.html",
        curr_examiner=curr_examiner,
        username=curr_examiner.username,
        examiner=curr_examiner.full_name,
        Department=curr_examiner.department or "",
    )