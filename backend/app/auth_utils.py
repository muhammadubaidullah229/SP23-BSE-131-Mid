from functools import wraps
from flask import current_app, request, jsonify, g
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from app.models import db, User


def _get_serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='educore-auth-token')


def generate_token(user):
    serializer = _get_serializer()
    return serializer.dumps({'user_id': user.id, 'username': user.username, 'role': user.role})


def verify_token(token):
    serializer = _get_serializer()
    max_age = current_app.config.get('TOKEN_EXPIRES_SECONDS', 86400)
    try:
        data = serializer.loads(token, max_age=max_age)
        return db.session.get(User, data.get('user_id'))
    except (BadSignature, SignatureExpired):
        return None


def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        token = None
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1].strip()
        elif request.cookies.get('educore_token'):
            token = request.cookies.get('educore_token')

        if not token:
            return jsonify({'success': False, 'message': 'Authentication required. Please sign in.'}), 401

        user = verify_token(token)
        if not user:
            return jsonify({'success': False, 'message': 'Invalid or expired session token. Please sign in again.'}), 401

        g.current_user = user
        return fn(*args, **kwargs)

    return wrapper
