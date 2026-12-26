from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from model import db, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/",methods=["GET","POST"])
def index():  
    return render_template("landing.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
        if request.method == 'POST':
          uname = request.form["userId"].strip()
          pwd = request.form["password"]
          user = User.query.filter_by(user_id=uname).first()
          
          if user and check_password_hash(user.password, pwd):             
            session["user_id"] = user.user_id
            session["role"] = user.role
            session["username"] = user.username
            print(f"Welcome back, {user.full_name}!")
            if user.role == "admin":
                return redirect(url_for("admin.admin_dashboard"))
            if user.role == "examiner" and user.status == "Active":
                return redirect(url_for("examiner.examiner_dashboard",username=user.username))
            elif user.role == "examiner" and (user.status == "Pending" or user.status== "" ):
                return redirect(url_for("auth.login"))
            return redirect(url_for("student.student_dashboard",username=user.username))   
        return render_template("Authentication/login.html") 
            


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
   
    if request.method == "POST":
        
        uname = request.form["userId"].strip()
        uid = uname+str(User.query.count()+1)
        pwd = request.form["password"]
        con_pwd = request.form["confirm_password"]
        email = request.form["emailId"].strip()
        full_name = request.form["fullname"].strip()
        moblieno = request.form["mobile_no"].strip()
        role = request.form["role"]     
        department=request.form['department']
        exist_user =  User.query.filter_by(user_id=uid).first()
        if exist_user:
            flash("User Id is already used , Give another User Id","danger")
            return redirect(url_for("auth.register"))
       
        if not uid or not email or not pwd or not full_name:
            flash("All required fields must be filled.", "danger")
            return redirect(url_for("auth.register"))
        if len(uid) < 3:
            flash("Username must be at least 3 characters long.", "danger")
            return redirect(url_for("auth.register"))
        if len(pwd) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return redirect(url_for("auth.register"))
        if pwd != con_pwd:
            flash("Password does not match","danger")
            return redirect(url_for("auth.register"))
        if "@" not in email or "." not in email:
            flash("Invalid email address.", "danger")
            return redirect(url_for("auth.register"))
        if User.query.filter_by(username=uid).first():
            flash("Username already taken.", "danger")
            return redirect(url_for("auth.register"))
        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "danger")
            return redirect(url_for("auth.register"))
        new_user = User(
            user_id=uid,username = uname, email=email,
            password=generate_password_hash(pwd),
            full_name=full_name, mobile_no = moblieno, role=role,department=department
        )
        db.session.add(new_user)
        db.session.commit()
        
        return redirect(url_for("auth.login"))
    return render_template("Authentication/register.html")


@auth_bp.route("/logout")
def logout():   
    return redirect(url_for("auth.index"))
