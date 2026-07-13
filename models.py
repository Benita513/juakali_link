"""
JuaKali Link - Database Models
"""

from database import db
from datetime import datetime
import bcrypt
import jwt
from flask import current_app
import json

class User(db.Model):
    """User model"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    phone_number = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True)
    full_name = db.Column(db.String(100), nullable=False)
    id_number = db.Column(db.String(20))
    location = db.Column(db.String(200))
    latitude = db.Column(db.DECIMAL(10, 8))
    longitude = db.Column(db.DECIMAL(11, 8))
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='artisan')
    is_verified = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    rating = db.Column(db.DECIMAL(3, 2), default=0.0)
    total_ratings = db.Column(db.Integer, default=0)
    total_loans = db.Column(db.Integer, default=0)
    successful_returns = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tools = db.relationship('Tool', backref='owner', lazy=True, foreign_keys='Tool.owner_id')
    borrowed_exchanges = db.relationship('Exchange', backref='borrower', lazy=True, foreign_keys='Exchange.borrower_id')
    owned_exchanges = db.relationship('Exchange', backref='tool_owner', lazy=True, foreign_keys='Exchange.tool_owner_id')
    emergencies = db.relationship('Emergency', backref='reporter', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Check password"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def generate_token(self):
        """Generate JWT token"""
        payload = {
            'user_id': self.id,
            'exp': datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
        }
        return jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    
    @staticmethod
    def verify_token(token):
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
            return payload['user_id']
        except:
            return None
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'phone_number': self.phone_number,
            'email': self.email,
            'full_name': self.full_name,
            'location': self.location,
            'role': self.role,
            'is_verified': self.is_verified,
            'is_active': self.is_active,
            'rating': float(self.rating) if self.rating else 0.0,
            'total_ratings': self.total_ratings,
            'total_loans': self.total_loans,
            'successful_returns': self.successful_returns,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Tool(db.Model):
    """Tool model"""
    __tablename__ = 'tools'
    
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    daily_rate = db.Column(db.DECIMAL(10, 2), nullable=False)
    deposit_amount = db.Column(db.DECIMAL(10, 2), nullable=False)
    condition = db.Column(db.String(20), default='Good')
    location = db.Column(db.String(200))
    latitude = db.Column(db.DECIMAL(10, 8))
    longitude = db.Column(db.DECIMAL(11, 8))
    is_available = db.Column(db.Boolean, default=True)
    images = db.Column(db.JSON, default=list)
    specifications = db.Column(db.JSON, default=dict)
    rating = db.Column(db.DECIMAL(3, 2), default=0.0)
    total_borrows = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    exchanges = db.relationship('Exchange', backref='tool', lazy=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'owner_id': self.owner_id,
            'owner_name': self.owner.full_name if self.owner else None,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'daily_rate': float(self.daily_rate),
            'deposit_amount': float(self.deposit_amount),
            'condition': self.condition,
            'location': self.location,
            'is_available': self.is_available,
            'images': self.images or [],
            'specifications': self.specifications or {},
            'rating': float(self.rating) if self.rating else 0.0,
            'total_borrows': self.total_borrows,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Exchange(db.Model):
    """Exchange/Borrowing model"""
    __tablename__ = 'exchanges'
    
    id = db.Column(db.Integer, primary_key=True)
    tool_id = db.Column(db.Integer, db.ForeignKey('tools.id', ondelete='CASCADE'), nullable=False)
    borrower_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    tool_owner_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_amount = db.Column(db.DECIMAL(10, 2), nullable=False)
    deposit_paid = db.Column(db.DECIMAL(10, 2), default=0.0)
    status = db.Column(db.String(20), default='pending')
    location = db.Column(db.String(200))
    notes = db.Column(db.Text)
    rating = db.Column(db.DECIMAL(3, 2))
    review = db.Column(db.Text)
    return_condition = db.Column(db.Text)
    returned_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='exchange', lazy=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'tool_id': self.tool_id,
            'tool_name': self.tool.name if self.tool else None,
            'borrower_id': self.borrower_id,
            'borrower_name': self.borrower.full_name if self.borrower else None,
            'tool_owner_id': self.tool_owner_id,
            'owner_name': self.tool_owner.full_name if self.tool_owner else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'total_amount': float(self.total_amount),
            'deposit_paid': float(self.deposit_paid),
            'status': self.status,
            'location': self.location,
            'notes': self.notes,
            'rating': float(self.rating) if self.rating else None,
            'review': self.review,
            'return_condition': self.return_condition,
            'returned_at': self.returned_at.isoformat() if self.returned_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Transaction(db.Model):
    """Transaction model (M-Pesa)"""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    exchange_id = db.Column(db.Integer, db.ForeignKey('exchanges.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.DECIMAL(10, 2), nullable=False)
    mpesa_code = db.Column(db.String(50), unique=True)
    status = db.Column(db.String(20), default='pending')
    reference = db.Column(db.String(100))
    extra_data = db.Column(db.JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Emergency(db.Model):
    """Emergency model"""
    __tablename__ = 'emergencies'
    
    id = db.Column(db.Integer, primary_key=True)
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    tool_id = db.Column(db.Integer, db.ForeignKey('tools.id', ondelete='SET NULL'))
    exchange_id = db.Column(db.Integer, db.ForeignKey('exchanges.id', ondelete='SET NULL'))
    type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200))
    latitude = db.Column(db.DECIMAL(10, 8))
    longitude = db.Column(db.DECIMAL(11, 8))
    priority = db.Column(db.String(20), default='medium')
    status = db.Column(db.String(20), default='active')
    resolution_notes = db.Column(db.Text)
    resolved_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Notification(db.Model):
    """Notification model"""
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    data = db.Column(db.JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Rating(db.Model):
    """Rating model"""
    __tablename__ = 'ratings'
    
    id = db.Column(db.Integer, primary_key=True)
    exchange_id = db.Column(db.Integer, db.ForeignKey('exchanges.id', ondelete='CASCADE'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    reviewee_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    rating = db.Column(db.DECIMAL(3, 2), nullable=False)
    comment = db.Column(db.Text)
    categories = db.Column(db.JSON, default=dict)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ActivityLog(db.Model):
    """Activity log model"""
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    action = db.Column(db.String(50), nullable=False)
    details = db.Column(db.JSON, default=dict)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
