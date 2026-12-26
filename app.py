from flask import Flask, g, session
from werkzeug.security import generate_password_hash
from model import db, User, Course, Exam, Slots, Bookings, Rubrics
from routes import auth_bp, admin_bp, examiner_bp, student_bp
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

if os.environ.get("VERCEL"):
    INSTANCE_DIR = "/tmp/instance"
else:
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

os.makedirs(INSTANCE_DIR, exist_ok=True)

app = Flask(__name__, instance_path=INSTANCE_DIR)

# Config
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "exam-secret-key-2026")

# Use Vercel Postgres (Neon) if available, otherwise local SQLite
database_url = os.environ.get("POSTGRES_URL") or os.environ.get("DATABASE_URL")
if database_url:
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    # Prevents dropped connections in Vercel serverless functions
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(INSTANCE_DIR, "ems.db")

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── Database ─────────────────────────────────────────────────────────
db.init_app(app)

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
