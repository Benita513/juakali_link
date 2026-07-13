"""
JuaKali Link - Exchange/Borrowing Routes
"""

from flask import Blueprint, request, jsonify, g
from models import Exchange, Tool, User
from database import db
from routes.auth import token_required
from datetime import datetime, timedelta

exchanges_bp = Blueprint('exchanges', __name__)

@exchanges_bp.route('/request', methods=['POST'])
@token_required
def request_exchange():
    """Request to borrow a tool"""
    data = request.get_json()
    
    # Validate required fields
    if not data.get('tool_id') or not data.get('start_date') or not data.get('end_date'):
        return jsonify({'error': 'Tool ID, start date, and end date are required'}), 400
    
    tool_id = data['tool_id']
    
    # Check tool exists and is available
    tool = Tool.query.get(tool_id)
    if not tool:
        return jsonify({'error': 'Tool not found'}), 404
    
    if not tool.is_available:
        return jsonify({'error': 'Tool is not available'}), 400
    
    # Check if user is the owner
    if tool.owner_id == g.user_id:
        return jsonify({'error': 'You cannot borrow your own tool'}), 400
    
    # Parse dates
    try:
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    
    # Validate dates
    if start_date < datetime.now().date():
        return jsonify({'error': 'Start date cannot be in the past'}), 400
    
    if end_date < start_date:
        return jsonify({'error': 'End date must be after start date'}), 400
    
    # Calculate total amount
    days = (end_date - start_date).days + 1
    total_amount = days * float(tool.daily_rate)
    
    # Create exchange
    exchange = Exchange(
        tool_id=tool_id,
        borrower_id=g.user_id,
        tool_owner_id=tool.owner_id,
        start_date=start_date,
        end_date=end_date,
        total_amount=total_amount,
        deposit_paid=0,
        status='pending',
        location=data.get('location', tool.location),
        notes=data.get('notes', '')
    )
    
    try:
        db.session.add(exchange)
        db.session.commit()
        
        return jsonify({
            'message': 'Exchange request sent successfully',
            'exchange': exchange.to_dict(),
            'total_amount': total_amount,
            'days': days,
            'deposit_required': float(tool.deposit_amount)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exchanges_bp.route('/', methods=['GET'])
@token_required
def get_exchanges():
    """Get user's exchanges"""
    role = request.args.get('role', 'both')
    
    query = Exchange.query.filter(
        (Exchange.borrower_id == g.user_id) | (Exchange.tool_owner_id == g.user_id)
    ).order_by(Exchange.created_at.desc())
    
    exchanges = query.all()
    
    # Add role info to each exchange
    result = []
    for ex in exchanges:
        ex_dict = ex.to_dict()
        ex_dict['user_role'] = 'borrower' if ex.borrower_id == g.user_id else 'owner'
        result.append(ex_dict)
    
    return jsonify({
        'exchanges': result,
        'count': len(result)
    })

@exchanges_bp.route('/<int:exchange_id>', methods=['GET'])
@token_required
def get_exchange(exchange_id):
    """Get exchange details by ID"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is involved
    if exchange.borrower_id != g.user_id and exchange.tool_owner_id != g.user_id:
        return jsonify({'error': 'You are not authorized to view this exchange'}), 403
    
    return jsonify({'exchange': exchange.to_dict()})

@exchanges_bp.route('/<int:exchange_id>/accept', methods=['POST'])
@token_required
def accept_exchange(exchange_id):
    """Accept an exchange request (by tool owner)"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is the tool owner
    if exchange.tool_owner_id != g.user_id:
        return jsonify({'error': 'Only the tool owner can accept this request'}), 403
    
    if exchange.status != 'pending':
        return jsonify({'error': f'Cannot accept exchange in {exchange.status} status'}), 400
    
    try:
        exchange.status = 'accepted'
        db.session.commit()
        
        return jsonify({
            'message': 'Exchange accepted successfully',
            'exchange': exchange.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exchanges_bp.route('/<int:exchange_id>/decline', methods=['POST'])
@token_required
def decline_exchange(exchange_id):
    """Decline an exchange request"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is the tool owner
    if exchange.tool_owner_id != g.user_id:
        return jsonify({'error': 'Only the tool owner can decline this request'}), 403
    
    if exchange.status != 'pending':
        return jsonify({'error': f'Cannot decline exchange in {exchange.status} status'}), 400
    
    data = request.get_json()
    reason = data.get('reason', 'Declined by owner')
    
    try:
        exchange.status = 'declined'
        exchange.notes = f"{exchange.notes or ''} | Declined: {reason}"
        db.session.commit()
        
        return jsonify({
            'message': 'Exchange declined',
            'exchange': exchange.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exchanges_bp.route('/<int:exchange_id>/active', methods=['POST'])
@token_required
def activate_exchange(exchange_id):
    """Mark exchange as active (tool picked up)"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is the borrower
    if exchange.borrower_id != g.user_id:
        return jsonify({'error': 'Only the borrower can activate this exchange'}), 403
    
    if exchange.status != 'accepted':
        return jsonify({'error': f'Cannot activate exchange in {exchange.status} status'}), 400
    
    try:
        exchange.status = 'active'
        # Mark tool as unavailable
        tool = Tool.query.get(exchange.tool_id)
        if tool:
            tool.is_available = False
        
        db.session.commit()
        
        return jsonify({
            'message': 'Exchange activated successfully',
            'exchange': exchange.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exchanges_bp.route('/<int:exchange_id>/return', methods=['POST'])
@token_required
def return_exchange(exchange_id):
    """Return a tool (by borrower)"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is the borrower
    if exchange.borrower_id != g.user_id:
        return jsonify({'error': 'Only the borrower can return the tool'}), 403
    
    if exchange.status != 'active':
        return jsonify({'error': f'Cannot return exchange in {exchange.status} status'}), 400
    
    data = request.get_json()
    condition = data.get('condition', 'Good condition')
    
    try:
        exchange.status = 'returned'
        exchange.return_condition = condition
        exchange.returned_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Tool returned successfully. Awaiting owner confirmation.',
            'exchange': exchange.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exchanges_bp.route('/<int:exchange_id>/confirm', methods=['POST'])
@token_required
def confirm_return(exchange_id):
    """Confirm return by tool owner"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is the tool owner
    if exchange.tool_owner_id != g.user_id:
        return jsonify({'error': 'Only the tool owner can confirm return'}), 403
    
    if exchange.status != 'returned':
        return jsonify({'error': f'Cannot confirm return in {exchange.status} status'}), 400
    
    data = request.get_json()
    condition_notes = data.get('condition_notes', 'Return confirmed')
    
    try:
        exchange.status = 'completed'
        exchange.return_condition = condition_notes
        exchange.returned_at = datetime.utcnow()
        
        # Mark tool as available
        tool = Tool.query.get(exchange.tool_id)
        if tool:
            tool.is_available = True
            tool.total_borrows += 1
        
        # Update user stats
        borrower = User.query.get(exchange.borrower_id)
        if borrower:
            borrower.successful_returns += 1
        
        owner = User.query.get(exchange.tool_owner_id)
        if owner:
            owner.total_loans += 1
        
        db.session.commit()
        
        return jsonify({
            'message': 'Return confirmed successfully',
            'exchange': exchange.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exchanges_bp.route('/<int:exchange_id>/rate', methods=['POST'])
@token_required
def rate_exchange(exchange_id):
    """Rate an exchange"""
    exchange = Exchange.query.get(exchange_id)
    
    if not exchange:
        return jsonify({'error': 'Exchange not found'}), 404
    
    # Check if user is involved
    if exchange.borrower_id != g.user_id and exchange.tool_owner_id != g.user_id:
        return jsonify({'error': 'You are not authorized'}), 403
    
    if exchange.status != 'completed':
        return jsonify({'error': 'Can only rate completed exchanges'}), 400
    
    if exchange.rating:
        return jsonify({'error': 'Exchange already rated'}), 400
    
    data = request.get_json()
    
    if not data.get('rating'):
        return jsonify({'error': 'Rating is required'}), 400
    
    rating = float(data['rating'])
    if rating < 1 or rating > 5:
        return jsonify({'error': 'Rating must be between 1 and 5'}), 400
    
    try:
        exchange.rating = rating
        exchange.review = data.get('review', '')
        db.session.commit()
        
        return jsonify({
            'message': 'Exchange rated successfully',
            'exchange': exchange.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
