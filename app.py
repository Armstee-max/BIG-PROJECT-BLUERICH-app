import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import secrets
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
from uuid import uuid4
from datetime import datetime, timezone, timedelta, time 
from zoneinfo import ZoneInfo
from sqlalchemy import event, UniqueConstraint
from decimal import Decimal, InvalidOperation
from apscheduler.schedulers.background import BackgroundScheduler
from math import radians, sin, cos, sqrt, atan2, isfinite
from dotenv import load_dotenv
from pywebpush import webpush, WebPushException


app = Flask(__name__)
app.config["SECRET_KEY"] = "your-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///bluerich.db"

app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_image(filename):
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS
    )


db = SQLAlchemy(app)
migrate = Migrate(app, db)


scheduler = BackgroundScheduler(timezone=ZoneInfo("Africa/Lagos"))

load_dotenv()

VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY")
VAPID_PRIVATE_KEY_PATH = os.getenv("VAPID_PRIVATE_KEY_PATH")
VAPID_CLAIMS_EMAIL = os.getenv("VAPID_CLAIMS_EMAIL")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    profile = db.relationship("Profile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    stock_movements = db.relationship("StockMovements", back_populates="user")
    expenses = db.relationship("Expense", back_populates="user")
    shifts = db.relationship("Shift", back_populates="user", foreign_keys="Shift.user_id")
    shift_history = db.relationship("ShiftHistory", back_populates="staff", foreign_keys="ShiftHistory.user_id")
    attendance = db.relationship("Attendance", back_populates="user", foreign_keys="Attendance.user_id")
    verified_attendances = db.relationship("Attendance", foreign_keys="Attendance.verified_by")
    notifications = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    push_subscriptions = db.relationship("PushSubscription", back_populates="user", cascade="all, delete-orphan")


class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    about = db.Column(db.Text)
    profile_pic = db.Column(db.String(255))
    user = db.relationship("User", back_populates="profile")


class Products(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    cat = db.Column(db.String(20), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    stock_movements = db.relationship("StockMovements", back_populates="product")
    sale_items = db.relationship("SaleItem", back_populates="product")
    expenses = db.relationship("Expense", back_populates="product")


class StockMovements(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    old_quantity = db.Column(db.Integer, nullable=False)
    new_quantity = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(500), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    product = db.relationship("Products", back_populates="stock_movements")
    user = db.relationship("User", back_populates="stock_movements")
    movement_type = db.Column(db.String(20), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)
    user_name = db.Column(db.String(100), nullable=False)


class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    seller_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    seller_name = db.Column(db.String(100), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(30), nullable=False)
    date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    items = db.relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")


class SaleItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sale_id = db.Column(db.Integer, db.ForeignKey("sale.id", ondelete="CASCADE"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    product_name = db.Column(db.String(200), nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Numeric(10, 2), nullable=False)
    sale = db.relationship("Sale", back_populates="items")
    product = db.relationship("Products", back_populates="sale_items")


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id", ondelete="SET NULL"), nullable=True)
    item = db.Column(db.String(200))
    type = db.Column(db.String(20))
    amount = db.Column(db.Numeric(10, 2))
    quantity = db.Column(db.Integer, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    user_email = db.Column(db.String(120))
    user_name = db.Column(db.String(100))
    date = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    user = db.relationship("User", back_populates="expenses")
    product = db.relationship("Products", back_populates="expenses")


class Shift(db.Model):
    __table_args__ = (
        UniqueConstraint("user_id", "shift_date", name="unique_staff_shift_per_day"),
    )    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    shift_date = db.Column(db.Date, nullable=False)
    shift_type = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    user = db.relationship("User", back_populates="shifts", foreign_keys=[user_id])
    creator = db.relationship("User", foreign_keys=[created_by])
    attendance = db.relationship("Attendance", back_populates="shift", uselist=False, cascade="all, delete-orphan")


class ShiftHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    previous_shift = db.Column(db.String(20), nullable=False)
    new_shift = db.Column(db.String(20), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    change_type = db.Column(db.String(20), nullable=False)
    changed_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    previous_shift_date = db.Column(db.Date, nullable=False)   
    new_shift_date = db.Column(db.Date, nullable=False)
    previous_start_time = db.Column(db.Time, nullable=False)
    previous_end_time = db.Column(db.Time, nullable=False)
    new_start_time = db.Column(db.Time, nullable=False)
    new_end_time = db.Column(db.Time, nullable=False)
    staff = db.relationship("User", back_populates="shift_history", foreign_keys=[user_id])
    changer = db.relationship("User", foreign_keys=[changed_by])  


class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    shift_id = db.Column(db.Integer, db.ForeignKey("shift.id", ondelete="CASCADE"), nullable=False, unique=True)
    status = db.Column(db.String(20), nullable=False)
    method = db.Column(db.String(20), nullable=False)
    checked_in_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    location_verified = db.Column(db.Boolean, default=False, nullable=False)
    verified_by = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    user = db.relationship("User", back_populates="attendance", foreign_keys=[user_id])
    shift = db.relationship("Shift", back_populates="attendance")
    verifier = db.relationship("User", foreign_keys=[verified_by])


class AttendanceCode(db.Model):
    __table_args__ = (
        UniqueConstraint("shift_date", "shift_type", name="unique_attendance_code_per_shift"),
    )
    id = db.Column(db.Integer, primary_key=True)
    shift_date = db.Column(db.Date, nullable=False)
    shift_type = db.Column(db.String(20), nullable=False)
    code_hash = db.Column(db.String(255), nullable=False)
    generated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)
    used_at = db.Column(db.DateTime(timezone=True), nullable=True)
    revoked = db.Column(db.Boolean, default=False, nullable=False)


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    notification_type = db.Column(db.String(50), nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    link = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    user = db.relationship("User", back_populates="notifications")


class PushSubscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    endpoint = db.Column(db.Text, nullable=False, unique=True)
    p256dh = db.Column(db.String(255), nullable=False)
    auth = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    user = db.relationship("User", back_populates="push_subscriptions")


def generate_attendance_code():
    code = f"{secrets.randbelow(1000000):06d}"
    code_hash = generate_password_hash(code)
    return code, code_hash

def create_notification(user_id, title, message, notification_type, link=None):
    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link
    )

    db.session.add(notification)
    return notification


def send_push_notification(user_id, title, message, link=None, notification_type=None):
    subscriptions = PushSubscription.query.filter_by(user_id=user_id).all()

    if notification_type == "attendance_code":
        message = "A new attendance code has been generated. Open BLUERICH to view it."

    payload = {
        "title": title,
        "body": message,
        "url": link or "/"
    }

    for subscription in subscriptions:
        try:
            webpush(
                subscription_info={
                    "endpoint": subscription.endpoint,
                    "keys": {
                        "p256dh": subscription.p256dh,
                        "auth": subscription.auth
                    }
                },
                data=json.dumps(payload),
                vapid_private_key=VAPID_PRIVATE_KEY_PATH,
                vapid_claims={
                    "sub": VAPID_CLAIMS_EMAIL
                }
            )

        except WebPushException as error:
            response = error.response

            if response is not None and response.status_code in [404, 410]:
                db.session.delete(subscription)
                continue

            app.logger.error(
                "Push notification failed: %s",
                error
            )

        except Exception:
            app.logger.exception("Unexpected push notification error")


def create_attendance_code(shift_date, shift_type):
    existing_code = AttendanceCode.query.filter_by(shift_date=shift_date, shift_type=shift_type).first()
    if existing_code:
        return None

    code, code_hash = generate_attendance_code()

    if shift_date.weekday() == 6:
        if shift_type == "Morning":
            end_time = datetime.strptime("20:00", "%H:%M").time()
        elif shift_type == "Evening":
            end_time = datetime.strptime("23:30", "%H:%M").time()
        else:
            return None
    else:
        if shift_type == "Morning":
            end_time = datetime.strptime("17:30", "%H:%M").time()
        elif shift_type == "Evening":
            end_time = datetime.strptime("23:00", "%H:%M").time()
        else:
            return None

    expires_at = datetime.combine(shift_date, end_time, tzinfo=ZoneInfo("Africa/Lagos")).astimezone(timezone.utc)

    attendance_code = AttendanceCode(
        shift_date=shift_date,
        shift_type=shift_type,
        code_hash=code_hash,
        expires_at=expires_at
    )

    db.session.add(attendance_code)

    admins = User.query.filter_by(role="admin").all()
    for admin in admins:
        create_notification(
            user_id=admin.id,
            title="Attendance Code Generated",
            message=f"Attendance code: {code}. This is for the {shift_type} shift on {shift_date}.",
            notification_type="attendance_code"
        )
        
    db.session.commit()

    return code


def verify_staff_location(latitude, longitude, accuracy):
    restaurant_lat = 5.1793643
    restaurant_lon = 7.7132543
    allowed_radius = 100

    if accuracy > 50:
        return False, "Your location accuracy is too low. Please try again!"

    latitude = radians(latitude)
    longitude = radians(longitude)
    restaurant_lat = radians(restaurant_lat)
    restaurant_lon = radians(restaurant_lon)

    lat_difference = restaurant_lat - latitude
    lon_difference = restaurant_lon - longitude

    r = 6371000
    a = (
        sin(lat_difference / 2) ** 2
        + cos(latitude) * cos(restaurant_lat)
        * sin(lon_difference / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    distance = r * c
    if distance > allowed_radius:
        return False, "You are too far from the restaurant to check in!"
    
    return True, "Location Verified!"


def rotate_weekly_shifts():
    today = datetime.now(ZoneInfo("Africa/Lagos")).date()

    week_start = today + timedelta(days=1)

    previous_saturday = today - timedelta(days=1)

    staff_shifts = Shift.query.filter_by(shift_date=previous_saturday).all()
    for saturday_shift in staff_shifts:
        new_shift_type = "Evening" if saturday_shift.shift_type == "Morning" else "Morning"

        for day_offset in range(7):
            shift_date = week_start + timedelta(days=day_offset)

            daily_shift = new_shift_type

            if day_offset == 6:
                daily_shift = "Evening" if new_shift_type == "Morning" else "Morning"

            if day_offset == 6:
                if daily_shift == "Morning":
                    start_time = time(7, 0)
                    end_time = time(20, 0)
                else:
                    start_time = time(13, 0)
                    end_time = time(23, 30)
            else:
                if daily_shift == "Morning":
                    start_time = time(7, 0)
                    end_time = time(17, 30)
                else:
                    start_time = time(17, 30)
                    end_time = time(23, 0)

            existing_shift = Shift.query.filter_by(user_id=saturday_shift.user_id, shift_date=shift_date).first()
            if existing_shift:
                if (existing_shift.shift_type != daily_shift or existing_shift.start_time != start_time or existing_shift.end_time != end_time):
                    if existing_shift.created_by is not None:
                        continue
                    history = ShiftHistory(
                        user_id=saturday_shift.user_id,
                        previous_shift=existing_shift.shift_type,
                        new_shift=daily_shift,
                        changed_by=None,
                        change_type="automatic",
                        previous_shift_date=existing_shift.shift_date,
                        new_shift_date=shift_date,
                        previous_start_time=existing_shift.start_time,
                        previous_end_time=existing_shift.end_time,
                        new_start_time=start_time,
                        new_end_time=end_time
                    )
            
                    db.session.add(history)
            
                    existing_shift.shift_type = daily_shift
                    existing_shift.start_time = start_time
                    existing_shift.end_time = end_time
            else:
                new_shift = Shift(
                    user_id=saturday_shift.user_id,
                    shift_date=shift_date,
                    shift_type=daily_shift,
                    start_time=start_time,
                    end_time=end_time,
                    created_by=None
                )
            
                db.session.add(new_shift)

    db.session.commit()


def run_shift_rotation():
    with app.app_context():
        rotate_weekly_shifts()

scheduler.add_job(
    func=run_shift_rotation,
    trigger="cron",
    day_of_week="sun",
    hour=0,
    minute=0,
    id="weekly_shift_rotation",
    replace_existing=True
)


@app.route("/sw.js")
def service_worker():
    response = send_from_directory(app.static_folder, "sw.js")
    response.headers["Service-Worker-Allowed"] = "/"
    return response


@app.route("/signin")
def sign_in():
    return render_template("signin.html")

@app.route("/api/signin", methods=["POST"])
def api_sign_in():
    data = request.get_json(silent=True) or request.form

    email = data.get("email", "").strip()
    password = data.get("password", "")
    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and Password are Required!"
        })

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "success": False,
            "message": "Invalid Email or Password!"
        }), 401

    session.clear()
    session["user_id"] = user.id
    redirects = {
    "admin": "/admin",
    "sales": "/sales_account",
    "manager": "/manager",
    "cashier": "/cashier",
    "kitchen": "/kitchen_account",
    "bakery": "/bakery_account"
}
    return jsonify({
        "success": True,
        "message": "Login Successful!",
        "redirect": redirects.get(user.role, "/signin"),
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    })


def login_required(*roles):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            user_id = session.get("user_id")
            if not user_id:
                return redirect(url_for("sign_in"))

            user = db.session.get(User, user_id)
            if not user:
                session.clear()
                return redirect(url_for("sign_in"))

            if roles and user.role not in roles:
                return render_template("403.html")
            return function(*args, **kwargs)
        
        return wrapper
    return decorator


@app.route("/api/session")
def api_session():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({
            "authenticated": False
        }), 401

    user = db.session.get(User, user_id)
    if not user:
        session.clear()
        return jsonify({
            "authenticated": False
        }), 401

    return jsonify({
        "authenticated": True,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    })


@app.route("/api/profile")
@login_required()
def api_profile():
    user = db.session.get(User, session.get("user_id"))

    profile = user.profile

    return jsonify({
        "success": True,
        "profile": {
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "phone": profile.phone,
            "address": profile.address,
            "about": profile.about,
            "profile_pic": (
                url_for("get_profile_picture", filename=profile.profile_pic)
                if profile.profile_pic else None
            )            
        }
    })


@app.route("/api/profile/update", methods=["POST"])
@login_required()
def update_profile():
    data = request.get_json(silent=True) or {}

    user = db.session.get(User, session.get("user_id"))
    profile = user.profile

    new_name = data.get("name", user.name).strip()
    new_email = data.get("email", user.email).strip()

    existing_user = User.query.filter_by(email=new_email).first()
    if existing_user and existing_user.id != user.id:
        return jsonify({
            "success": False,
            "message": "Email Already Exists!"
        }), 409

    user.name = new_name
    user.email = new_email

    profile.phone = data.get("phone", profile.phone)
    profile.address = data.get("address", profile.address)
    profile.about = data.get("about", profile.about)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Profile updated successfully!"
    })


@app.route("/api/profile/upload-picture", methods=["POST"])
@login_required()
def upload_profile_picture():
    file = request.files.get("profile_pic")
    if not file or file.filename == "":
        return jsonify({
            "success": False,
            "message": "No picture selected!"
        }), 400

    if not allowed_image(file.filename):
        return jsonify({
            "success": False,
            "message": "Unsupported image format!"
        }), 400

    safe_name = secure_filename(file.filename)
    extension = safe_name.rsplit(".", 1)[1].lower()

    filename = f"{uuid4().hex}.{extension}"

    file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

    user = db.session.get(User, session.get("user_id"))
    profile = user.profile

    old_picture = profile.profile_pic
    old_picture_path = os.path.join(
        app.config["UPLOAD_FOLDER"], old_picture
    ) if old_picture else None

    profile.profile_pic = filename
    db.session.commit()

    if old_picture and os.path.exists(old_picture_path):
        os.remove(old_picture_path)

    return jsonify({
        "success": True,
        "message": "Profile picture uploaded successfully!",
        "profile_pic": filename
    })


@app.route("/uploads/<filename>")
@login_required()
def get_profile_picture(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/api/profile/remove-picture", methods=["POST"])
@login_required()
def remove_profile_picture():
    user = db.session.get(User, session.get("user_id"))
    profile = user.profile

    if profile.profile_pic is None:
        return jsonify({
            "success": False,
            "message": "No profile picture to remove!"
        }), 400

    old_picture = profile.profile_pic
    old_picture_path = os.path.join(
        app.config["UPLOAD_FOLDER"], old_picture
    )

    profile.profile_pic = None
    db.session.commit()

    if old_picture and os.path.exists(old_picture_path):
        os.remove(old_picture_path)

    return jsonify({
        "success": True,
        "message": "Profile picture removed successfully!",
        "profile_pic": None
    })


@app.route("/api/users/<int:user_id>/profile")
@login_required("admin")
def view_user_profile(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({
            "success": False,
            "message": "User doesn't exist!"
        }), 404

    profile = user.profile

    return jsonify({
        "success": True,
        "profile": {
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "phone": profile.phone,
            "address": profile.address,
            "about": profile.about,
            "profile_pic": (
                url_for("get_profile_picture", filename=profile.profile_pic)
                if profile.profile_pic else None
            )     
        }
    })


@app.route("/api/push/subscribe", methods=["POST"])
@login_required()
def subscribe_push():
    data = request.get_json(silent=True) or {}

    subscription = data.get("subscription")
    if not isinstance(subscription, dict):
        return jsonify({
            "success": False,
            "message": "Invalid subscription data!"
        }), 400

    endpoint = subscription.get("endpoint")
    keys = subscription.get("keys")

    if not isinstance(endpoint, str) or not endpoint.startswith("https://"):
        return jsonify({
            "success": False,
            "message": "Invalid subscription endpoint!"
        }), 400

    if not isinstance(keys, dict):
        return jsonify({
            "success": False,
            "message": "INvalid subscription keys!"
        }), 400

    p256dh = keys.get("p256dh")
    auth = keys.get("auth")

    if not all(isinstance(value, str) and value for value in [p256dh, auth]):
        return jsonify({
            "success": False,
            "message": "Missing subscription encryption keys!"
        }), 400

    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": True,
            "message": "Invalid user session!"
        }), 401

    existing_subscription = PushSubscription.query.filter_by(endpoint=endpoint).first()
    if existing_subscription:
        if existing_subscription.user_id != current_user.id:
            return jsonify({
                "success": False,
                "message": "This subscription is already registered!"
            }), 409

        existing_subscription.p256dh = p256dh
        existing_subscription.auth = auth
    else:
        new_subscription = PushSubscription(
            user_id = current_user.id,
            endpoint = endpoint,
            p256dh = p256dh,
            auth = auth
        )
        db.session.add(new_subscription)

    db.session.commit()
    return jsonify({
        "success": False,
        "message": "Push subscription successfully saved!"
    }), 201


@app.route("/api/push/public-key", methods=["GET"])
@login_required()
def get_push_public_key():
    if not VAPID_PUBLIC_KEY:
        return jsonify({
            "success": False,
            "message": "Push notifications are not configured."
        }), 500

    return jsonify({
        "success": True,
        "publicKey": VAPID_PUBLIC_KEY
    })


@app.route("/api/products/add-stock", methods=["POST"])
@login_required("admin")
def add_stock():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id", "")
    raw_quantity = data.get("quantity", "")
    if not product_id or raw_quantity == "":
        return jsonify({
            "success": False,
            "message": "Fields cannot be empty!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if quantity <= 0:
        return jsonify({
            "success": False,
            "message": "Quantity must be greater than zero!"
        }), 400

    product = db.session.get(Products, product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found!"
        }), 404

    old_quantity = product.quantity
    new_quantity = old_quantity + quantity
    product.quantity = new_quantity

    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "User session invalid"
        }), 401

    movement = StockMovements(
        product_id = product.id,
        old_quantity = old_quantity,
        new_quantity = new_quantity,
        movement_type = "addition",
        product_name = product.name,
        user_id = current_user.id,
        user_name = current_user.name
    )     
    
    db.session.add(movement)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Stock added succesfully!",
        "new_quantity": product.quantity
    }), 200


@app.route("/api/products/staff-add-stock", methods=["POST"])
@login_required("bakery", "kitchen")
def staff_add_stock():
    data = request.get_json(silent=True) or {}

    product_id = data.get("product_id", "")
    raw_quantity = data.get("quantity", "")
    if not product_id or raw_quantity == "":
        return jsonify({
            "success": False,
            "message": "Fields cannot be empty!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if quantity <= 0:
        return jsonify({
            "success": False,
            "message": "Quantity must be greater than zero!"
        }), 400

    product = db.session.get(Products, product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found!"
        }), 404
    
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    if current_user.role == "kitchen" and product.cat != "Kitchen":
        return jsonify({
            "success": False,
            "message": "Invalid product category!"
        }), 400
    elif current_user.role == "bakery" and product.cat != "Bakery":
        return jsonify({
            "success": False,
            "message": "Invalid product category!"
        }), 400
    else:
        old_quantity = product.quantity
        new_quantity = old_quantity + quantity
        product.quantity = new_quantity

        movement = StockMovements(
            product_id = product.id,
            old_quantity = old_quantity,
            new_quantity = new_quantity,
            movement_type = "addition",
            product_name = product.name,
            user_id = current_user.id,
            user_name = current_user.name
        )

        try:
            db.session.add(movement)
            db.session.commit()
        except Exception:
            db.session.rollback()
            return jsonify({
                "success": False,
                "message": "Oops something went wrong please try again!"
            }), 500

    return jsonify({
        "success": True,
        "message": "Stock added successfully!",
        "new_quantity": product.quantity
    }), 200



@app.route("/api/products/correct-stock", methods=["POST"])
@login_required("admin")
def correct_stock():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id", "")
    raw_quantity = data.get("new_quantity", "")
    reason = data.get("reason", "")
    if not isinstance(reason, str):
        reason = ""
    reason = reason.strip()

    if not product_id or raw_quantity == "" or not reason:
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400
    
    if quantity < 0:
        return jsonify({
            "success": False,
            "message": "Quantity cannot be negative!"
        }), 400

    product = db.session.get(Products, product_id)
    if not product:
        return jsonify({
            "success": False,
            "message": "Product not found!"
        }), 404

    old_quantity = product.quantity
    new_quantity = quantity
    product.quantity = new_quantity

    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "User session invalid!"
        }), 401

    movement = StockMovements(
        product_id = product.id,
        old_quantity = old_quantity,
        new_quantity = new_quantity,
        reason = reason,
        movement_type = "correction",
        product_name = product.name,
        user_id = current_user.id,
        user_name = current_user.name
    )

    db.session.add(movement)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Stock corrected!",
        "new_quantity": product.quantity
    }), 200


@app.route("/api/products/stock-history", methods=["GET"])
@login_required("admin")
def stock_history():
    history = StockMovements.query.order_by(StockMovements.date.desc()).all()
    history_data = []

    for movement in history:
        history_data.append({
            "product_name": movement.product_name,
            "old_quantity": movement.old_quantity,
            "new_quantity": movement.new_quantity,
            "movement_type": movement.movement_type,
            "reason": movement.reason,
            "user_name": movement.user_name,
            "date": movement.date.isoformat()
        })

    return jsonify({
        "success": True,
        "history": history_data
    }), 200


@app.route("/api/products/add", methods=["POST"])
@login_required("admin")
def add_product():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    cat = data.get("cat", "")
    raw_price = data.get("price", "")
    raw_quantity = data.get("quantity", "")
    if not name or not cat or raw_price == "" or raw_quantity == "":
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    if cat not in ("Kitchen", "Bakery", "Drinks"):
        return jsonify({
            "success": False,
            "message": "Invalid product category!"
        }), 400

    try:
        price = Decimal(raw_price)
    except (TypeError, ValueError, InvalidOperation):
        return jsonify({
            "success": False,
            "message": "Invalid price input!"
        }), 400

    if not price.is_finite():
        return jsonify({
            "success": False,
            "message": "Invalid price input!"
        }), 400

    if price <= 0:
        return jsonify({
            "success": False,
            "message": "Price must be greater than zero!"
        }), 400

    if isinstance(raw_quantity, bool):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    try:
        quantity = int(raw_quantity)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Quantity must be a whole number!"
        }), 400

    if quantity < 0:
        return jsonify({
            "success": False,
            "message": "Quantity cannot be negative!"
        }), 400

    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "User session is invalid!"
        }), 401

    product = Products(
        name = name,
        cat = cat,
        price = price,
        quantity = quantity
    )

    db.session.add(product)
    db.session.flush()

    if quantity > 0:
        movement = StockMovements(
            product_id = product.id,
            old_quantity = 0,
            new_quantity = quantity,
            movement_type = "addition",
            reason = "Initial stock",
            product_name = product.name,
            user_id = current_user.id,
            user_name = current_user.name
        )
        db.session.add(movement)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Product added successfully!",
        "product": {
            "id": product.id,
            "name": product.name,
            "cat": product.cat,
            "price": str(product.price),
            "quantity": product.quantity
        }
    }), 201


@app.route("/api/products", methods=["GET"])
@login_required("admin", "manager", "cashier", "sales", "kitchen", "bakery")
def get_products():
    current_user = db.session.get(User, session["user_id"])
    if not current_user:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    if current_user.role == "kitchen":
        products = Products.query.filter_by(cat="Kitchen").all()
    elif current_user.role == "bakery":
        products = Products.query.filter_by(cat="Bakery").all()
    else:
        products = Products.query.all()

    products_data = []

    for product in products:
        products_data.append({
            "id": product.id,
            "name": product.name,
            "cat": product.cat,
            "price": str(product.price),
            "quantity": product.quantity
        })

    return jsonify({
        "success": True,
        "products": products_data
    }), 200


@app.route("/api/products/low-stock", methods=["GET"])
@login_required("admin", "kitchen", "bakery")
def get_low_stock():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "User session invalid!"
        }), 401

    if current_user.role == "kitchen":
        products = Products.query.filter(Products.quantity<=4, Products.cat=="Kitchen").all()
    elif current_user.role == "bakery":
        products = Products.query.filter(Products.quantity<=4, Products.cat=="Bakery").all()
    else:
        products = Products.query.filter(Products.quantity<=4).all()

    products_data = []

    for product in products:
        products_data.append({
            "id": product.id,
            "name": product.name,
            "cat": product.cat,
            "quantity": product.quantity
        })

    return jsonify({
        "success": True,
        "products": products_data
    }), 200


@app.route("/api/sales/create", methods=["POST"])
@login_required("sales", "cashier")
def create_sale():
    data = request.get_json(silent=True) or {}

    payment_method = data.get("payment_method", "")
    items = data.get("items", [])
    if not isinstance(items, list):
        return jsonify({
            "success": False,
            "message": "Items must be a list!"
        }), 400
    
    if not payment_method:
        return jsonify({
            "success": False,
            "message": "Payment method is required!"
        }), 400

    if not items:
        return jsonify({
            "success": False,
            "message": "A sale must contain at least one item!"
        }), 400

    if payment_method not in ("Cash", "Transfer"):
        return jsonify({
            "success": False,
            "message": "Payment method unsupported!"
        }), 400

    validated_items = []

    products = set()

    total_amount = Decimal("0.00")
    
    for item in items:
        if not isinstance(item, dict):
            return jsonify({
                "success": False,
                "message": "Each item must be a dictionary!"
            }), 400

        if "product_id" not in item or "quantity" not in item:
            return jsonify({
                "success": False,
                "message": "Each item must contain product_id and quantity!" 
            }), 400

        product_id = item.get("product_id")

        if isinstance(product_id, bool) or not isinstance(product_id, int):
            return jsonify({
                "success": False,
                "message": "Product ID must be a number!"
            }), 400

        if product_id <= 0:
            return jsonify({
                "success": False,
                "message": "Product ID must be greater than zero!"
            }), 400

        quantity = item.get("quantity")

        if isinstance(quantity, bool) or not isinstance(quantity, int):
            return jsonify({
                "success": False,
                "message": "Quantity must be a whole number!"
            }), 400

        if quantity <= 0:
            return jsonify({
                "success": False,
                "message": "Quantity must be greater than zero!"
            }), 400

        product = db.session.get(Products, product_id)
        if product is None:
            return jsonify({
                "success": False,
                "message": "Product doesn't exist!"
            }), 404

        if quantity > product.quantity:
            return jsonify({
                "success": False,
                "message": "Insufficient stock!"
            }), 400

        if product_id in products:
            return jsonify({
                "success": False,
                "message": "Duplicate products!"
            }), 400
        
        products.add(product_id)
        
        validated_items.append({
            "product": product,
            "quantity": quantity
        })

        sub_total = product.price * quantity
        total_amount += sub_total

    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    today_lagos = datetime.now(ZoneInfo("Africa/Lagos")).date()

    seller_shift = Shift.query.filter_by(user_id=current_user.id, shift_date=today_lagos).first()
    if seller_shift is None:
        return jsonify({
            "success": False,
            "message": "Your shift assignment could not be verified. Please contact an administrator!"
        }), 403

    attendance = Attendance.query.filter_by(user_id=current_user.id, shift_id=seller_shift.id).first()
    if attendance is None:
        return jsonify({
            "success": False,
            "message": "You must check in before completing a sale!"
        }), 403

    cashiers = User.query.join(Shift).filter(User.role == "cashier", Shift.shift_date == today_lagos, Shift.shift_type == seller_shift.shift_type).all()

    try:
        sale_record = Sale(
            seller_id = current_user.id,
            seller_name = current_user.name,
            total_amount = total_amount,
            payment_method = payment_method
        )
    
        db.session.add(sale_record)
        db.session.flush()
    
        for item in validated_items:
            product = item["product"]
            quantity = item["quantity"]
            subtotal = product.price * quantity
            old_quantity = product.quantity
    
            sale_item = SaleItem(
                sale_id = sale_record.id,
                product_id = product.id,
                product_name = product.name,
                unit_price = product.price,
                quantity = quantity,
                subtotal = subtotal
            )
    
            db.session.add(sale_item)
            product.quantity -= quantity
            if old_quantity > 4 and product.quantity <= 4:
                recipient_role = None

                if product.cat == "Kitchen":
                    recipient_role = "kitchen"
                elif product.cat == "Bakery":
                    recipient_role = "bakery"

                if recipient_role:
                    recipients = User.query.filter_by(role=recipient_role).all()

                    for recipient in recipients:
                        create_notification(
                            user_id=recipient.id,
                            title="Low Stock Alert",
                            message=f"{product.name} is running low on stock. Remaining quantity: {product.quantity}.",
                            notification_type="low_stock",
                            link="/products"
                        )
        for cashier in cashiers:
            create_notification(
                user_id=cashier.id,
                title="Sale Completed",
                message=f"{current_user.name} completed a sale worth ₦{total_amount}.",
                notification_type="sale_completed",
                link="/sales"
            )
    
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Oops something went wrong. Please try again!"
        }), 500

    sale_items_data = []

    for item in validated_items:
        product = item["product"]
        quantity = item["quantity"]
        subtotal = product.price * quantity

        sale_items_data.append({
            "product_name": product.name,
            "unit_price": str(product.price),
            "quantity": quantity,
            "subtotal": str(subtotal)
        })

    return jsonify({
        "success": True,
        "message": "Sale completed successfully!",
        "sale_id": sale_record.id,
        "seller_name": sale_record.seller_name,
        "total_amount": str(sale_record.total_amount),
        "payment_method": sale_record.payment_method,
        "items": sale_items_data,
        "date": sale_record.date.isoformat()
    }), 201


@app.route("/api/sales", methods=["GET"])
@login_required("admin", "manager", "cashier", "sales")
def get_sales():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    if current_user.role == "sales":
        sales = Sale.query.filter_by(seller_id=current_user.id).all()
    else:
        sales = Sale.query.all()

    sales_data = []

    for sale in sales:
        sales_data.append({
            "sale_id": sale.id,
            "seller_name": sale.seller_name,
            "total_amount": str(sale.total_amount),
            "payment_method": sale.payment_method,
            "date": sale.date.isoformat()
        })

    return jsonify({
        "success": True,
        "sales": sales_data
    }), 200


@app.route("/api/sales/<int:sale_id>/receipt", methods=["GET"])
@login_required("cashier")
def get_receipt(sale_id):
    sale = db.session.get(Sale, sale_id)
    current_user = db.session.get(User, session["user_id"])

    if sale is None:
        return jsonify({
            "success": False,
            "message": "Sale doesn't exist!"
        }), 404

    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    items_data = []

    for item in sale.items:
        items_data.append({
            "product_name": item.product_name,
            "unit_price": str(item.unit_price),
            "quantity": item.quantity,
            "subtotal": str(item.subtotal)
        })

    return jsonify({
        "success": True,
        "sale_id":sale.id,
        "seller_name": sale.seller_name,
        "total_amount": str(sale.total_amount),
        "payment_method": sale.payment_method,
        "date": sale.date.isoformat(),
        "items": items_data,
        "printed_by": current_user.name
    }), 200


@app.route("/api/expenses/create", methods=["POST"])
@login_required("cashier")
def create_expense():
    data = request.get_json(silent=True) or {}

    raw_amount = data.get("amount")
    try:
        amount = Decimal(str(raw_amount))
    except (ValueError, TypeError, InvalidOperation):
        return jsonify({
            "success": False,
            "message": "Invalid expense amount!"
        }), 400

    if not amount.is_finite():
        return jsonify({
            "success": False,
            "message": "Invalid expense amount!"
        }), 400

    if amount <= 0:
        return jsonify({
            "success": False,
            "message": "Amount must be greater than zero!"
        }), 400

    expense_type = data.get("type")
    if expense_type not in ("Product", "General"):
        return jsonify({
            "success": False,
            "message": "Invalid expense type!"
        }), 400

    product_id = data.get("product_id")

    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    item = data.get("item")
    try:
        if expense_type == "Product":
            if isinstance(product_id, bool):
                return jsonify({
                    "success": False,
                    "message": "Product Id must be a whole number!"
                }), 400
            
            if isinstance(product_id, float) and not product_id.is_integer():
                return jsonify({
                    "success": False,
                    "message": "Product Id must be a whole number!"
                }), 400
            
            try:
                product_id = int(product_id)
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "message": "Product Id must be a whole number!"
                }), 400
        
            if product_id <= 0:
                return jsonify({
                    "success": False,
                    "message": "Product Id must be greater than zero!"
                }), 400
                    
            product = db.session.get(Products, product_id)
            if product is None:
                return jsonify({
                    "success": False,
                    "message": "No products found!"
                }), 404
            
            raw_quantity = data.get("qty")
            if isinstance(raw_quantity, bool):
                return jsonify({
                    "success": False,
                    "message": "Quantity must be a whole number!"
                }), 400
    
            if isinstance(raw_quantity, float) and not raw_quantity.is_integer():
                return jsonify({
                    "success": False,
                    "message": "Quantity must be a whole number!"
                }), 400
    
            try:
                quantity = int(raw_quantity)
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "message": "Quantity must be a whole number!"
                }), 400
    
            if quantity <= 0:
                return jsonify({
                    "success": False,
                    "message": "Quantity must be greater than zero!"
                }), 400
    
            if quantity > product.quantity:
                return jsonify({
                    "success": False,
                    "message": "Insufficient stock!"
                }), 400
            
            old_quantity = product.quantity
            product.quantity -= quantity
            new_quantity = product.quantity
    
            stock_movement = StockMovements(
                product_id = product.id,
                old_quantity = old_quantity,
                new_quantity = new_quantity,
                reason = "Product expense recorded",
                movement_type = "expense",
                product_name = product.name,
                user_id = current_user.id,
                user_name = current_user.name
            )
    
            db.session.add(stock_movement)
    
            expense = Expense(
                product_id = product.id,
                item = product.name,
                type = "Product",
                amount = amount,
                quantity = quantity,
                user_id = current_user.id,
                user_email = current_user.email,
                user_name = current_user.name
            )
        else:
            if not isinstance(item, str):
                return jsonify({
                    "success": False,
                    "message": "Invalid input!"
                }), 400
            
            item = item.strip()
    
            if not item:
                return jsonify({
                    "success": False,
                    "message": "Field cannot be empty!"
                }), 400
    
            if len(item) > 200:
                return jsonify({
                    "success": False,
                    "message": "Item too long!"
                }), 400
    
            expense = Expense(
                product_id = None,
                item = item,
                type = "General",
                amount = amount,
                quantity = None,
                user_id = current_user.id,
                user_email = current_user.email,
                user_name = current_user.name
            )
    
        db.session.add(expense)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Oops something went wrong. Try again!"
        }), 500

    return jsonify({
        "success": True,
        "message": "Expense recorded successfully!"
    }), 200
        

@app.route("/api/expenses", methods=["GET"])
@login_required("admin", "manager", "cashier", "sales")
def get_expenses():
    expenses = Expense.query.order_by(Expense.id.desc()).all()
    expense_list = []

    for expense in expenses:
        expense_list.append({
            "id": expense.id,
            "item": expense.item,
            "type": expense.type,
            "amount": str(expense.amount),
            "qty": expense.quantity,
            "date": expense.date.isoformat(),
            "by": expense.user_name,
            "user_email": expense.user_email
        })

    return jsonify({
        "success": True,
        "expenses": expense_list
    }), 200


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({
        "success": True,
        "message": "Logged out successfully!"
    }), 200


@app.route("/api/shifts/assign", methods=["POST"])
@login_required("admin")
def assign_shift():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id", "")
    shift_type = data.get("shift_type", "")
    week_start = data.get("week_start", "")
    if not user_id or not shift_type or not week_start:
        return jsonify({
            "success": False,
            "message": "All fields are required!"
        }), 400

    if shift_type not in ["Morning", "Evening"]:
        return jsonify({
            "success": False,
            "message": "Invalid shift type!"
        }), 400

    staff = db.session.get(User, user_id)
    if not staff:
        return jsonify({
            "success": False,
            "message": "Staff not found!"
        }), 404
    
    if staff.role not in ["sales", "cashier", "kitchen"]:
        return jsonify({
            "success": False,
            "message": "This staff member is not eligible for shifts!"
        }), 400
    
    try:
        week_start = datetime.strptime(week_start, "%Y-%m-%d").date()
    except (ValueError,  TypeError):
        return jsonify({
            "success": False,
            "message": "Invalid week start date!"
        }), 400

    if week_start.weekday() != 0:
        return jsonify({
            "success": False,
            "message": "Week must start on Monday!"
        }), 400

    morning_start = time(7, 0)
    morning_end = time(17, 30)

    evening_start = time(17, 30)
    evening_end = time(23, 0)

    sunday_morning_end = time(20, 0)
    sunday_evening_start = time(13, 0)
    sunday_evening_end = time(23, 30)

    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    today = datetime.now(ZoneInfo("Africa/Lagos")).date()

    if week_start + timedelta(days=6) < today:
        return jsonify({
            "success": False,
            "message": "You cannot assign shifts for a week that has already been ended!"
        }), 400

    shift_was_assigned = False
    shift_was_changed = False

    for day_offset in range(7):
        shift_date = week_start + timedelta(days=day_offset)

        if shift_date < today:
            continue

        daily_shift = shift_type

        if day_offset == 6:
            daily_shift = "Evening" if shift_type == "Morning" else "Morning"

        if day_offset == 6:
            if daily_shift == "Morning":
                start_time = morning_start
                end_time = sunday_morning_end
            else:
                start_time = sunday_evening_start
                end_time = sunday_evening_end
        else:
            if daily_shift == "Morning":
                start_time = morning_start
                end_time = morning_end
            else:
                start_time = evening_start
                end_time = evening_end

        existing_shift = Shift.query.filter_by(user_id=staff.id, shift_date=shift_date).first()
        if existing_shift:
            if (existing_shift.shift_type != daily_shift or existing_shift.start_time != start_time or existing_shift.end_time != end_time):
                shift_was_changed = True

                history = ShiftHistory(
                    user_id=staff.id,
                    previous_shift=existing_shift.shift_type,
                    new_shift=daily_shift,
                    changed_by=current_user.id,
                    change_type="manual",
                    previous_shift_date=existing_shift.shift_date,
                    new_shift_date=shift_date,
                    previous_start_time=existing_shift.start_time,
                    previous_end_time=existing_shift.end_time,
                    new_start_time=start_time,
                    new_end_time=end_time
                )

                db.session.add(history)

            existing_shift.shift_type = daily_shift
            existing_shift.start_time = start_time
            existing_shift.end_time = end_time
            existing_shift.created_by = current_user.id
        else:
            shift_was_assigned = True

            new_shift = Shift(
                user_id = staff.id,
                shift_date = shift_date,
                shift_type = daily_shift,
                start_time = start_time,
                end_time = end_time,
                created_by = current_user.id
            )

            db.session.add(new_shift)
    if shift_was_changed:
        create_notification(
            user_id=staff.id,
            title="Shift Changed",
            message=f"Your shift has been changed to {shift_type} for the week starting {week_start}.",
            notification_type="shift_changed",
            link="/attendance"
        )
    elif shift_was_assigned:
        create_notification(
            user_id=staff.id,
            title="Shift Assigned",
            message=f"You have been assigned the {shift_type} shift for the week starting {week_start}.",
            notification_type="shift_assigned",
            link="/attendance"
        )
    db.session.commit()
    return jsonify({
        "success": True,
        "message": f"{staff.name}'s weekly shifts assigned successfuly!",
        "staff_id": staff.id,
        "staff_name": staff.name,
        "shift_type": shift_type,
        "week_start": week_start.isoformat()
    }), 200   


@app.route("/api/shifts", methods=["GET"])
@login_required("admin")
def get_shifts():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    week_start = request.args.get("week_start", "")

    today = datetime.now(ZoneInfo("Africa/Lagos")).date()
    
    if not week_start:
        week_start = today - timedelta(days=today.weekday())
    else:
        try:
            week_start = datetime.strptime(week_start, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "message": "Invalid week start date!"
            }), 400
    
        if week_start.weekday() != 0:
            return jsonify({
                "success": False,
                "message": "Week must start on Monday!"
            }), 400
    
    week_end = week_start + timedelta(days=6)

    shifts = Shift.query.join(User).filter(Shift.shift_date >= week_start, Shift.shift_date <= week_end).order_by(Shift.shift_date.asc(), User.name.asc()).all()
    shift_list = []

    for shift in shifts:
        shift_list.append({
            "id": shift.id,
            "user_id": shift.user_id,
            "staff_name": shift.user.name,
            "role": shift.user.role,
            "shift_date": shift.shift_date.isoformat(),
            "shift_type": shift.shift_type,
            "start_time": shift.start_time.strftime("%I:%M %p"),
            "end_time": shift.end_time.strftime("%I:%M %p")
        })

    return jsonify({
        "success": True,
        "week_start": week_start.isoformat(),
        "week_end": week_end.isoformat(),
        "shifts": shift_list
    }), 200


@app.route("/signup", methods=["GET"])
@app.route("/api/signup", methods=["POST"])
def sign_up():
    if request.method == "POST":
        print("FLASK SIGNUP ROUTE REACHED")

        data = request.get_json(silent=True) or request.form
        name = data.get("name", "").strip()
        email = data.get("email", "").strip()
        password = data.get("password", "")
        confirm_pass = data.get("confirm", "")
        role = data.get("role", "")
        print("SUBMITTED ROLE:", repr(role))

        if not name or not email or not password or not confirm_pass or not role:
            return jsonify({
                "success": False,
                "message": "Fields Are Empty!"
            }), 400
        
        if password != confirm_pass:
            return jsonify({
                "success": False,
                "message": "Passwords Don't Match!"
            }), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({
                "success": False,
                "message": "Email Already Exists!"
            }), 409
        
        allowed_roles = ["sales", "cashier", "kitchen", "bakery", "manager"]

        if role not in allowed_roles:
            return jsonify({
                "success": False,
                "message": "Invalid Role Selected!"
            }), 400
        
        hashed_password = generate_password_hash(password)

        new_user = User(
            name = name,
            email = email,
            password_hash = hashed_password,
            role = role
        )

        new_user.profile = Profile()

        db.session.add(new_user)
        db.session.commit()

        session.clear()
        session["user_id"] = new_user.id

        redirects = {
            "admin": url_for("admin_dashboard"),
            "manager": url_for("manager_dashboard"),
            "cashier": url_for("cashier_dashboard"),
            "sales": url_for("sales_dashboard"),
            "kitchen": url_for("kitchen_dashboard"),
            "bakery": url_for("bakery_dashboard")
        }

        return jsonify({
            "success": True,
            "message": "Account Created Successfully!",
            "redirect": redirects.get(new_user.role, url_for("sign_in"))
        })
    
    return render_template("signup.html")


@app.route("/api/users")
@login_required("admin")
def view_users():
    users = User.query.order_by(User.name).all()

    return jsonify({
        "users": [
            {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
            for user in users
        ]
    })


@app.route("/api/users/delete", methods=["POST"])
@login_required("admin")
def delete_user():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip()
    if not email:
        return jsonify({
            "success": False,
            "message": "Account Email is Required!"
        }), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({
            "success": False,
            "message": "Account not found"
        }), 404

    if user.id == session.get("user_id"):
        return jsonify({
            "success": False,
            "message": "You cannot delete your own account here!"
        }), 403

    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Account deleted successfully!"
    })


@app.route("/api/account/delete", methods=["POST"])
@login_required("admin")
def delete_my_account():
    data = request.get_json(silent=True) or {}

    password = data.get("password", "")
    if not password:
        return jsonify({
            "success": False,
            "message": "Account password is required!"
        }), 400
    
    admin = db.session.get(User, session.get("user_id"))

    if not check_password_hash(admin.password_hash, password):
        return jsonify({
            "success": False,
            "message": "Incorrect password!"
        }), 401

    db.session.delete(admin)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Your account has been deleted successfully!"
    })


@app.route("/api/admins/create", methods=["POST"])
@login_required("admin")
def create_admin():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")
    confirm = data.get("confirm", "")
    admin_password = data.get("admin_password", "")

    current_admin = db.session.get(User, session.get("user_id"))

    if not name or not email or not password or not confirm or not admin_password:
        return jsonify({
            "success": False,
            "message": "All Fields are Required!"
        }), 400

    if not check_password_hash(current_admin.password_hash, admin_password):
        return jsonify({
            "success": False,
            "message": "Incorrect Admin Password!"
        }), 401

    if password != confirm:
        return jsonify({
            "success": False,
            "message": "Passwords don't match!"
        }), 400

    existing_admin = User.query.filter_by(email=email).first()

    if existing_admin:
        return jsonify({
            "success": False,
            "message": "Email Already Exists!"
        }), 409

    hashed_password = generate_password_hash(password)

    new_admin = User(
        name=name,
        email=email,
        password_hash=hashed_password,
        role="admin"
    )

    new_admin.profile = Profile()
    
    db.session.add(new_admin)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Admin account created successfuly!"
    }), 201


@app.route("/api/attendance/check-in", methods=["POST"])
@login_required("cashier", "sales", "kitchen")
def check_in():
    data = request.get_json(silent=True) or {}

    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    if not data or not data.get("code"):
        return jsonify({
            "success": False,
            "message": "Attendance code is required!"
        }), 400

    submitted_code = str(data["code"]).strip()
    if len(submitted_code) != 6 or not submitted_code.isdigit():
        return jsonify({
            "success": False,
            "message": "Attendance code must contain exactly six digits!"
        }), 400

    today = datetime.now(ZoneInfo("Africa/Lagos")).date()

    staff_shift = Shift.query.filter_by(user_id=current_user.id, shift_date=today).first()
    if staff_shift is None:
        return jsonify({
            "success": False,
            "message": "Your shift assignment couldn't be found. Please contact admin!"
        }), 404

    attendance_code = AttendanceCode.query.filter_by(shift_date=today, shift_type=staff_shift.shift_type).first()
    if attendance_code is None:
        return jsonify({
            "success": False,
            "message": "Attendance code has not been generated yet!"
        }), 404

    now = datetime.now(timezone.utc)

    expires_at = attendance_code.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if attendance_code.revoked or now >= expires_at:
        return jsonify({
            "success": False,
            "message": "This attendance code has expired or is no longer valid!"
        }), 400

    if not check_password_hash(attendance_code.code_hash, submitted_code):
        return jsonify({
            "success": False,
            "message": "Incorrect attendance code"
        }), 400

    existing_attendance = Attendance.query.filter_by(shift_id=staff_shift.id).first()
    if existing_attendance:
        return jsonify({
            "success": False,
            "message": "You have already checked in for this shift!"
        }), 409

    lat = data.get("latitude")
    lon = data.get("longitude")
    accuracy = data.get("accuracy")
    if lat is None or lon is None or accuracy is None:
        return jsonify({
            "success": False,
            "message": "Location information is required!"
        }), 400

    try:
        lat = float(lat)
        lon = float(lon)
        accuracy = float(accuracy)
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "message": "Invalid location info!"
        }), 400

    if not all(isfinite(value) for value in (lat, lon, accuracy)):
        return jsonify({
            "success": False,
            "message": "Invalid location info!"
        }), 400
    
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify({
            "success": False,
            "message": "Invalid GPS coordinates!"
        }), 400

    if accuracy < 0:
        return jsonify({
                "success": False,
                "message": "Invalid location accuracy!"
        }), 400
    
    location_verified, location_message = verify_staff_location(lat, lon, accuracy)
    if not location_verified:
        return jsonify({
            "success": False,
            "message": location_message
        }), 403    
    
    current_time = datetime.now(ZoneInfo("Africa/Lagos"))
    shift_start = datetime.combine(today, staff_shift.start_time, tzinfo=ZoneInfo("Africa/Lagos"))
    late_limit = shift_start + timedelta(minutes=20)

    if current_time >= late_limit:
        status = "Late"
    else:
        status = "Present"

    attendance = Attendance(
        user_id=current_user.id,
        shift_id=staff_shift.id,
        status=status,
        method="code",
        location_verified=location_verified
    )

    db.session.add(attendance)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Attendance recorded successfully!",
        "status": status
    }), 201


@app.route("/api/notifications", methods=["GET"])
@login_required()
def get_notifications():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()

    return jsonify({
        "success": True,
        "unread_count": unread_count,
        "notifications": [
            {
                "id": notification.id,
                "title": notification.title,
                "message": notification.message,
                "notification_type": notification.notification_type,
                "is_read": notification.is_read,
                "link": notification.link,
                "created_at": notification.created_at.isoformat()
            }
            for notification in notifications
        ]
    }), 200


@app.route("/api/notifications/<int:notification_id>/read", methods=["PATCH"])
@login_required()
def mark_notification_read(notification_id):
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    notification = Notification.query.filter_by(id=notification_id, user_id=current_user.id).first()
    if notification is None:
        return jsonify({
            "success": False,
            "message": "Notification not found!"
        }), 404

    notification.is_read = True
    db.session.commit()
    return jsonify({
        "success": True,
        "message": "Notification marked as read!"
    }), 200


@app.route("/api/notifications/read-all", methods=["PATCH"])
@login_required()
def mark_all_notifications_read():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})

    db.session.commit()
    return jsonify({
        "success": True,
        "message": "All notifications marked as read!"
    }), 200


@app.route("/api/notifications/read", methods=["DELETE"])
@login_required()
def delete_read_notifications():
    current_user = db.session.get(User, session["user_id"])
    if current_user is None:
        return jsonify({
            "success": False,
            "message": "Invalid user session!"
        }), 401

    Notification.query.filter_by(user_id=current_user.id, is_read=True).delete(synchronize_session=False)

    db.session.commit()
    return jsonify({
        "success": True,
        "message": "Read notifications deleted successfully!"
    }), 200


@app.route("/admin")
@login_required("admin")
def admin_dashboard():
    return render_template("admin.html")


@app.route("/manager")
@login_required("manager")
def manager_dashboard():
    return render_template("manager.html")


@app.route("/cashier")
@login_required("cashier")
def cashier_dashboard():
    return render_template("cashier.html")


@app.route("/sales_account")
@login_required("sales")
def sales_dashboard():
    return render_template("sales.html")


@app.route("/kitchen_account")
@login_required("kitchen")
def kitchen_dashboard():
    return render_template("kitchen.html")


@app.route("/bakery_account")
@login_required("bakery")
def bakery_dashboard():
    return render_template("bakery.html")


if __name__ == "__main__":
    with app.app_context():
        @event.listens_for(db.engine, "connect")
        def enable_foreign_keys(dbapi_connection, connection_record):
            dbapi_connection.execute("PRAGMA foreign_keys=ON")

        db.create_all()

    app.run(debug=True)


