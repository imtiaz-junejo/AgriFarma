from db import db
from datetime import datetime
import json

class Blog(db.Model):
    """Blog post model"""
    __tablename__ = 'blog'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(100))
    attachments = db.Column(db.Text)  # JSON list of file paths
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_published = db.Column(db.Boolean, default=False)

    author = db.relationship('User', backref='blogs')

    def __repr__(self):
        return f'<Blog {self.title}>'

    def get_attachments(self):
        """Return list of attachment paths"""
        if self.attachments:
            try:
                return json.loads(self.attachments)
            except:
                return []
        return []

    def set_attachments(self, attachments_list):
        """Set attachments as JSON string"""
        self.attachments = json.dumps(attachments_list) if attachments_list else None


class BlogComment(db.Model):
    """Blog comment model"""
    __tablename__ = 'blog_comment'

    id = db.Column(db.Integer, primary_key=True)
    blog_id = db.Column(db.Integer, db.ForeignKey('blog.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    author_name = db.Column(db.String(120))  # For anonymous comments
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    blog = db.relationship('Blog', backref='comments')
    author = db.relationship('User', foreign_keys=[author_id], backref='blog_comments')

    def __repr__(self):
        return f'<BlogComment {self.id}>'


# Keep the old Story model for backward compatibility with stories routes
class Story(db.Model):
    """Legacy story model for success stories"""
    __tablename__ = 'story'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(200))
    author_name = db.Column(db.String(120))
    author_email = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Story {self.title}>'




















