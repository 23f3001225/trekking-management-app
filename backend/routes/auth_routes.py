from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from utils.role_required import role_required
from models import User
from extensions import db

auth_bp = Blueprint("auth",__name__)

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    existing_user = User.query.filter_by(
        email=data["email"]
    ).first()

    if existing_user:
        return jsonify({"message":"Email already exists!"}), 400

    user = User(name=data["name"], email=data["email"], password_hash=generate_password_hash(data["password"]), role="user")

    db.session.add(user)
    db.session.commit()

    return jsonify({"message":"Registration Successful!"}), 201

@auth_bp.route("/login",methods=["POST"])
def login():

    data = request.get_json()
    user = User.query.filter_by(email=data["email"]).first()

    if not user:
        return jsonify({"message":"Invalid credentials!"}), 401

    if not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"message":"Incorrect password!"}), 401

    token = create_access_token(identity=str(user.id),additional_claims={"role": user.role})

    return jsonify({"token": token, "role": user.role, "name": user.name}), 200

@auth_bp.route("/profile",methods=["GET"])
@jwt_required()
def profile():

    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return jsonify({"user_id": user.id, "name": user.name, "email": user.email, "role": user.role}), 200


@auth_bp.route("/admin-test")
@role_required("admin")
def admin_test():

    return jsonify({"message": "Welcome Admin!"})