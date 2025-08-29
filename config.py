"""
Configuration settings for the Code Documentation Visualizer.
"""

import os
from pathlib import Path

# Base directory of the application
BASE_DIR = Path(__file__).parent


class Config:
    """Base configuration class."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or '10b870c52dcf5605ecbbc617183825c8d560a9554cbbb97ba8f85db433970392'
    
    # Upload settings
    UPLOAD_FOLDER = BASE_DIR / 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload size
    ALLOWED_EXTENSIONS = {'py', 'txt'}
    
    # Analysis settings
    MAX_FILES_PER_ANALYSIS = 100
    MAX_PROJECT_SIZE = 50 * 1024 * 1024  # 50MB max project size
    
    # Visualization settings
    DEFAULT_VISUALIZATION_WIDTH = 800
    DEFAULT_VISUALIZATION_HEIGHT = 600
    
    # Cache settings (for future use)
    CACHE_TYPE = 'simple'
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = 1800  # 30 minutes
    
    @staticmethod
    def init_app(app):
        """Initialize application with config."""
        # Ensure upload directory exists
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration."""
    
    DEBUG = True
    TESTING = False
    
    # Development-specific settings
    SEND_FILE_MAX_AGE_DEFAULT = 0  # Disable caching in development


class ProductionConfig(Config):
    """Production configuration."""
    
    DEBUG = False
    TESTING = False
    
    # Production-specific settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'fallback-production-key'
    
    # Security headers
    SECURITY_HEADERS = {
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block'
    }
    
    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        
        # Add security headers
        @app.after_request
        def after_request(response):
            for header, value in cls.SECURITY_HEADERS.items():
                response.headers[header] = value
            return response


class TestingConfig(Config):
    """Testing configuration."""
    
    DEBUG = True
    TESTING = True
    
    # Use in-memory database for testing
    UPLOAD_FOLDER = BASE_DIR / 'test_uploads'
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024  # 1MB for testing


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get configuration based on environment."""
    env = os.environ.get('FLASK_ENV', 'development')
    return config.get(env, config['default'])
