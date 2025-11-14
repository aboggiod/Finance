"""
Flask Application Factory
"""
import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
    LIMITER_AVAILABLE = True
except ImportError:
    LIMITER_AVAILABLE = False

from .config import config
from .models import db
from .services.email_service import mail
from .services.auth_service import bcrypt


# Extensions
jwt = JWTManager()
migrate = Migrate()

if LIMITER_AVAILABLE:
    limiter = Limiter(
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"],
        storage_uri="memory://"
    )
else:
    limiter = None


def create_app(config_name=None):
    """
    Application factory

    Args:
        config_name: Configuration name (development, production, testing)

    Returns:
        Flask app instance
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__,
                template_folder='../../frontend/templates',
                static_folder='../../frontend/static')

    # Load configuration
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)
    CORS(app)

    # Initialize rate limiter if enabled and available
    if app.config.get('RATE_LIMIT_ENABLED') and limiter:
        limiter.init_app(app)

    # Setup logging
    setup_logging(app)

    # Register blueprints
    register_blueprints(app)

    # Register error handlers
    register_error_handlers(app)

    # Security headers
    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

    # Health check endpoint
    @app.route('/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'version': '1.0.0'
        }), 200

    return app


def register_blueprints(app):
    """Register Flask blueprints"""
    from .routes import auth, bills, credit, income, plaid, goals, subscriptions, analytics, documents, settings

    # API v1 routes
    app.register_blueprint(auth.bp, url_prefix='/api/v1/auth')
    app.register_blueprint(bills.bp, url_prefix='/api/v1/bills')
    app.register_blueprint(credit.bp, url_prefix='/api/v1/credit')
    app.register_blueprint(income.bp, url_prefix='/api/v1/income')
    app.register_blueprint(plaid.bp, url_prefix='/api/v1/plaid')
    app.register_blueprint(goals.bp, url_prefix='/api/v1/goals')
    app.register_blueprint(subscriptions.bp, url_prefix='/api/v1/subscriptions')
    app.register_blueprint(analytics.bp, url_prefix='/api/v1/analytics')
    app.register_blueprint(documents.bp, url_prefix='/api/v1/documents')
    app.register_blueprint(settings.bp, url_prefix='/api/v1/settings')

    # Frontend routes (if serving from Flask)
    from .routes import frontend
    app.register_blueprint(frontend.bp)


def register_error_handlers(app):
    """Register error handlers"""

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Bad request'}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'error': 'Unauthorized'}), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({'error': 'Forbidden'}), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'Internal error: {error}')
        return jsonify({'error': 'Internal server error'}), 500


def setup_logging(app):
    """Setup application logging"""
    if not app.debug and not app.testing:
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.mkdir('logs')

        # File handler
        file_handler = RotatingFileHandler(
            'logs/finance_app.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )

        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))

        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info('Finance application startup')
