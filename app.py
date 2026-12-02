import os
import uuid
import json
from datetime import datetime
from urllib.request import Request, urlopen
from urllib.parse import urlencode

from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    flash,
    request
)

from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from werkzeug.utils import secure_filename


# ============================================================
# APP CONFIGURATION
# ============================================================
app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

INSTANCE_DIR = os.path.join(
    BASE_DIR,
    "instance"
)

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "uploads"
)

os.makedirs(INSTANCE_DIR, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["SECRET_KEY"] = (
    "leftovers-to-lifelines-secret-key-2026"
)

# DATABASE CONFIGURATION
# SQLite locally | Neon PostgreSQL on Vercel

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:

    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL

else:

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///"
        + os.path.join(
            INSTANCE_DIR,
            "leftovers.db"
        )
    )

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp"
}


# ============================================================
# ADMIN ACCOUNT
# ============================================================

ADMIN_EMAIL = "admin@leftoverslifelines.com"

ADMIN_PASSWORD = "Admin@12345"


# ============================================================
# DATABASE + LOGIN MANAGER
# ============================================================

db = SQLAlchemy(app)

login_manager = LoginManager(app)

login_manager.login_view = "login"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(
            ".",
            1
        )[1].lower() in ALLOWED_EXTENSIONS
    )


def admin_required():

    if not current_user.is_authenticated:

        return False

    if current_user.role != "admin":

        return False

    return True


# ============================================================
# REVERSE GEOCODING
# GPS COORDINATES -> ACTUAL LOCATION
# ============================================================

def get_actual_location(latitude, longitude):

    """
    Converts GPS latitude and longitude into
    a readable location/address using OpenStreetMap
    Nominatim reverse geocoding.
    """

    if not latitude or not longitude:

        return ""


    try:

        latitude = float(latitude)

        longitude = float(longitude)


        params = urlencode({

            "format": "jsonv2",

            "lat": latitude,

            "lon": longitude,

            "zoom": 18,

            "addressdetails": 1,

            "accept-language": "en"

        })


        url = (
            "https://nominatim.openstreetmap.org/reverse?"
            + params
        )


        req = Request(

            url,

            headers={
                "User-Agent":
                    "LeftoversToLifelines/1.0"
            }

        )


        with urlopen(
            req,
            timeout=10
        ) as response:

            data = json.loads(
                response.read().decode(
                    "utf-8"
                )
            )


        address = data.get(
            "address",
            {}
        )


        # ----------------------------------------------------
        # Build a clean readable location
        # ----------------------------------------------------

        parts = []


        for key in [
            "house_number",
            "road",
            "neighbourhood",
            "suburb",
            "village",
            "town",
            "city",
            "district",
            "state",
            "postcode",
            "country"
        ]:

            value = address.get(key)

            if value and value not in parts:

                parts.append(value)


        if parts:

            return ", ".join(parts)


        display_name = data.get(
            "display_name"
        )

        if display_name:

            return display_name


        return "Location unavailable"


    except Exception as error:

        print(
            "Reverse geocoding error:",
            error
        )

        return "Location unavailable"


# ============================================================
# DATABASE MODELS
# ============================================================

class User(UserMixin, db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    phone = db.Column(
        db.String(20),
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(30),
        default="user"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    donations = db.relationship(
        "Donation",
        backref="donor",
        lazy=True
    )

    food_requests = db.relationship(
        "FoodRequest",
        backref="requester",
        lazy=True
    )

    volunteer = db.relationship(
        "Volunteer",
        backref="user",
        uselist=False,
        lazy=True
    )

    feedback = db.relationship(
        "Feedback",
        backref="user",
        lazy=True
    )


class Donation(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    food_name = db.Column(
        db.String(150),
        nullable=False
    )

    food_type = db.Column(
        db.String(100),
        nullable=False
    )

    quantity = db.Column(
        db.String(100),
        nullable=False
    )

    contact_number = db.Column(
        db.String(20),
        nullable=False
    )

    location = db.Column(
        db.String(300),
        nullable=False
    )

    latitude = db.Column(
        db.Float,
        nullable=True
    )

    longitude = db.Column(
        db.Float,
        nullable=True
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    expiry_time = db.Column(
        db.String(100),
        nullable=True
    )

    status = db.Column(
        db.String(30),
        default="Available"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class FoodRequest(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    contact_number = db.Column(
        db.String(20),
        nullable=False
    )

    delivery_location = db.Column(
        db.String(300),
        nullable=False
    )

    latitude = db.Column(
        db.Float,
        nullable=True
    )

    longitude = db.Column(
        db.Float,
        nullable=True
    )

    people_count = db.Column(
        db.Integer,
        nullable=False
    )

    urgency = db.Column(
        db.String(50),
        nullable=False
    )

    food_requirement = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    status = db.Column(
        db.String(30),
        default="Pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Volunteer(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        unique=True,
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        nullable=False
    )

    phone = db.Column(
        db.String(20),
        nullable=False
    )

    location = db.Column(
        db.String(300),
        nullable=True
    )

    availability = db.Column(
        db.String(100),
        nullable=True
    )

    skills = db.Column(
        db.String(300),
        nullable=True
    )

    message = db.Column(
        db.Text,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class ContactMessage(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        nullable=False
    )

    subject = db.Column(
        db.String(200),
        nullable=False
    )

    message = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Feedback(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    feedback_text = db.Column(
        db.Text,
        nullable=False
    )

    rating = db.Column(
        db.Integer,
        nullable=False
    )

    photo_filename = db.Column(
        db.String(255),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


# ============================================================
# LOGIN MANAGER
# ============================================================

@login_manager.user_loader
def load_user(user_id):

    return db.session.get(
        User,
        int(user_id)
    )


# ============================================================
# CREATE DATABASE TABLES + ADMIN ACCOUNT
# ============================================================

with app.app_context():

    db.create_all()

    admin = User.query.filter_by(
        email=ADMIN_EMAIL
    ).first()

    if not admin:

        admin = User(

            name="Website Administrator",

            email=ADMIN_EMAIL,

            phone="0000000000",

            password=generate_password_hash(
                ADMIN_PASSWORD
            ),

            role="admin"

        )

        db.session.add(
            admin
        )

        db.session.commit()


# ============================================================
# HOME
# ============================================================

@app.route("/")
def index():

    live_stats = {

        "donations": Donation.query.count(),

        "donors": db.session.query(
            Donation.user_id
        ).distinct().count(),

        "requests": FoodRequest.query.count(),

        "volunteers": Volunteer.query.count()

    }

    return render_template(
        "index.html",
        live_stats=live_stats
    )


# ============================================================
# ABOUT
# ============================================================

@app.route("/about")
def about():

    return render_template(
        "about.html"
    )


# ============================================================
# HOW IT WORKS
# ============================================================

@app.route("/how-it-works")
def how_it_works():

    return render_template(
        "how_it_works.html"
    )


# ============================================================
# AWARENESS
# ============================================================

@app.route("/awareness")
def awareness():

    return render_template(
        "awareness.html"
    )


# ============================================================
# GALLERY
# ============================================================

@app.route("/gallery")
def gallery():

    feedback_photos = Feedback.query.filter(
        Feedback.photo_filename.isnot(None)
    ).order_by(
        Feedback.created_at.desc()
    ).all()

    return render_template(
        "gallery.html",
        feedback_photos=feedback_photos
    )


# ============================================================
# FAQ
# ============================================================

@app.route("/faq")
def faq():

    return render_template(
        "faq.html"
    )


# ============================================================
# CONTACT
# ============================================================

@app.route(
    "/contact",
    methods=["GET", "POST"]
)
def contact():

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        subject = request.form.get(
            "subject",
            ""
        ).strip()

        message = request.form.get(
            "message",
            ""
        ).strip()


        if (
            not name
            or not email
            or not subject
            or not message
        ):

            flash(
                "Please fill in all fields.",
                "error"
            )

            return redirect(
                url_for("contact")
            )


        new_message = ContactMessage(

            name=name,

            email=email,

            subject=subject,

            message=message

        )

        db.session.add(
            new_message
        )

        db.session.commit()


        flash(
            "Your message has been sent successfully.",
            "success"
        )

        return redirect(
            url_for("contact")
        )


    return render_template(
        "contact.html"
    )


# ============================================================
# FEEDBACK
# ============================================================

@app.route(
    "/feedback",
    methods=["GET", "POST"]
)
@login_required
def feedback():

    if request.method == "POST":

        feedback_text = request.form.get(
            "feedback",
            ""
        ).strip()

        rating = request.form.get(
            "rating",
            ""
        ).strip()

        photo = request.files.get(
            "photo"
        )


        if not feedback_text:

            flash(
                "Please enter your feedback.",
                "error"
            )

            return redirect(
                url_for("feedback")
            )


        try:

            rating_value = int(
                rating
            )

        except (
            ValueError,
            TypeError
        ):

            flash(
                "Please select a rating from 1 to 5 stars.",
                "error"
            )

            return redirect(
                url_for("feedback")
            )


        if (
            rating_value < 1
            or rating_value > 5
        ):

            flash(
                "Rating must be between 1 and 5 stars.",
                "error"
            )

            return redirect(
                url_for("feedback")
            )


        photo_filename = None


        if photo and photo.filename:

            if not allowed_file(
                photo.filename
            ):

                flash(
                    "Only JPG, JPEG, PNG and WEBP images are allowed.",
                    "error"
                )

                return redirect(
                    url_for("feedback")
                )


            original_name = secure_filename(
                photo.filename
            )


            extension = original_name.rsplit(
                ".",
                1
            )[1].lower()


            unique_name = (
                uuid.uuid4().hex
                + "."
                + extension
            )


            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    unique_name
                )
            )


            photo_filename = unique_name


        new_feedback = Feedback(

            user_id=current_user.id,

            feedback_text=feedback_text,

            rating=rating_value,

            photo_filename=photo_filename

        )


        db.session.add(
            new_feedback
        )

        db.session.commit()


        flash(
            "Thank you! Your feedback has been submitted successfully.",
            "success"
        )

        return redirect(
            url_for("feedback")
        )


    recent_feedback = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).limit(10).all()


    return render_template(
        "feedback.html",
        recent_feedback=recent_feedback
    )


# ============================================================
# REGISTER
# ============================================================

@app.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if current_user.is_authenticated:

        return redirect(
            url_for("dashboard")
        )


    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )


        if (
            not name
            or not email
            or not phone
            or not password
        ):

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        if (
            len(phone) != 10
            or not phone.isdigit()
        ):

            flash(
                "Phone number must contain exactly 10 digits.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        if password != confirm_password:

            flash(
                "Passwords do not match.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        existing_user = User.query.filter_by(
            email=email
        ).first()


        if existing_user:

            flash(
                "An account with this email already exists.",
                "error"
            )

            return redirect(
                url_for("register")
            )


        hashed_password = generate_password_hash(
            password
        )


        new_user = User(

            name=name,

            email=email,

            phone=phone,

            password=hashed_password,

            role="user"

        )


        db.session.add(
            new_user
        )

        db.session.commit()


        flash(
            "Account created successfully. Please login.",
            "success"
        )

        return redirect(
            url_for("login")
        )


    return render_template(
        "register.html"
    )


# ============================================================
# LOGIN
# ============================================================

@app.route(
    "/login",
    methods=["GET", "POST"]
)
def login():

    if current_user.is_authenticated:

        if current_user.role == "admin":

            return redirect(
                url_for("admin_dashboard")
            )

        return redirect(
            url_for("dashboard")
        )


    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )


        user = User.query.filter_by(
            email=email
        ).first()


        if (
            user
            and check_password_hash(
                user.password,
                password
            )
        ):

            login_user(
                user
            )


            flash(
                "Welcome back!",
                "success"
            )


            if user.role == "admin":

                return redirect(
                    url_for("admin_dashboard")
                )


            return redirect(
                url_for("dashboard")
            )


        flash(
            "Invalid email or password.",
            "error"
        )

        return redirect(
            url_for("login")
        )


    return render_template(
        "login.html"
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
@login_required
def logout():

    logout_user()


    flash(
        "You have been logged out.",
        "success"
    )


    return redirect(
        url_for("index")
    )


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@app.route("/admin")
@login_required
def admin_dashboard():

    if not admin_required():

        flash(
            "You do not have permission to access the admin dashboard.",
            "error"
        )

        return redirect(
            url_for("dashboard")
        )


    users = User.query.filter(
        User.role != "admin"
    ).order_by(
        User.created_at.desc()
    ).all()


    donations = Donation.query.order_by(
        Donation.created_at.desc()
    ).all()


    food_requests = FoodRequest.query.order_by(
        FoodRequest.created_at.desc()
    ).all()


    volunteers = Volunteer.query.order_by(
        Volunteer.created_at.desc()
    ).all()


    contact_messages = ContactMessage.query.order_by(
        ContactMessage.created_at.desc()
    ).all()


    feedback_list = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).all()


    admin_stats = {

        "users": User.query.filter(
            User.role != "admin"
        ).count(),

        "donations": Donation.query.count(),

        "requests": FoodRequest.query.count(),

        "volunteers": Volunteer.query.count(),

        "messages": ContactMessage.query.count(),

        "feedback": Feedback.query.count()

    }


    return render_template(

        "admin.html",

        users=users,

        donations=donations,

        food_requests=food_requests,

        volunteers=volunteers,

        contact_messages=contact_messages,

        feedback_list=feedback_list,

        admin_stats=admin_stats

    )


# ============================================================
# DONATE FOOD
# ============================================================

@app.route(
    "/donate",
    methods=["GET", "POST"]
)
@login_required
def donate():

    if request.method == "POST":

        food_name = request.form.get(
            "food_name",
            ""
        ).strip()

        food_type = request.form.get(
            "food_type",
            ""
        ).strip()

        quantity = request.form.get(
            "quantity",
            ""
        ).strip()

        contact_number = request.form.get(
            "contact_number",
            ""
        ).strip()

        location = request.form.get(
            "location",
            ""
        ).strip()

        latitude = request.form.get(
            "latitude",
            ""
        ).strip()

        longitude = request.form.get(
            "longitude",
            ""
        ).strip()

        expiry_time = request.form.get(
            "expiry_time",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()


        if (
            not food_name
            or not food_type
            or not quantity
            or not contact_number
            or not location
        ):

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("donate")
            )


        if (
            len(contact_number) != 10
            or not contact_number.isdigit()
        ):

            flash(
                "Contact number must contain exactly 10 digits.",
                "error"
            )

            return redirect(
                url_for("donate")
            )


        # ----------------------------------------------------
        # Convert GPS coordinates into actual location
        # ----------------------------------------------------

        actual_location = get_actual_location(
            latitude,
            longitude
        )


        if actual_location and actual_location != "Location unavailable":

            location = actual_location


        donation = Donation(

            user_id=current_user.id,

            food_name=food_name,

            food_type=food_type,

            quantity=quantity,

            contact_number=contact_number,

            location=location,

            latitude=(
                float(latitude)
                if latitude
                else None
            ),

            longitude=(
                float(longitude)
                if longitude
                else None
            ),

            expiry_time=expiry_time,

            description=description,

            status="Available"

        )


        db.session.add(
            donation
        )

        db.session.commit()


        flash(
            "Food donation added successfully.",
            "success"
        )


        return redirect(
            url_for("donate")
        )


    my_donations = Donation.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Donation.created_at.desc()
    ).all()


    return render_template(
        "donate.html",
        my_donations=my_donations
    )


# ============================================================
# REQUEST FOOD
# ============================================================

@app.route(
    "/request-food",
    methods=["GET", "POST"]
)
@login_required
def request_food():

    if request.method == "POST":

        contact_number = request.form.get(
            "contact_number",
            ""
        ).strip()

        delivery_location = request.form.get(
            "delivery_location",
            ""
        ).strip()

        latitude = request.form.get(
            "latitude",
            ""
        ).strip()

        longitude = request.form.get(
            "longitude",
            ""
        ).strip()

        people_count = request.form.get(
            "people_count",
            ""
        ).strip()

        urgency = request.form.get(
            "urgency",
            ""
        ).strip()

        food_requirement = request.form.get(
            "food_requirement",
            ""
        ).strip()

        description = request.form.get(
            "description",
            ""
        ).strip()


        if (
            not contact_number
            or not delivery_location
            or not people_count
            or not urgency
            or not food_requirement
        ):

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("request_food")
            )


        if (
            len(contact_number) != 10
            or not contact_number.isdigit()
        ):

            flash(
                "Contact number must contain exactly 10 digits.",
                "error"
            )

            return redirect(
                url_for("request_food")
            )


        try:

            people_count_value = int(
                people_count
            )

        except ValueError:

            flash(
                "Number of people must be a valid number.",
                "error"
            )

            return redirect(
                url_for("request_food")
            )


        # ----------------------------------------------------
        # Convert GPS coordinates into actual location
        # ----------------------------------------------------

        actual_location = get_actual_location(
            latitude,
            longitude
        )


        if actual_location and actual_location != "Location unavailable":

            delivery_location = actual_location


        food_request = FoodRequest(

            user_id=current_user.id,

            contact_number=contact_number,

            delivery_location=delivery_location,

            latitude=(
                float(latitude)
                if latitude
                else None
            ),

            longitude=(
                float(longitude)
                if longitude
                else None
            ),

            people_count=people_count_value,

            urgency=urgency,

            food_requirement=food_requirement,

            description=description,

            status="Pending"

        )


        db.session.add(
            food_request
        )

        db.session.commit()


        flash(
            "Food request submitted successfully.",
            "success"
        )


        return redirect(
            url_for("request_food")
        )


    my_requests = FoodRequest.query.filter_by(
        user_id=current_user.id
    ).order_by(
        FoodRequest.created_at.desc()
    ).all()


    donations = Donation.query.filter_by(
        status="Available"
    ).order_by(
        Donation.created_at.desc()
    ).all()


    return render_template(
        "request_food.html",
        my_requests=my_requests,
        donations=donations
    )


# ============================================================
# FULFILL FOOD REQUEST
# ============================================================

@app.route(
    "/request-food/<int:request_id>/fulfill",
    methods=["POST"]
)
@login_required
def fulfill_request(request_id):

    food_request = FoodRequest.query.get_or_404(
        request_id
    )


    if food_request.user_id != current_user.id:

        flash(
            "You can only update your own request.",
            "error"
        )

        return redirect(
            url_for("request_food")
        )


    food_request.status = "Fulfilled"

    db.session.commit()


    flash(
        "Request marked as fulfilled.",
        "success"
    )


    return redirect(
        url_for("request_food")
    )


# ============================================================
# MARK REQUEST AS PENDING
# ============================================================

@app.route(
    "/request-food/<int:request_id>/pending",
    methods=["POST"]
)
@login_required
def pending_request(request_id):

    food_request = FoodRequest.query.get_or_404(
        request_id
    )


    if food_request.user_id != current_user.id:

        flash(
            "You can only update your own request.",
            "error"
        )

        return redirect(
            url_for("request_food")
        )


    food_request.status = "Pending"

    db.session.commit()


    flash(
        "Request marked as pending.",
        "success"
    )


    return redirect(
        url_for("request_food")
    )


# ============================================================
# CLAIM DONATION
# ============================================================

@app.route(
    "/donation/<int:donation_id>/claimed",
    methods=["POST"]
)
@login_required
def claim_donation(donation_id):

    donation = Donation.query.get_or_404(
        donation_id
    )


    if donation.user_id == current_user.id:

        flash(
            "You cannot claim your own donation.",
            "error"
        )

        return redirect(
            url_for("volunteer")
        )


    if donation.status != "Available":

        flash(
            "This donation is no longer available.",
            "error"
        )

        return redirect(
            url_for("volunteer")
        )


    donation.status = "Claimed"

    db.session.commit()


    flash(
        "Donation marked as claimed.",
        "success"
    )


    return redirect(
        url_for("volunteer")
    )


# ============================================================
# VOLUNTEER
# ============================================================

@app.route(
    "/volunteer",
    methods=["GET", "POST"]
)
@login_required
def volunteer():

    volunteer_profile = Volunteer.query.filter_by(
        user_id=current_user.id
    ).first()


    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        phone = request.form.get(
            "phone",
            ""
        ).strip()

        location = request.form.get(
            "location",
            ""
        ).strip()

        availability = request.form.get(
            "availability",
            ""
        ).strip()

        skills = request.form.get(
            "skills",
            ""
        ).strip()

        message = request.form.get(
            "message",
            ""
        ).strip()


        if (
            not name
            or not email
            or not phone
        ):

            flash(
                "Please fill in all required fields.",
                "error"
            )

            return redirect(
                url_for("volunteer")
            )


        if (
            len(phone) != 10
            or not phone.isdigit()
        ):

            flash(
                "Phone number must contain exactly 10 digits.",
                "error"
            )

            return redirect(
                url_for("volunteer")
            )


        if volunteer_profile:

            volunteer_profile.name = name

            volunteer_profile.email = email

            volunteer_profile.phone = phone

            volunteer_profile.location = location

            volunteer_profile.availability = availability

            volunteer_profile.skills = skills

            volunteer_profile.message = message

        else:

            volunteer_profile = Volunteer(

                user_id=current_user.id,

                name=name,

                email=email,

                phone=phone,

                location=location,

                availability=availability,

                skills=skills,

                message=message

            )

            db.session.add(
                volunteer_profile
            )


        db.session.commit()


        flash(
            "Volunteer profile saved successfully.",
            "success"
        )


        return redirect(
            url_for("volunteer")
        )


    available_donations = Donation.query.filter_by(
        status="Available"
    ).order_by(
        Donation.created_at.desc()
    ).all()


    return render_template(
        "volunteer.html",
        volunteer=volunteer_profile,
        donations=available_donations
    )


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
@login_required
def dashboard():

    if current_user.role == "admin":

        return redirect(
            url_for("admin_dashboard")
        )


    donation_count = Donation.query.filter_by(
        user_id=current_user.id
    ).count()


    request_count = FoodRequest.query.filter_by(
        user_id=current_user.id
    ).count()


    fulfilled_count = FoodRequest.query.filter_by(
        user_id=current_user.id,
        status="Fulfilled"
    ).count()


    volunteer_profile = Volunteer.query.filter_by(
        user_id=current_user.id
    ).first()


    return render_template(
        "dashboard.html",
        donation_count=donation_count,
        request_count=request_count,
        fulfilled_count=fulfilled_count,
        volunteer=volunteer_profile
    )


# ============================================================
# 404 PAGE
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )