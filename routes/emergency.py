"""
JuaKali Link - Emergency Routes
"""

from flask import Blueprint, request, jsonify, g
from models import Emergency
from database import db
from routes.auth import token_required
from datetime import datetime

emergency_bp = Blueprint('emergency', __name__)

@emergency_bp.route('/', methods=['POST'])
@token_required
def report_emergency():
    """Report an emergency"""
    data = request.get_json()
    
    # Validate required fields
    if not data.get('type') or not data.get('description'):
        return jsonify({'error': 'Type and description are required'}), 400
    
    # Validate emergency type
    valid_types = ['damage', 'theft', 'dispute', 'accident', 'urgent_request', 'other']
    if data['type'] not in valid_types:
        return jsonify({'error': f'Type must be one of: {", ".join(valid_types)}'}), 400
    
    emergency = Emergency(
        reported_by=g.user_id,
        tool_id=data.get('tool_id'),
        exchange_id=data.get('exchange_id'),
        type=data['type'],
        description=data['description'],
        location=data.get('location', g.user.location),
        priority=data.get('priority', 'medium'),
        status='active'
    )
    
    try:
        db.session.add(emergency)
        db.session.commit()
        
        return jsonify({
            'message': 'Emergency reported successfully',
            'emergency': {
                'id': emergency.id,
                'type': emergency.type,
                'status': emergency.status,
                'priority': emergency.priority,
                'created_at': emergency.created_at.isoformat() if emergency.created_at else None
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@emergency_bp.route('/nearby', methods=['GET'])
def get_nearby_emergencies():
    """Get nearby emergencies"""
    # For now, return all active emergencies
    # In production, use geolocation to filter by distance
    emergencies = Emergency.query.filter_by(status='active').order_by(
        Emergency.created_at.desc()
    ).limit(20).all()
    
    result = []
    for em in emergencies:
        result.append({
            'id': em.id,
            'type': em.type,
            'description': em.description,
            'priority': em.priority,
            'status': em.status,
            'location': em.location,
            'created_at': em.created_at.isoformat() if em.created_at else None
        })
    
    return jsonify({
        'emergencies': result,
        'count': len(result)
    })

@emergency_bp.route('/<int:emergency_id>/resolve', methods=['POST'])
@token_required
def resolve_emergency(emergency_id):
    """Resolve an emergency"""
    emergency = Emergency.query.get(emergency_id)
    
    if not emergency:
        return jsonify({'error': 'Emergency not found'}), 404
    
    data = request.get_json()
    resolution_notes = data.get('resolution_notes', 'Resolved')
    
    try:
        emergency.status = 'resolved'
        emergency.resolution_notes = resolution_notes
        emergency.resolved_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Emergency resolved successfully',
            'emergency': {
                'id': emergency.id,
                'status': emergency.status,
                'resolved_at': emergency.resolved_at.isoformat() if emergency.resolved_at else None
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
