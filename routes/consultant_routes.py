from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from db import db
from models.consultant import ConsultantProfile, Message
from models.user import User
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.sample_data import CONSULTANT_SAMPLE_DATA
from utils.db_helpers import get_or_404, get

consultant_bp = Blueprint('consultant', __name__, template_folder='../templates/consultant')

@consultant_bp.route('/')
def consultant_list():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()

    query = ConsultantProfile.query.filter_by(approved=True)
    if q:
        query = query.filter(
            (ConsultantProfile.user.has(User.name.ilike(f"%{q}%"))) |
            (ConsultantProfile.bio.ilike(f"%{q}%")) |
            (ConsultantProfile.skills.ilike(f"%{q}%"))
        )
    if category:
        query = query.filter(ConsultantProfile.categories.ilike(f"%{category}%"))

    consultants = query.all()
    
    # Use sample data if database is empty
    if not consultants:
        # Filter sample data if search query or category exists
        filtered_samples = CONSULTANT_SAMPLE_DATA
        if q:
            filtered_samples = [c for c in filtered_samples if q.lower() in c.name.lower() or (c.bio and q.lower() in c.bio.lower()) or (c.skills and q.lower() in c.skills.lower())]
        if category:
            filtered_samples = [c for c in filtered_samples if any(category.lower() in cat.lower() for cat in c.categories)]
        consultants = filtered_samples
    
    return render_template('consultant_list.html', consultants=consultants, q=q, category=category)

@consultant_bp.route('/<int:consultant_id>')
def consultant_detail(consultant_id):
    # Try to get consultant from database
    consultant = get(ConsultantProfile, consultant_id)
    
    # If not found in database, try sample data
    if not consultant:
        sample_consultant = next((c for c in CONSULTANT_SAMPLE_DATA if c.id == consultant_id), None)
        if sample_consultant:
            consultant = sample_consultant
        else:
            flash('Consultant not found.', 'error')
            return redirect(url_for('consultant.consultant_list'))
    
    # Check if approved (only for database consultants)
    if hasattr(consultant, 'approved') and not consultant.approved:
        flash('Consultant not found.', 'error')
        return redirect(url_for('consultant.consultant_list'))

    return render_template('consultant_detail.html', consultant=consultant)

@consultant_bp.route('/apply', methods=['GET','POST'])
@login_required
def apply():
    # Check if user already has a consultant profile
    existing = ConsultantProfile.query.filter_by(user_id=current_user.id).first()
    if existing:
        flash('You have already applied to be a consultant.', 'info')
        return redirect(url_for('consultant.consultant_detail', consultant_id=existing.id))

    if request.method == 'POST':
        categories_str = request.form.get('categories', '').strip()
        bio = request.form.get('bio', '').strip()
        skills = request.form.get('skills', '').strip()
        contact_email = request.form.get('contact_email', '').strip()

        if not bio or len(bio) < 50:
            flash('Bio is required and must be at least 50 characters.', 'error')
            return render_template('consultant_apply.html')

        # Convert comma-separated categories to JSON list
        categories_list = [cat.strip() for cat in categories_str.split(',') if cat.strip()] if categories_str else []

        consultant = ConsultantProfile(
            user_id=current_user.id,
            bio=bio,
            skills=skills,
            contact_email=contact_email or current_user.email,
            approved=False
        )
        consultant.set_categories(categories_list)
        
        db.session.add(consultant)
        db.session.commit()
        flash('Consultant application submitted for approval!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('consultant_apply.html')

@consultant_bp.route('/<int:consultant_id>/contact', methods=['GET','POST'])
@login_required
def contact_consultant(consultant_id):
    """Handle consultant contact form submission"""
    try:
        # Try to get consultant from database
        consultant = get(ConsultantProfile, consultant_id)
        
        # If not found in database, check sample data
        if not consultant:
            sample_consultant = next((c for c in CONSULTANT_SAMPLE_DATA if c.id == consultant_id), None)
            if sample_consultant:
                flash('This is a sample consultant. Please contact approved consultants.', 'info')
                return redirect(url_for('consultant.consultant_detail', consultant_id=consultant_id))
            else:
                flash('Consultant not found.', 'error')
                return redirect(url_for('consultant.consultant_list'))
        
        # Check if approved (only for database consultants)
        if hasattr(consultant, 'approved') and not consultant.approved:
            flash('This consultant has not been approved yet.', 'error')
            return redirect(url_for('consultant.consultant_list'))

        if request.method == 'POST':
            subject = request.form.get('subject', '').strip()
            message_text = request.form.get('message', '').strip()

            if not subject or not message_text:
                flash('Subject and message are required.', 'error')
                return redirect(url_for('consultant.consultant_detail', consultant_id=consultant_id))

            # Validate consultant has a user
            if not consultant.user_id:
                flash('Invalid consultant profile.', 'error')
                return redirect(url_for('consultant.consultant_list'))

            try:
                message = Message(
                    sender_id=current_user.id,
                    receiver_id=consultant.user_id,
                    subject=subject,
                    message=message_text
                )
                db.session.add(message)
                db.session.commit()

                # In a real app, you might send an email here
                # For now, just log it
                current_app.logger.info(f"Message sent from user {current_user.id} to consultant {consultant_id}")
                
                flash('Message sent successfully!', 'success')
                return redirect(url_for('consultant.consultant_detail', consultant_id=consultant_id))
            except Exception as e:
                db.session.rollback()
                current_app.logger.error(f"Error sending message: {e}")
                flash('Error sending message. Please try again.', 'error')
                return redirect(url_for('consultant.consultant_detail', consultant_id=consultant_id))

        # GET request - redirect to detail page where contact form is located
        return redirect(url_for('consultant.consultant_detail', consultant_id=consultant_id))
    except Exception as e:
        current_app.logger.error(f"Error in contact_consultant: {e}")
        flash('An error occurred. Please try again.', 'error')
        return redirect(url_for('consultant.consultant_list'))
