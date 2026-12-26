from flask import Flask,  g,session
from werkzeug.security import generate_password_hash
from model import db, User ,Course,Exam,Slots,Bookings,Rubrics
from routes import auth_bp,admin_bp,examiner_bp,student_bp
import os

app = Flask(__name__)

# Config
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "exam-secret-key-2026")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "instance", "ems.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── Database ─────────────────────────────────────────────────────────
os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)
db.init_app(app)

with app.app_context():
   with app.app_context():
    db.create_all()
    if not User.query.filter_by(role="admin").first():
        admin = User(
            user_id="admin11",
            username="admin",
            email="admin@exam.com",
            password=generate_password_hash("admin123"),
            full_name="System Administrator",
            mobile_no="9999999999",
            role="admin",
            status="Active"
        )
        db.session.add(admin)
        db.session.commit()

# ── Blueprints ───────────────────────────────────────────────────────
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(examiner_bp)
app.register_blueprint(student_bp)
# app.register_blueprint(api_bp)

# ── Global before-request ────────────────────────────────────────────

# ── Run ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, port=5000)
