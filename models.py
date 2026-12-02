from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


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

    password = db.Column(
        db.String(200),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="donor"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Donation(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    food_name = db.Column(
        db.String(100),
        nullable=False
    )

    quantity = db.Column(
        db.String(100),
        nullable=False
    )

    food_type = db.Column(
        db.String(50),
        nullable=False
    )

    location = db.Column(
        db.String(200),
        nullable=False
    )

    pickup_time = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="Available"
    )

    donor_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    claimer_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=True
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

    requester_name = db.Column(
        db.String(100),
        nullable=False
    )

    contact_number = db.Column(
        db.String(20),
        nullable=False
    )

    delivery_location = db.Column(
        db.String(200),
        nullable=False
    )

    people_count = db.Column(
        db.Integer,
        nullable=False
    )

    urgency = db.Column(
        db.String(30),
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
        nullable=False,
        default="Pending"
    )

    requester_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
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

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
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