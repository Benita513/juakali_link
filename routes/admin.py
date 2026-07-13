"""
JuaKali Link - Admin Routes
"""

from flask import Blueprint, request, jsonify, g
from functools import wraps
from models import User, Tool, Exchange, Emergency
from database import db
from routes.auth import token_required
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

# Admin decorator
def admin_required(f):
    """Decorator to check if user is admin"""

    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        user = g.user
        if user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403

        return f(*args, **kwargs)

    return decorated
@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """Get all users"""
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 50, type=int)
    offset = (page - 1) * limit
    
    users = User.query.offset(offset).limit(limit).all()
    
    return jsonify({
        'users': [user.to_dict() for user in users],
        'page': page,
        'limit': limit,
        'count': len(users)
    })

@admin_bp.route('/users/<int:user_id>/approve', methods=['POST'])
@admin_required
def approve_user(user_id):
    """Approve/verify a user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    try:
        user.is_verified = True
        db.session.commit()
        return jsonify({'message': 'User approved successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/users/<int:user_id>/deactivate', methods=['POST'])
@admin_required
def deactivate_user(user_id):
    """Deactivate a user"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    reason = data.get('reason', 'No reason provided')
    
    try:
        user.is_active = False
        db.session.commit()
        return jsonify({
            'message': 'User deactivated successfully',
            'reason': reason
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/stats', methods=['GET'])
@admin_required
def get_stats():
    """Get platform statistics"""
    try:
        # User stats
        total_users = User.query.count()
        artisans = User.query.filter_by(role='artisan').count()
        tool_owners = User.query.filter_by(role='tool_owner').count()
        verified_users = User.query.filter_by(is_verified=True).count()
        active_users = User.query.filter_by(is_active=True).count()
        
        # Tool stats
        total_tools = Tool.query.count()
        available_tools = Tool.query.filter_by(is_available=True).count()
        
        # Exchange stats
        total_exchanges = Exchange.query.count()
        pending = Exchange.query.filter_by(status='pending').count()
        active = Exchange.query.filter_by(status='active').count()
        completed = Exchange.query.filter_by(status='completed').count()
        
        total_revenue = db.session.query(func.sum(Exchange.total_amount)).scalar() or 0
        
        # Emergency stats
        total_emergencies = Emergency.query.count()
        active_emergencies = Emergency.query.filter_by(status='active').count()
        
        return jsonify({
            'users': {
                'total': total_users,
                'artisans': artisans,
                'tool_owners': tool_owners,
                'verified': verified_users,
                'active': active_users
            },
            'tools': {
                'total': total_tools,
                'available': available_tools,
                'availability_rate': (available_tools / total_tools * 100) if total_tools > 0 else 0
            },
            'exchanges': {
                'total': total_exchanges,
                'pending': pending,
                'active': active,
                'completed': completed,
                'total_revenue': float(total_revenue)
            },
            'emergencies': {
                'total': total_emergencies,
                'active': active_emergencies
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
