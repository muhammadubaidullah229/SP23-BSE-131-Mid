from flask import Blueprint, request, jsonify, g
from app.models import db, User
from app.auth_utils import generate_token, token_required

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or request.form or {}
    full_name = str(data.get('full_name', '')).strip()
    reg_number = str(data.get('reg_number', '')).strip().upper()
    username = str(data.get('username', '')).strip()
    email = str(data.get('email', '')).strip().lower()
    role = str(data.get('role', 'Student')).strip() or 'Student'
    password = str(data.get('password', ''))
    confirm_password = str(data.get('confirm_password', ''))

    if not full_name or not username or not email or not password or not reg_number:
        return jsonify({'success': False, 'message': 'All fields are required.'}), 400

    if len(password) < 6:
        return jsonify({'success': False, 'message': 'Password must be at least 6 characters.'}), 400

    if password != confirm_password:
        return jsonify({'success': False, 'message': 'Passwords do not match.'}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'success': False, 'message': 'Username is already taken. Please choose another.'}), 409

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'message': 'Email is already registered. Please sign in.'}), 409

    if role not in ('Student', 'Faculty', 'Staff', 'Administrator'):
        role = 'Student'

    new_user = User(
        full_name=full_name,
        reg_number=reg_number,
        username=username,
        email=email,
        role=role
    )
    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Registration successful! You can now sign in to the Student Portal.',
        'user': new_user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or request.form or {}
    username_or_email = str(data.get('username_or_email', '') or data.get('username', '')).strip()
    password = str(data.get('password', ''))

    if not username_or_email or not password:
        return jsonify({'success': False, 'message': 'Username/email and password are required.'}), 400

    user = User.query.filter(
        (User.username == username_or_email) | (User.email == username_or_email.lower())
    ).first()

    if not user or not user.check_password(password):
        return jsonify({'success': False, 'message': 'Invalid credentials. Please verify your username/email and password.'}), 401

    token = generate_token(user)
    resp = jsonify({
        'success': True,
        'message': f'Welcome back, {user.full_name}!',
        'token': token,
        'user': user.to_dict()
    })
    resp.set_cookie('educore_token', token, httponly=True, samesite='Lax', max_age=86400)
    return resp, 200


@auth_bp.route('/me', methods=['GET'])
@token_required
def me():
    return jsonify({
        'success': True,
        'user': g.current_user.to_dict()
    }), 200


@auth_bp.route('/logout', methods=['POST'])
def logout():
    resp = jsonify({'success': True, 'message': 'You have been signed out of the portal.'})
    resp.delete_cookie('educore_token')
    return resp, 200
