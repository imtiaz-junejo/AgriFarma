from db import db


class BlogCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)

    def __repr__(self):
        return f'<BlogCategory {self.name}>'


class BlogSubCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('blog_category.id'), nullable=False)
    category = db.relationship('BlogCategory', backref='subcategories')

    def __repr__(self):
        return f'<BlogSubCategory {self.name}>'

















