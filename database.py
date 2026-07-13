"""
JuaKali Link - Database Setup
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime

# Initialize SQLAlchemy
db = SQLAlchemy()

# Initialize Migrate
migrate = Migrate()

# Import models to ensure they're registered
from models import User, Tool, Exchange, Transaction, Emergency, Notification, Rating, ActivityLog

def init_db(app):
    """Initialize database with app"""
    db.init_app(app)
    migrate.init_app(app, db)
    
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Create default admin if not exists
        create_default_admin()

def create_default_admin():
    """Create default admin user if not exists"""
    from models import User
    
    admin = User.query.filter_by(phone_number='254700000000').first()
    if not admin:
        admin = User(
            phone_number='254700000000',
            email='admin@juakali.link',
            full_name='System Administrator',
            role='admin',
            is_verified=True,
            is_active=True
        )
        admin.set_password('Admin@2026')
        db.session.add(admin)
        db.session.commit()
        print("✅ Default admin created: phone=254700000000, password=Admin@2026")
