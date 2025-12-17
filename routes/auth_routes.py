from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_user, logout_user, login_required, current_user
from db import db
from models.user import User, ExpertiseLevel
from forms.register_form import RegisterForm
from forms.login_form import LoginForm
import os
import uuid
from werkzeug.utils import secure_filename

auth_bp = Blueprint('auth', __name__, template_folder='../templates/auth', static_folder='../static')

# Role-based access decorators
def admin_required(f):
    """Decorator to require admin role"""
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            flash('Admin access required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

def consultant_required(f):
    """Decorator to require consultant role"""
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_consultant():
            flash('Consultant access required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    """Handle user registration"""
    form = RegisterForm()
    if form.validate_on_submit():
        # Check if user already exists
        existing = db.session.query(User).filter_by(email=form.email.data).first()
        if existing:
            flash('Email already registered!', 'error')
            return render_template('register.html', form=form)

        # Create new user
        user = User(
            name=form.name.data,
            email=form.email.data,
            mobile=form.mobile.data or '',
            location_city=form.location_city.data or '',
            location_state=form.location_state.data or '',
            location_country=form.location_country.data or '',
            profession=form.profession.data or '',
            expertise_level=form.expertise_level.data if form.expertise_level.data else 'beginner',  # Use string value
            role=form.role.data if hasattr(form, 'role') and form.role.data else 'user'
        )

        # Set password hash using Werkzeug
        user.set_password(form.password.data)

        # Handle profile picture upload
        file = request.files.get('picture')
        if file and file.filename:
            filename = secure_filename(file.filename)
            ext = os.path.splitext(filename)[1].lower()
            if ext in ['.jpg','.jpeg','.png','.gif','.webp']:
                unique = f"{uuid.uuid4().hex}{ext}"
                avatar_folder = current_app.config.get('AVATARS_UPLOAD_FOLDER', os.path.join(current_app.root_path, 'static', 'uploads', 'avatars'))
                os.makedirs(avatar_folder, exist_ok=True)
                save_path = os.path.join(avatar_folder, unique)
                file.save(save_path)
                user.picture_path = f"uploads/avatars/{unique}"

        # Save user to database
        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please login to continue.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html', form=form)

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    """Handle user login"""
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        # Find user by email
        user = db.session.query(User).filter_by(email=form.email.data).first()

        # Verify password using Werkzeug
        if user and user.check_password(form.password.data):
            # Check if user account is active
            if not user.is_active:
                flash('Your account has been deactivated. Please contact support.', 'error')
                return render_template('login.html', form=form)

            # Log user in with Flask-Login
            login_user(user, remember=True)  # Remember login across sessions

            flash('Logged in successfully.', 'success')

            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            else:
                # Role-based redirect
                if user.is_admin():
                    return redirect(url_for('admin.dashboard'))
                else:
                    return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html', form=form)

@auth_bp.route('/logout')
@login_required
def logout():
    """Handle user logout"""
    logout_user()  # Flask-Login logout
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('home'))

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    # Stub implementation - in real app, send email
    if request.method == 'POST':
        email = request.form.get('email')
        # TODO: Implement email sending
        flash('Password reset link sent to your email (stub).', 'info')
        return redirect(url_for('auth.login'))
    return render_template('reset_password.html')
