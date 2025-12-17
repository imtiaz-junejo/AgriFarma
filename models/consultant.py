from db import db
from datetime import datetime
import json

class ConsultantProfile(db.Model):
    """Consultant profile model"""
    __tablename__ = 'consultant_profile'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    categories = db.Column(db.Text)  # JSON list of categories
    bio = db.Column(db.Text)
    skills = db.Column(db.Text)
    approved = db.Column(db.Boolean, default=False)
    contact_email = db.Column(db.String(120))

    user = db.relationship('User', backref='consultant_profile')

    def __repr__(self):
        return f'<ConsultantProfile {self.user.name if self.user else self.id}>'

    def get_categories(self):
        """Return list of categories"""
        if self.categories:
            try:
                return json.loads(self.categories)
            except:
                return []
        return []

    def set_categories(self, categories_list):
        """Set categories as JSON string"""
        self.categories = json.dumps(categories_list) if categories_list else None


class Message(db.Model):
    """Contact message model"""
    __tablename__ = 'message'

    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read = db.Column(db.Boolean, default=False)

    sender = db.relationship('User', foreign_keys=[sender_id], backref='sent_messages')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='received_messages')

    def __repr__(self):
        return f'<Message {self.subject}>'
