from db import db
from datetime import datetime
import json

class Product(db.Model):
    __tablename__ = 'product'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    seller_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    images = db.Column(db.Text)  # JSON list of image paths
    category = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    seller = db.relationship('User', backref='products')

    def __repr__(self):
        return f'<Product {self.title}>'

    def get_images(self):
        """Return list of image paths"""
        if self.images:
            try:
                return json.loads(self.images)
            except:
                return []
        return []

    def set_images(self, image_list):
        """Set images as JSON string"""
        self.images = json.dumps(image_list) if image_list else None


class Order(db.Model):
    """Order model for marketplace"""
    __tablename__ = 'order'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    items = db.Column(db.Text, nullable=False)  # JSON: [{'product_id': 1, 'qty': 2, 'price': 10.0}, ...]
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, paid, shipped, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='orders')

    def __repr__(self):
        return f'<Order {self.id}>'

    def get_items(self):
        """Return list of order items"""
        if self.items:
            try:
                return json.loads(self.items)
            except:
                return []
        return []

    def set_items(self, items_list):
        """Set items as JSON string"""
        self.items = json.dumps(items_list) if items_list else None
