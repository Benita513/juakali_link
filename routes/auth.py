"""
JuaKali Link - Authentication Routes
"""

from flask import Blueprint, request, jsonify, g
from functools import wraps
from models import User
from database import db
import re

auth_bp = Blueprint('auth', __name__)

def token_required(f):
    """Decorator to verify JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        # Remove 'Bearer ' prefix if present
        if token.startswith('Bearer '):
            token = token[7:]
        
        user_id = User.verify_token(token)
        if not user_id:
            return jsonify({'error': 'Invalid or expired token'}), 401
        
        g.user_id = user_id
        g.user = User.query.get(user_id)
        
        if not g.user or not g.user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 401
        
        return f(*args, **kwargs)
    
    return decorated

def validate_phone(phone):
    """Validate Kenyan phone number"""
    # Remove any non-digit characters
    phone = re.sub(r'\D', '', phone)
    
    # Check if it's a valid Kenyan number
    if len(phone) == 9 and phone.startswith('7'):
        phone = '254' + phone
    elif len(phone) == 10 and phone.startswith('07'):
        phone = '254' + phone[1:]
    elif len(phone) == 12 and phone.startswith('254'):
        pass
    else:
        return None
    
    return phone

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    # Validate required fields
    required = ['phone_number', 'full_name', 'password']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate phone number
    phone = validate_phone(data['phone_number'])
    if not phone:
        return jsonify({'error': 'Invalid phone number'}), 400
    
    # Check if user exists
    if User.query.filter_by(phone_number=phone).first():
        return jsonify({'error': 'User with this phone number already exists'}), 409
    
    # Validate email if provided
    if data.get('email'):
        if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', data['email']):
            return jsonify({'error': 'Invalid email address'}), 400
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 409
    
    # Validate password strength
    if len(data['password']) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    # Create user
    user = User(
        phone_number=phone,
        email=data.get('email'),
        full_name=data['full_name'],
        id_number=data.get('id_number'),
        location=data.get('location', 'Kariobangi'),
        role=data.get('role', 'artisan'),
        is_verified=False
    )
    user.set_password(data['password'])
    
    try:
        db.session.add(user)
        db.session.commit()
        
        # Generate token
        token = user.generate_token()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict(),
            'token': token
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json()
    
    if not data.get('identifier') or not data.get('password'):
        return jsonify({'error': 'Phone/Email and password required'}), 400
    
    identifier = data['identifier'].strip()
    password = data['password']
    
    # Try to find user by phone or email
    user = None
    
    # Check if identifier is phone or email
    if '@' in identifier:
        user = User.query.filter_by(email=identifier).first()
    else:
        phone = validate_phone(identifier)
        if phone:
            user = User.query.filter_by(phone_number=phone).first()
    
    if not user:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Verify password
    if not user.check_password(password):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Check if user is active
    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403
    
    # Generate token
    token = user.generate_token()
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'token': token
    })

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_profile():
    """Get current user profile"""
    user = g.user
    
    return jsonify({
        'user': user.to_dict()
    })

@auth_bp.route('/logout', methods=['POST'])
@token_required
def logout():
    """Logout user (client should discard token)"""
    return jsonify({'message': 'Logged out successfully'})

@auth_bp.route('/verify', methods=['POST'])
@token_required
def verify_user():
    """Verify user identity"""
    data = request.get_json()
    
    if not data.get('id_number'):
        return jsonify({'error': 'ID number required'}), 400
    
    user = g.user
    user.id_number = data['id_number']
    user.is_verified = True
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'User verified successfully',
            'is_verified': user.is_verified
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
