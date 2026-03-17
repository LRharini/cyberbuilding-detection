"""
auth/routes.py - Authentication routes: /register and /login
Uses bcrypt for password hashing and PyJWT for token generation.
"""
import bcrypt
import jwt
import re
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import Blueprint, request, jsonify, current_app

from database.db import get_user_by_username, create_user, get_user_by_id

auth_bp = Blueprint('auth', __name__)


# ── Helper: Generate JWT ─────────────────────────────────────────────────────
def generate_token(user_id: int, username: str, is_admin: bool) -> str:
    """Create a signed JWT with user info and expiry."""
    from config import Config
    payload = {
        'user_id': user_id,
        'username': username,
        'is_admin': bool(is_admin),
        'exp': datetime.now(timezone.utc) + timedelta(hours=Config.JWT_EXPIRY_HOURS),
        'iat': datetime.now(timezone.utc)
    }
    return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')


# ── Middleware: Token Required ───────────────────────────────────────────────
def token_required(f):
    """Decorator to protect routes that require authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        from config import Config
        token = None
        
        # Check Authorization header: "Bearer <token>"
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ', 1)[1]
        
        if not token:
            return jsonify({'error': 'Authentication token is missing'}), 401
        
        try:
            payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            current_user = {
                'user_id': payload['user_id'],
                'username': payload['username'],
                'is_admin': payload.get('is_admin', False)
            }
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired. Please log in again.'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid authentication token'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated


# ── Middleware: Admin Required ───────────────────────────────────────────────
def admin_required(f):
    """Decorator to protect admin-only routes."""
    @wraps(f)
    @token_required
    def decorated(current_user, *args, **kwargs):
        if not current_user.get('is_admin'):
            return jsonify({'error': 'Admin privileges required'}), 403
        return f(current_user, *args, **kwargs)
    return decorated


# ── POST /register ───────────────────────────────────────────────────────────
@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user account."""
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    username = data.get('username', '').strip()
    email    = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    # ── Validation ────────────────────────────────────────────────────────
    errors = []
    
    if not username or len(username) < 3:
        errors.append('Username must be at least 3 characters.')
    if not re.match(r'^[a-zA-Z0-9_]+$', username if username else ''):
        errors.append('Username can only contain letters, numbers, and underscores.')
    if not email or not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
        errors.append('A valid email address is required.')
    if not password or len(password) < 6:
        errors.append('Password must be at least 6 characters.')
    
    if errors:
        return jsonify({'error': ' | '.join(errors)}), 422
    
    # ── Hash password ─────────────────────────────────────────────────────
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    # ── Save user ─────────────────────────────────────────────────────────
    try:
        user_id = create_user(username, email, password_hash)
    except Exception as e:
        err_msg = str(e)
        if 'UNIQUE' in err_msg:
            if 'username' in err_msg:
                return jsonify({'error': 'Username already taken. Please choose another.'}), 409
            if 'email' in err_msg:
                return jsonify({'error': 'Email already registered. Please log in.'}), 409
        return jsonify({'error': 'Registration failed. Please try again.'}), 500
    
    token = generate_token(user_id, username, False)
    
    return jsonify({
        'message': f'Welcome, {username}! Your account has been created.',
        'token': token,
        'username': username,
        'user_id': user_id
    }), 201


# ── POST /login ──────────────────────────────────────────────────────────────
@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate a user and return a JWT."""
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400
    
    # ── Look up user ──────────────────────────────────────────────────────
    user = get_user_by_username(username)
    
    if not user:
        return jsonify({'error': 'Invalid username or password'}), 401
    
    # ── Verify password ───────────────────────────────────────────────────
    if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return jsonify({'error': 'Invalid username or password'}), 401
    
    token = generate_token(user['id'], user['username'], bool(user['is_admin']))
    
    return jsonify({
        'message': f'Welcome back, {user["username"]}!',
        'token': token,
        'username': user['username'],
        'user_id': user['id'],
        'is_admin': bool(user['is_admin'])
    }), 200
