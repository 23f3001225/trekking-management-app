from datetime import datetime

from flask import Blueprint, request
from flask import jsonify
from models import User, Trek, Booking
from utils.role_required import role_required
from extensions import db
from models import Trek
from werkzeug.security import generate_password_hash
from models import (
    StaffAssignment
)

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/dashboard", methods=["GET"])
@role_required("admin")
def dashboard():

    total_users = User.query.filter_by(role="user").count()
    total_staff = User.query.filter_by(role="staff").count()
    total_treks = Trek.query.count()
    total_bookings = Booking.query.count()

    return jsonify({"total_users": total_users, "total_staff": total_staff, "total_treks": total_treks, "total_bookings": total_bookings})

@admin_bp.route("/treks", methods=["POST"])
@role_required("admin")
def create_trek():
    
    data = request.get_json()

    start_date = datetime.strptime(data["start_date"], "%Y-%m-%d").date()

    end_date = datetime.strptime(data["end_date"], "%Y-%m-%d").date()

    trek = Trek(
        name=data["name"],
        location=data["location"],
        difficulty=data["difficulty"],
        duration_days=data["duration_days"],
        total_slots=data["total_slots"],
        available_slots=data["total_slots"],
        start_date=start_date,
        end_date=end_date
    )

    db.session.add(trek)
    db.session.commit()

    return jsonify({"message": "Trek created successfully"}), 201


@admin_bp.route("/treks", methods=["GET"])
@role_required("admin")
def get_treks():

    treks = Trek.query.all()

    result = []
    for trek in treks:
        result.append({"id": trek.id, "name": trek.name, "location": trek.location, "difficulty": trek.difficulty, "available_slots": trek.available_slots, "status": trek.status})

    return jsonify(result)

@admin_bp.route("/treks/<int:trek_id>",methods=["PUT"])
@role_required("admin")
def update_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    data = request.get_json()

    trek.name = data.get("name", trek.name)

    trek.location = data.get("location", trek.location)

    trek.difficulty = data.get("difficulty", trek.difficulty)

    db.session.commit()

    return jsonify({"message": "Trek updated successfully"})


@admin_bp.route("/treks/<int:trek_id>", methods=["DELETE"])
@role_required("admin")
def delete_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    db.session.delete(trek)
    db.session.commit()

    return jsonify({"message": "Trek deleted successfully"})

@admin_bp.route("/staff", methods=["POST"])
@role_required("admin")
def create_staff():

    data = request.get_json()

    existing_user = User.query.filter_by(email=data["email"]).first()

    if existing_user:
        return jsonify({"message": "Email already exists"}), 400

    staff = User(name=data["name"], email=data["email"], password_hash=generate_password_hash(data["password"]), role="staff")

    db.session.add(staff)
    db.session.commit()

    return jsonify({"message": "Staff created successfully"}), 201

@admin_bp.route("/staff", methods=["GET"])
@role_required("admin")
def get_staff():

    staff_members = User.query.filter_by(role="staff").all()

    result = []
    for staff in staff_members:
        result.append({"id": staff.id, "name": staff.name, "email": staff.email, "status": staff.status})

    return jsonify(result)

@admin_bp.route("/assign-staff", methods=["POST"])
@role_required("admin")
def assign_staff():

    data = request.get_json()

    staff = User.query.filter_by(id=data["staff_id"], role="staff").first()

    if not staff:
        return jsonify({"message": "Invalid staff"}), 404

    trek = Trek.query.get(data["trek_id"])

    if not trek:
        return jsonify({"message": "Invalid trek"}), 404

    assignment = StaffAssignment(staff_id=staff.id, trek_id=trek.id)

    db.session.add(assignment)

    db.session.commit()

    return jsonify({"message": "Staff assigned successfully"})


@admin_bp.route("/users", methods=["GET"])
@role_required("admin")
def get_users():

    users = User.query.filter_by(role="user").all()

    result = []
    for user in users:
        result.append({"id": user.id, "name": user.name, "email": user.email, "status": user.status})

    return jsonify(result)
