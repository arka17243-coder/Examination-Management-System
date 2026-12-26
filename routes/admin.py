from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
   
)
from werkzeug.security import generate_password_hash
from model import db, User, Course, Exam, Slots, Bookings ,Rubrics
from functools import wraps
from datetime import datetime
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/", methods=["GET", "POST"])
def admin_dashboard():

    stats = {
        "courses": Course.query.count(),
        "exam": Exam.query.count(),
        "students": User.query.filter_by(role="student").count(),
        "examiners": User.query.filter_by(role="examiner").count(),
        "bookings": Bookings.query.count(),
        "slots": Slots.query.count(),
    }
    recent_bookings = (
        db.session.query(Bookings, User, Exam, Slots)
        .join(User, Bookings.student_id == User.user_id)
        .join(Exam, Bookings.exam_id == Exam.exam_id)
        .join(Slots, Bookings.exam_id == Slots.exam_id)
        .order_by(Bookings.booked_on.desc())
        .limit(5)
        .all()
    )
    recent_exams = Exam.query.order_by(Exam.sc_start_date.desc()).limit(5).all()

    return render_template(
        "Admin/dashboard.html",
        stats=stats,
        recent_bookings=recent_bookings,
        recent_exams=recent_exams,
    )


@admin_bp.route("/courses", methods=["GET", "POST"])
def courses():
    q = request.args.get("q", "").strip()
    query = Course.query
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
            (Course.course_name.ilike(search_pattern)) | 
            (Course.course_id.ilike(search_pattern))
        )

    course = query.all()
    stat = {"tot_courses": Course.query.count()}
    
    return render_template("Admin/course.html", stat=stat, course=course, q=q)


@admin_bp.route("/courses/add", methods=["GET", "POST"])
def admin_add_courses():    
    if request.method == "POST":
        course_code = request.form["courseid"].strip()
        course_name = request.form["coursename"].strip()
        status = request.form["inputstate"]
        desc = request.form["description"].strip()   
       
        
        course = Course(
            course_id = course_code,
            course_name = course_name,
            description = desc,
            status = status          
        )
        db.session.add(course)
        db.session.commit()
        
        return redirect(url_for("admin.courses"))
    return render_template("Admin/course.html")

@admin_bp.route("/courses/<string:course_id>/edit", methods=["GET", "POST"])
def edit_course(course_id):
    stat = {"tot_courses": Course.query.count()}    
    all_courses = Course.query.all()   
    course = Course.query.filter_by(course_id=course_id).first()

    if not course:
        flash("Course not found.", "danger")
        return redirect(url_for("admin.courses"))

    if request.method == "POST":
      
        course.course_name = request.form.get("course_name")
        course.description = request.form.get("description")
        course.status = request.form.get("inputState")
        db.session.commit()
        flash("Course updated successfully!", "success")
        return redirect(url_for("admin.courses")) 
    return render_template("Admin/edit_course.html", course=course, stat=stat,all_courses=all_courses)

@admin_bp.route("/courses/<string:course_id>/delete", methods=["POST"])
def delete_course(course_id):
        course = Course.query.filter_by(course_id=course_id).first_or_404()
        db.session.delete(course)
        db.session.commit()
        return redirect(url_for("admin.courses"))



@admin_bp.route("/exam", methods=["GET", "POST"])
def exam():
    stat = {"all_exams" :Exam.query.count()}
    query= Exam.query
    q = request.args.get("q", "").strip()
    if q:
        search_pattern = f"%{q}%"
        query = query.filter(
               (Exam.exam_id.ilike(search_pattern)) | 
               (Exam.course_id.ilike(search_pattern)) |
               (Exam.exam_name.ilike(search_pattern)) |
               (Exam.exam_type.ilike(search_pattern))                  
                )
    exam = query.all() 
    courses =  Course.query.all() 
    examiners =  User.query.filter_by(role='examiner').all()   
    return render_template("Admin/exam.html",stat=stat,exam = exam,q=q,courses=courses,examiners= examiners)


@admin_bp.route("/exam/add", methods=["GET", "POST"])
def admin_add_exams():    
    if request.method == "POST":
        course_id = request.form.get("course_id")
        exam_name = request.form["examname"].strip()
        exam_type = request.form["examtype"]
        exam_maxmarks = int(request.form["maxmarks"])
        exam_duration = int(request.form["duration"])
        exam_slot_creation_start_date = datetime.strptime(request.form['scsdate'], "%Y-%m-%d").date()
        exam_slot_creation_end_date = datetime.strptime(request.form['scedate'], "%Y-%m-%d").date()
        exam_slot_booking_start_date = datetime.strptime(request.form['sbsdate'], "%Y-%m-%d").date()
        exam_slot_booking_end_date = datetime.strptime(request.form['sbedate'], "%Y-%m-%d").date()        
        status = request.form["status"]
        exam_count = Exam.query.count() 
        next_number = 2002 + exam_count
        exam_id = f"{exam_name}{next_number}"        
        examiner_id = request.form.get('examiner_id')
        new_exam = Exam (
            course_id = course_id,
            exam_id = exam_id,
            exam_name = exam_name,         
            status = status,          
            exam_type = exam_type,
            duration = exam_duration,
            max_marks = exam_maxmarks,
            sc_start_date = exam_slot_creation_start_date,
            sc_end_date = exam_slot_creation_end_date,
            sb_start_date = exam_slot_booking_start_date ,           
            sb_end_date = exam_slot_booking_end_date ,
            examiner_id = examiner_id               
        )
        db.session.add(new_exam)
        db.session.commit()
 
        return redirect(url_for("admin.exam"))
    return render_template("Admin/exam.html")


@admin_bp.route("/exam/<string:exam_id>/edit", methods=["GET", "POST"])
def edit_exam(exam_id):
    stat = {"tot_exams": Exam.query.count()}    
    all_exams = Exam.query.all()   
    curr_exam = Exam.query.filter_by(exam_id=exam_id).first()
    all_examiners = User.query.filter(User.role == 'examiner',User.user_id != curr_exam.examiner_id).all()
    if not curr_exam:        
        return redirect(url_for("admin.exam"))

    if request.method == "POST":      
        curr_exam.exam_name = request.form.get("examname").strip()
        curr_exam.exam_type = request.form.get("examtype")
        curr_exam.duration = int(request.form.get("duration"))
        curr_exam.max_marks = int(request.form.get("maxmarks"))
        curr_exam.sc_start_date = datetime.strptime(request.form['scsdate'], "%Y-%m-%d").date()
        curr_exam.sc_end_date = datetime.strptime(request.form['scedate'], "%Y-%m-%d").date()
        curr_exam.sb_start_date = datetime.strptime(request.form['sbsdate'], "%Y-%m-%d").date()
        curr_exam.sb_end_date = datetime.strptime(request.form['sbedate'], "%Y-%m-%d").date()
        curr_exam.status = request.form.get("status")
        curr_exam.examiner_id = request.form.get('examiner_id')
        db.session.commit() 
        return redirect(url_for("admin.exam")) 
    return render_template("Admin/update_exam.html", curr_exam=curr_exam, stat=stat,all_exams=all_exams,all_examiners=all_examiners)

@admin_bp.route("/exam/<string:exam_id>/delete", methods=["POST"])
def delete_exam(exam_id):
        exam = Exam.query.filter_by(exam_id=exam_id).first_or_404()
        db.session.delete(exam)
        db.session.commit()
        return redirect(url_for("admin.exam"))


@admin_bp.route("/exam/<string:exam_id>/rubrics", methods=["GET","POST"])
def rubrics(exam_id):
    query= Rubrics.query.filter_by(exam_id=exam_id)
    q = request.args.get("q", "").strip()
    if q:
            search_pattern = f"%{q}%"
            query = query.filter(                   
                   (Rubrics.rubrics_id.ilike(search_pattern)) |
                   (Rubrics.rubrics_criteria.ilike(search_pattern))                  
                    )
    rubrics = query.all()     
    return render_template("Admin/rubrics.html",exam_id=exam_id,rubrics=rubrics,q=q)
     

@admin_bp.route("/exam/rubrics/<string:exam_id>/add", methods=["GET","POST"])
def add_rubrics(exam_id):
    
     if request.method == "POST" :
        rubrics_criteria = request.form.get('criteria').strip()
        max_marks = request.form.get('maxmarks')
        weightage = float(request.form.get('weightage'))
        rubrics_description = request.form.get('rdescription').strip()
        exam_id = exam_id
        rubrics_count = Rubrics.query.filter_by(exam_id=exam_id).count() 
        next_number = 11 + rubrics_count
        rubrics_id = f"{exam_id}{next_number}"
        new_rubrics = Rubrics (rubrics_id=rubrics_id, rubrics_criteria = rubrics_criteria,rubrics_max_marks = max_marks,rubrics_weightage = weightage,description = rubrics_description,exam_id=exam_id)
        db.session.add(new_rubrics)
        db.session.commit()
        return redirect(url_for("admin.rubrics",exam_id=exam_id))
     return redirect(url_for("admin.rubrics",exam_id=exam_id))

     
    
     
@admin_bp.route("/exam/rubrics/<string:rubrics_id>/delete", methods=["POST"])
def delete_rubrics(rubrics_id):
    rubrics = Rubrics.query.filter_by(rubrics_id=rubrics_id).first_or_404()    
    db.session.delete(rubrics)
    db.session.commit()
    return redirect(url_for("admin.rubrics",exam_id= rubrics.exam_id))
    
   
@admin_bp.route("/exam/<string:exam_id>/rubrics/<string:rubrics_id>/edit", methods=['GET', 'POST'])
def edit_rubrics(exam_id, rubrics_id):
    curr_rubrics = Rubrics.query.filter_by(rubrics_id=rubrics_id, exam_id=exam_id).first()

    if not curr_rubrics:
        return redirect(url_for("admin.rubrics", exam_id=exam_id))

    all_rubrics = Rubrics.query.filter_by(exam_id=exam_id).all()

    if request.method == "POST":
        curr_rubrics.rubrics_criteria = request.form.get('criteria').strip()
        curr_rubrics.rubrics_max_marks = request.form.get('maxmarks')
        curr_rubrics.rubrics_weightage = float(request.form.get('weightage'))
        curr_rubrics.description = request.form.get('rdescription')
        db.session.commit()
        return redirect(url_for("admin.rubrics", exam_id=exam_id))

    return render_template("Admin/edit_rubrics.html", curr_rubrics=curr_rubrics, all_rubrics=all_rubrics, exam_id=exam_id)

# ──── Slots ──────────────────────────────────────────────────── 
@admin_bp.route("/slots", methods=["GET", "POST"])
def slots():
     stat = {"tot_slots" :Slots.query.count()}
     query= Slots.query
     examiners = User.query.filter(User.role=='examiner').all()
     exams = Exam.query.all()
     q = request.args.get("q", "").strip()
     if q:
             search_pattern = f"%{q}%"
             query = query.filter(
                    (Slots.exam_id.ilike(search_pattern)) | 
                    (Slots.slot_id.ilike(search_pattern)) |
                    (Slots.examiner_id.ilike(search_pattern)) |
                    (Slots.exam_date.ilike(search_pattern))                  
                     )
     slots = query.all()     
     return render_template("Admin/add_slot.html",stat=stat,slots=slots,q=q,examiners=examiners,exams=exams)

@admin_bp.route("/slots/add", methods=["GET","POST"])
def add_slots():
    slot_count = Slots.query.count()
    next_number = 1001 + slot_count
    
    if request.method == "POST":
            slot_id = f"SLT{next_number}"
            exam_id = request.form.get('exam_id')
            examiner_id = request.form['examiner']
            exam_date = datetime.strptime(request.form['examdate'], "%Y-%m-%d").date() 
            
            max_capacity = int(request.form['maxcapacity'])           
            start_time = datetime.strptime(request.form['starttime'],"%H:%M").time()
            end_time =  datetime.strptime(request.form['endtime'],"%H:%M").time()
            status = request.form['status']
            
            
            slot = Slots(
                slot_id = slot_id,
                exam_id=exam_id, examiner_id=examiner_id, exam_date = exam_date, max_capacity=max_capacity,start_time=start_time,
                end_time = end_time,status = status                
            )
            db.session.add(slot)
            db.session.commit()
           
            return redirect(url_for("admin.slots"))
    return render_template("Admin/add_slot.html") 

@admin_bp.route("/slots/<string:slot_id>/edit" , methods=["GET","POST"])
def edit_slots(slot_id):
    curr_slot = Slots.query.filter(Slots.slot_id == slot_id).first_or_404()
    stat = {"tot_slots": Slots.query.count()}
    if not curr_slot:
             return redirect(url_for("admin.slots"))
    all_slots = Slots.query.filter(Slots.exam_id==curr_slot.exam_id).all()
    examiners= User.query.filter(User.role == 'examiner').all()
    if request.method == "POST":
        examiner_id = request.form.get("examiner")
        if examiner_id:
            curr_slot.examiner_id = examiner_id

        exam_date_str = request.form.get("examdate")
        if exam_date_str:
            curr_slot.exam_date = datetime.strptime(exam_date_str, "%Y-%m-%d").date()

        max_cap_str = request.form.get("maxcapacity")
        if max_cap_str:
            curr_slot.max_capacity = int(max_cap_str)

        start_time_str = request.form.get("starttime")
        if start_time_str:
            curr_slot.start_time = datetime.strptime(start_time_str[:5], "%H:%M").time()

        end_time_str = request.form.get("endtime")
        if end_time_str:
            curr_slot.end_time = datetime.strptime(end_time_str[:5], "%H:%M").time()

        status = request.form.get("status")
        if status:
            curr_slot.status = status

        db.session.commit()
        return redirect(url_for("admin.slots"))
     
    return render_template("Admin/edit_slots.html",curr_slot=curr_slot,stat=stat,examiners=examiners,all_slots=all_slots)

@admin_bp.route("/slots/<string:slot_id>/delete" , methods=["GET","POST"])
def delete_slots(slot_id):
     slot = Slots.query.filter_by(slot_id=slot_id).first_or_404()    
     db.session.delete(slot)
     db.session.commit()
     return redirect(url_for("admin.slots"))
     
# ── Examiner ────────────────────────────────────────────────────────
@admin_bp.route("/examiners" , methods=["GET",'POST'])
def examiners():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="examiner")
    count = query.count()
    stat = {"tot_examiners" : count}
    if q:
         search_pattern = f"%{q}%"
         query = query.filter(  User.role == 'examiner' ,                 
                           (User.username.ilike(search_pattern)) |
                              (User.full_name.ilike(search_pattern))|
                              (User.user_id.ilike(search_pattern))              
                            )
    examiner  = query.all()            
    return render_template("Admin/examiners.html",stat=stat,examiner=examiner)


@admin_bp.route("/examiners/add", methods=["GET", "POST"])
def add_examiner():
    if request.method == "POST":
        uname = request.form["username"].strip()
        email = request.form["email"].strip()
        pwd = request.form["password"]
        fname = request.form["full_name"].strip()
        mobno = request.form["phone"]
        department = request.form["department"].strip()
        status = request.form['examinerstatus']
        user_id =  f"{uname}{100 +(User.query.filter_by(role="examiner").count())}"
        if User.query.filter_by(username=uname).first():           
            return redirect(url_for("admin.examiners"))
        if User.query.filter_by(email=email).first():            
            return redirect(url_for("admin.examiners"))
        examiner = User(
            user_id = user_id,
            username=uname, email=email,
            password=generate_password_hash(pwd),
            full_name=fname,
            mobile_no = mobno,
            role="examiner",
            status = status,
            department= department
        )
        db.session.add(examiner)
        db.session.commit()
       
        return redirect(url_for("admin.examiners"))
    return render_template("Admin/examiners.html")





@admin_bp.route("/examiners/<string:examiner_id>/remove", methods=["POST"])
def remove_examiner(examiner_id):
    examiner = User.query.filter_by(user_id=examiner_id, role="examiner").first_or_404()     
    db.session.delete(examiner)
    db.session.commit()    
    return redirect(url_for("admin.examiners"))


@admin_bp.route("/examiners/<string:examiner_id>/toggle", methods=["POST"])
def toggle_examiner(examiner_id):
    examiner = User.query.filter_by(user_id=examiner_id,role='examiner').first()
    examiner.status = "Active"     
    db.session.commit()
    return redirect(url_for("admin.examiners"))

@admin_bp.route("/examiners/<string:examiner_id>/edit", methods=["GET","POST"])
def edit_examiner(examiner_id):
    curr_examiner = User.query.filter_by(user_id=examiner_id, role="examiner").first()
    query = User.query.filter_by(role="examiner")
    stat = {"tot_examiners": query.count() }    
    all_examiners = query.all()
    if not curr_examiner:      
        return redirect(url_for("admin.examiners"))

    if request.method == "POST":
          curr_examiner.email = request.form['email'].strip()
          curr_examiner.mob_no = request.form['phone']
          curr_examiner.department = request.form['department'].strip()
          curr_examiner.status = request.form.get('examinerstatus')
          db.session.commit()
          return redirect(url_for("admin.examiners"))
    return render_template('Admin/edit_examiner.html',stat=stat,all_examiners=all_examiners,curr_examiner=curr_examiner)



# # ── Bookings ─────────────────────────────────────────────────────────
@admin_bp.route("/bookings")
def bookings():














    return render_template("Admin/bookings.html")


# # ── Students ─────────────────────────────────────────────────────────
@admin_bp.route("/students")
def student():
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role="student")
    count = query.count()
    stat = {"tot_students" : count}
    if q:
             search_pattern = f"%{q}%"
             query = query.filter(  User.role == 'student' ,                 
                               (User.username.ilike(search_pattern)) |
                               (User.user_id.ilike(search_pattern)) |
                                  (User.full_name.ilike(search_pattern))|
                                  (User.email.ilike(search_pattern))              
                                )
    student  = query.all()           
    return render_template("Admin/students.html",stat=stat,q=q,student=student)

#     q = request.args.get("q", "").strip()
#     query = db.session.query(Booking, User, Trek).join(User, Booking.user_id == User.id).join(Trek, Booking.trek_id == Trek.id)
#     if q:
#         filters = [User.full_name.ilike(f"%{q}%"), User.username.ilike(f"%{q}%"), Trek.name.ilike(f"%{q}%")]
#         if q.isdigit():
#             filters.append(Booking.id == int(q))
#         query = query.filter(db.or_(*filters))
#     bookings = query.all()




