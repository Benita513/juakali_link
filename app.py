"""
JuaKali Link - Main Flask Application
"""

from flask import Flask, jsonify
from flask_cors import CORS
from config import config
from database import init_db, db

# Initialize Flask app
app = Flask(__name__)

# Load configuration
config_name = 'development'
app.config.from_object(config[config_name])

# Enable CORS
CORS(app, origins=app.config['CORS_ORIGINS'])

# Initialize database
init_db(app)

# Import and register blueprints
from routes.auth import auth_bp
from routes.tools import tools_bp
from routes.exchanges import exchanges_bp
from routes.emergency import emergency_bp
from routes.admin import admin_bp
from routes.ussd import ussd_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(tools_bp, url_prefix='/api/tools')
app.register_blueprint(exchanges_bp, url_prefix='/api/exchanges')
app.register_blueprint(emergency_bp, url_prefix='/api/emergency')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(ussd_bp, url_prefix='/ussd')

@app.route('/')
def home():
    """API home page"""
    return jsonify({
        'name': 'JuaKali Link API',
        'version': '1.0.0',
        'status': 'running',
        'environment': config_name,
        'database': 'PostgreSQL',
        'endpoints': {
            'auth': {
                'register': 'POST /api/auth/register',
                'login': 'POST /api/auth/login',
                'profile': 'GET /api/auth/me'
            },
            'tools': {
                'list': 'GET /api/tools',
                'create': 'POST /api/tools',
                'search': 'GET /api/tools/search',
                'update': 'PUT /api/tools/<id>',
                'delete': 'DELETE /api/tools/<id>',
                'my_tools': 'GET /api/tools/my-tools'
            },
            'exchanges': {
                'request': 'POST /api/exchanges/request',
                'list': 'GET /api/exchanges',
                'accept': 'POST /api/exchanges/<id>/accept',
                'decline': 'POST /api/exchanges/<id>/decline',
                'activate': 'POST /api/exchanges/<id>/active',
                'return': 'POST /api/exchanges/<id>/return',
                'confirm': 'POST /api/exchanges/<id>/confirm',
                'rate': 'POST /api/exchanges/<id>/rate'
            },
            'emergency': {
                'report': 'POST /api/emergency',
                'nearby': 'GET /api/emergency/nearby',
                'resolve': 'POST /api/emergency/<id>/resolve'
            },
            'admin': {
                'users': 'GET /api/admin/users',
                'approve': 'POST /api/admin/users/<id>/approve',
                'stats': 'GET /api/admin/stats'
            },
            'ussd': {
                'callback': 'POST /ussd/callback'
            }
        }
    })

@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """500 error handler"""
    return jsonify({'error': 'Internal server error'}), 500

@app.teardown_appcontext
def shutdown_session(error=None):
    """Close database session"""
    db.session.remove()

if __name__ == '__main__':
    print("=" * 60)
    print(" JuaKali Link API Server")
    print("=" * 60)
    print(f" Running on: http://localhost:5000")
    print(f" API Documentation: http://localhost:5000/")
    print(f" Database: PostgreSQL")
    print("=" * 60)

    app.run(
        debug=app.config['DEBUG'],
        host='0.0.0.0',
        port=5000
    )
