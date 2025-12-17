"""
Role-Based Access Control (RBAC) decorators for Flask routes
"""
from functools import wraps
from flask import flash, redirect, url_for, request
from flask_login import current_user


def role_required(*allowed_roles):
    """
    Decorator to restrict access to specific roles
    Usage: @role_required('admin', 'farmer')
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('You must be logged in to access this page.', 'warning')
                return redirect(url_for('auth.login', next=request.url))
            
            if current_user.role not in allowed_roles:
                flash('Access denied. Insufficient permissions.', 'error')
                return redirect('/')
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    """Decorator to restrict access to admin users only"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('You must be logged in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        if current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'error')
            return redirect('/')
        
        return f(*args, **kwargs)
    return decorated_function


def farmer_required(f):
    """Decorator to restrict access to farmer users only"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('You must be logged in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        if current_user.role != 'farmer':
            flash('Access denied. Farmer privileges required.', 'error')
            return redirect('/')
        
        return f(*args, **kwargs)
    return decorated_function


def consultant_required(f):
    """Decorator to restrict access to consultant users only"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('You must be logged in to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        if current_user.role != 'consultant':
            flash('Access denied. Consultant privileges required.', 'error')
            return redirect('/')
        
        return f(*args, **kwargs)
    return decorated_function





