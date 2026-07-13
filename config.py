"""
JuaKali Link - Configuration
"""

import os
from datetime import timedelta
from dotenv import load_dotenv
from urllib.parse import quote_plus

# Load environment variables
load_dotenv()

class Config:
    """Base configuration"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.environ.get('DEBUG', True)
    
    # Database - PostgreSQL
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', 5432)
    DB_NAME = os.environ.get('DB_NAME', 'juakali_db')
    DB_USER = os.environ.get('DB_USER', 'juakali_user')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'JuaKali@2026')
    
    # SQLAlchemy URI
    SQLALCHEMY_DATABASE_URI = (
    f"postgresql+psycopg://{DB_USER}:{quote_plus(DB_PASSWORD)}@"
    f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # CORS
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:5000,http://localhost:3000').split(',')
    
    # M-Pesa
    MPESA_CONSUMER_KEY = os.environ.get('MPESA_CONSUMER_KEY', '')
    MPESA_CONSUMER_SECRET = os.environ.get('MPESA_CONSUMER_SECRET', '')
    MPESA_PASSKEY = os.environ.get('MPESA_PASSKEY', '')
    MPESA_SHORTCODE = os.environ.get('MPESA_SHORTCODE', '174379')
    MPESA_ENVIRONMENT = os.environ.get('MPESA_ENVIRONMENT', 'sandbox')
    MPESA_CALLBACK_URL = os.environ.get('MPESA_CALLBACK_URL', 'https://your-domain.com/api/mpesa/callback')
    
    # Africa's Talking
    AT_API_KEY = os.environ.get('AT_API_KEY', '')
    AT_USERNAME = os.environ.get('AT_USERNAME', 'sandbox')
    AT_SMS_SENDER_ID = os.environ.get('AT_SMS_SENDER_ID', 'JUAKALI')
    
    # App Settings
    MAX_DISTANCE_KM = int(os.environ.get('MAX_DISTANCE_KM', 5))
    DEFAULT_DEPOSIT_RATE = float(os.environ.get('DEFAULT_DEPOSIT_RATE', 0.3))
    EMERGENCY_RESPONSE_TIME = int(os.environ.get('EMERGENCY_RESPONSE_TIME', 15))

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
SQLALCHEMY_DATABASE_URI = f"postgresql+psycopg://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}"
class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'https://your-domain.com').split(',')

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
