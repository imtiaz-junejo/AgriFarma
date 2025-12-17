from db import db
from datetime import datetime

class Post(db.Model):
    """Forum thread/post model"""
    __tablename__ = 'post'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category = db.Column(db.String(100))
    subcategory = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = db.Column(db.Boolean, default=False)

    author = db.relationship('User', backref='posts')

    def __repr__(self):
        return f'<Post {self.title}>'


class Reply(db.Model):
    """Forum reply model with support for nested replies"""
    __tablename__ = 'reply'

    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('reply.id'), nullable=True)  # Self-referential for nested replies
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    post = db.relationship('Post', backref='replies')
    author = db.relationship('User', backref='replies')
    
    # Self-referential relationship for nested replies
    # parent is many-to-one (one parent per reply) - use select lazy loading (default)
    parent = db.relationship('Reply', remote_side=[id], lazy='select', foreign_keys=[parent_id], overlaps='children')
    # children is one-to-many (multiple children per reply) - use dynamic for lazy loading
    children = db.relationship('Reply', lazy='dynamic', foreign_keys=[parent_id], cascade='all, delete-orphan', overlaps='parent')
    
    def __repr__(self):
        return f'<Reply {self.id}>'
    
    def get_children(self):
        """Get all child replies (replies to this reply)"""
        return db.session.query(Reply).filter_by(parent_id=self.id).order_by(Reply.created_at.asc()).all()
    
    def is_top_level(self):
        """Check if this is a top-level reply (not a reply to another reply)"""
        return self.parent_id is None
