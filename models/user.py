from db import db
from datetime import datetime
from enum import Enum
from flask_login import UserMixin

class ExpertiseLevel(Enum):
    BEGINNER = 'beginner'
    INTERMEDIATE = 'intermediate'
    EXPERT = 'expert'

class User(UserMixin, db.Model):
    """User model with Flask-Login integration"""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    mobile = db.Column(db.String(50))
    location_city = db.Column(db.String(100))
    location_state = db.Column(db.String(100))
    location_country = db.Column(db.String(100))
    profession = db.Column(db.String(80))
    expertise_level = db.Column(db.String(20), default='beginner')  # Store as string to avoid enum issues
    password_hash = db.Column(db.String(200), nullable=False)
    picture_path = db.Column(db.String(200))
    role = db.Column(db.String(20), default='user')  # user, admin, consultant
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    is_approved = db.Column(db.Boolean, default=False)  # for consultants

    def __repr__(self):
        return f'<User {self.email}>'

    # Flask-Login required methods (inherited from UserMixin, but explicitly defined for clarity)
    def get_id(self):
        """Return the user ID as a string for Flask-Login"""
        return str(self.id)

    @property
    def is_authenticated(self):
        """Return True if the user is authenticated"""
        return True

    @property
    def is_active(self):
        """Return True if the user account is active"""
        return self.__dict__.get('is_active', True)

    @is_active.setter
    def is_active(self, value):
        self.__dict__['is_active'] = value

    @property
    def is_anonymous(self):
        """Return True if the user is anonymous"""
        return False

    def set_password(self, password):
        """Set password hash using Werkzeug"""
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check password against hash using Werkzeug"""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

    def has_role(self, role):
        """Check if user has a specific role"""
        return self.role == role

    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'

    def is_consultant(self):
        """Check if user is consultant"""
        return self.role == 'consultant'
