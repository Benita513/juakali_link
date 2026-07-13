
"""
JuaKali Link - Tool Management Routes
"""

from flask import Blueprint, request, jsonify, g
from models import Tool, User
from database import db
from routes.auth import token_required

tools_bp = Blueprint('tools', __name__)

@tools_bp.route('/', methods=['POST'])
@token_required
def create_tool():
    """Create a new tool listing"""
    data = request.get_json()
    
    # Validate required fields
    required = ['name', 'category', 'daily_rate']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Validate rates
    if float(data['daily_rate']) <= 0:
        return jsonify({'error': 'Daily rate must be greater than 0'}), 400
    
    # Calculate deposit (30% of tool value or user specified)
    if data.get('deposit_amount'):
        deposit = float(data['deposit_amount'])
    else:
        # If tool value is provided, use 30% of it
        if data.get('value'):
            deposit = float(data['value']) * 0.3
        else:
            deposit = float(data['daily_rate']) * 5  # Default: 5 days rent as deposit
    
    tool = Tool(
        owner_id=g.user_id,
        name=data['name'],
        category=data['category'],
        description=data.get('description', ''),
        daily_rate=float(data['daily_rate']),
        deposit_amount=deposit,
        condition=data.get('condition', 'Good'),
        location=data.get('location', g.user.location or 'Kariobangi'),
        images=data.get('images', []),
        specifications=data.get('specifications', {}),
        is_available=True
    )
    
    try:
        db.session.add(tool)
        db.session.commit()
        
        return jsonify({
            'message': 'Tool listed successfully',
            'tool': tool.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/', methods=['GET'])
def get_tools():
    """Get all tools with optional filters"""
    # Parse query parameters
    category = request.args.get('category')
    location = request.args.get('location')
    max_rate = request.args.get('max_rate')
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    query = Tool.query.filter_by(is_available=True)
    
    if category:
        query = query.filter_by(category=category)
    if location:
        query = query.filter(Tool.location.ilike(f'%{location}%'))
    if max_rate:
        query = query.filter(Tool.daily_rate <= float(max_rate))
    
    tools = query.offset(offset).limit(limit).all()
    
    return jsonify({
        'tools': [tool.to_dict() for tool in tools],
        'count': len(tools)
    })

@tools_bp.route('/search', methods=['GET'])
def search_tools():
    """Search tools by name or description"""
    query_text = request.args.get('q', '')
    if not query_text:
        return jsonify({'error': 'Search query required'}), 400
    
    limit = request.args.get('limit', 20, type=int)
    
    tools = Tool.query.filter(
        (Tool.name.ilike(f'%{query_text}%')) |
        (Tool.description.ilike(f'%{query_text}%'))
    ).filter_by(is_available=True).limit(limit).all()
    
    return jsonify({
        'tools': [tool.to_dict() for tool in tools],
        'count': len(tools),
        'query': query_text
    })

@tools_bp.route('/<int:tool_id>', methods=['GET'])
def get_tool(tool_id):
    """Get tool details by ID"""
    tool = Tool.query.get(tool_id)
    
    if not tool:
        return jsonify({'error': 'Tool not found'}), 404
    
    return jsonify({'tool': tool.to_dict()})

@tools_bp.route('/<int:tool_id>', methods=['PUT'])
@token_required
def update_tool(tool_id):
    """Update tool details"""
    tool = Tool.query.get(tool_id)
    
    if not tool:
        return jsonify({'error': 'Tool not found'}), 404
    
    # Check ownership
    if tool.owner_id != g.user_id:
        return jsonify({'error': 'You can only update your own tools'}), 403
    
    data = request.get_json()
    
    # Allowed fields to update
    allowed_fields = ['name', 'category', 'description', 'daily_rate', 
                     'deposit_amount', 'condition', 'location', 
                     'is_available', 'images', 'specifications']
    
    for field in allowed_fields:
        if field in data:
            setattr(tool, field, data[field])
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Tool updated successfully',
            'tool': tool.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/<int:tool_id>', methods=['DELETE'])
@token_required
def delete_tool(tool_id):
    """Delete a tool"""
    tool = Tool.query.get(tool_id)
    
    if not tool:
        return jsonify({'error': 'Tool not found'}), 404
    
    # Check ownership
    if tool.owner_id != g.user_id:
        return jsonify({'error': 'You can only delete your own tools'}), 403
    
    try:
        db.session.delete(tool)
        db.session.commit()
        return jsonify({'message': 'Tool deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@tools_bp.route('/my-tools', methods=['GET'])
@token_required
def get_my_tools():
    """Get current user's tools"""
    tools = Tool.query.filter_by(owner_id=g.user_id).all()
    
    return jsonify({
        'tools': [tool.to_dict() for tool in tools],
        'count': len(tools)
    })

@tools_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all tool categories"""
    categories = [
        'Welding', 'Cutting', 'Grinding', 'Drilling',
        'Air Tools', 'Construction', 'Automotive',
        'Electrical', 'Plumbing', 'Woodworking',
        'Painting', 'Measuring', 'Safety Equipment',
        'Generators', 'Compressors', 'Other'
    ]
    
    return jsonify({'categories': categories})
