"""
Database helper functions for SQLAlchemy 2.x compatibility
"""
from flask import abort
from db import db


def get_or_404(model, id):
    """
    SQLAlchemy 2.x compatible get_or_404 replacement
    Returns the model instance or raises 404
    """
    instance = db.session.get(model, id)
    if instance is None:
        abort(404)
    return instance


def get(model, id):
    """
    SQLAlchemy 2.x compatible get replacement
    Returns the model instance or None
    """
    return db.session.get(model, id)





