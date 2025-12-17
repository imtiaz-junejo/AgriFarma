import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Security: Use environment variable for SECRET_KEY in production
    SECRET_KEY = os.environ.get('SECRET_KEY')
    if not SECRET_KEY:
        import secrets
        SECRET_KEY = secrets.token_hex(32)  # Generate secure key for development
        print("⚠️  WARNING: Using auto-generated SECRET_KEY. Set SECRET_KEY env var in production!")
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.join(basedir, 'database', 'agrifarma.db')}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session security settings
    SESSION_COOKIE_SECURE = os.environ.get('SESSION_COOKIE_SECURE', 'False').lower() == 'true'  # Set True when using HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # File upload settings
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    PRODUCTS_UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads', 'products')
    AVATARS_UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads', 'avatars')
    BLOG_UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads', 'blog')
    STORIES_UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads', 'stories')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Ensure upload directories exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(PRODUCTS_UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(AVATARS_UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(BLOG_UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(STORIES_UPLOAD_FOLDER, exist_ok=True)

    # Flask-Login settings
    LOGIN_VIEW = 'auth.login'
    LOGIN_MESSAGE = 'Please log in to access this page.'
    LOGIN_MESSAGE_CATEGORY = 'warning'

    # Email settings (for future SMTP integration)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'localhost')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', '1', 'yes']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@agrifarma.com')

    # Pagination settings
    POSTS_PER_PAGE = 10
    PRODUCTS_PER_PAGE = 16
    THREADS_PER_PAGE = 20

    # Admin settings
    ADMIN_EMAIL = 'admin@agrifarma.com'