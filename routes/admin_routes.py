from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, Response
from flask_login import login_required, current_user
from db import db
from models.user import User
from models.post import Post
from models.product import Product, Order
from models.consultant import ConsultantProfile
from models.story import Blog
import os
import uuid
from werkzeug.utils import secure_filename
from sqlalchemy import func, extract
import pandas as pd
from io import StringIO
from datetime import datetime, timedelta
from utils.db_helpers import get_or_404, get
from utils.rbac import admin_required

admin_bp = Blueprint('admin', __name__, template_folder='../templates/admin')

@admin_bp.route('/')
@admin_required
def dashboard():

    # Statistics
    total_users = User.query.count()
    total_posts = Post.query.count()
    total_products = Product.query.count()
    total_consultants = ConsultantProfile.query.filter_by(approved=True).count()
    total_blogs = Blog.query.filter_by(is_published=True).count()

    # Low inventory alert
    low_inventory = Product.query.filter(Product.quantity <= 5, Product.is_active == True).all()

    # Recent orders (last 30 days) - sales chart data
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_orders_query = db.session.query(
        func.date(Order.created_at).label('date'),
        func.sum(Order.total_amount).label('total')
    ).filter(Order.created_at >= thirty_days_ago, Order.status.in_(['paid', 'shipped'])).group_by(func.date(Order.created_at)).order_by(func.date(Order.created_at)).all()

    # Prepare chart data
    chart_labels = [order.date.strftime('%Y-%m-%d') if order.date else '' for order in recent_orders_query]
    chart_data = [float(order.total) if order.total else 0.0 for order in recent_orders_query]
    
    # If no data, provide empty arrays
    if not chart_labels:
        chart_labels = []
        chart_data = []

    return render_template('admin/dashboard.html',
                         total_users=total_users,
                         total_posts=total_posts,
                         total_products=total_products,
                         total_consultants=total_consultants,
                         total_blogs=total_blogs,
                         low_inventory=low_inventory,
                         chart_labels=chart_labels,
                         chart_data=chart_data)

@admin_bp.route('/manage_users')
@admin_required
def manage_users():

    q = request.args.get('q', '', type=str).strip()
    role = request.args.get('role', '', type=str).strip()
    sort = request.args.get('sort', 'newest', type=str)
    page = request.args.get('page', 1, type=int)
    per_page = 10

    query = User.query
    if q:
        like = f"%{q}%"
        query = query.filter((User.name.ilike(like)) | (User.email.ilike(like)) | (User.profession.ilike(like)))
    if role:
        query = query.filter(User.role == role)

    if sort == 'name_asc':
        query = query.order_by(User.name.asc())
    elif sort == 'name_desc':
        query = query.order_by(User.name.desc())
    elif sort == 'oldest':
        query = query.order_by(User.joined_at.asc())
    else:
        query = query.order_by(User.joined_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return render_template('admin/manage_users.html', users=pagination.items, pagination=pagination, q=q, role=role, sort=sort)

@admin_bp.route('/manage_users/update_role/<int:user_id>', methods=['POST'])
@admin_required
def update_user_role(user_id):

    user = get_or_404(User, user_id)
    new_role = request.form.get('role', 'user')
    if new_role not in ['user', 'admin', 'consultant']:
        flash('Invalid role selected.', 'error')
        return redirect(url_for('admin.manage_users'))

    user.role = new_role
    db.session.commit()
    flash('User role updated.', 'success')
    return redirect(url_for('admin.manage_users', **request.args))

@admin_bp.route('/manage_users/delete/<int:user_id>', methods=['POST'])
@admin_required
def delete_user(user_id):

    user = get_or_404(User, user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted.', 'success')
    return redirect(url_for('admin.manage_users', **request.args))

@admin_bp.route('/manage_users/update/<int:user_id>', methods=['POST'])
@admin_required
def update_user(user_id):

    user = get_or_404(User, user_id)
    # Update editable fields
    user.name = request.form.get('name', user.name)
    user.email = request.form.get('email', user.email)
    user.mobile = request.form.get('mobile', user.mobile)
    user.location_city = request.form.get('location_city', user.location_city)
    user.location_state = request.form.get('location_state', user.location_state)
    user.location_country = request.form.get('location_country', user.location_country)
    user.profession = request.form.get('profession', user.profession)
    user.expertise_level = request.form.get('expertise_level', user.expertise_level)

    file = request.files.get('picture')
    if file and file.filename:
        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()
        if ext in ['.jpg','.jpeg','.png','.gif','.webp']:
            unique = f"{uuid.uuid4().hex}{ext}"
            avatar_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars')
            os.makedirs(avatar_folder, exist_ok=True)
            save_path = os.path.join(avatar_folder, unique)
            file.save(save_path)
            user.picture_path = f"uploads/avatars/{unique}"

    db.session.commit()
    flash('User updated.', 'success')
    return redirect(url_for('admin.manage_users', **request.args))

# Consultant approval routes
@admin_bp.route('/consultants')
@admin_required
def manage_consultants():

    consultants = ConsultantProfile.query.all()
    return render_template('admin/manage_consultants.html', consultants=consultants)

@admin_bp.route('/consultants/approve/<int:consultant_id>', methods=['POST'])
@admin_required
def approve_consultant(consultant_id):

    consultant = get_or_404(ConsultantProfile, consultant_id)
    consultant.approved = True
    consultant.user.is_approved = True
    db.session.commit()
    flash('Consultant approved.', 'success')
    return redirect(url_for('admin.manage_consultants'))

@admin_bp.route('/consultants/reject/<int:consultant_id>', methods=['POST'])
@admin_required
def reject_consultant(consultant_id):

    consultant = get_or_404(ConsultantProfile, consultant_id)
    consultant.approved = False
    consultant.user.is_approved = False
    db.session.commit()
    flash('Consultant rejected.', 'success')
    return redirect(url_for('admin.manage_consultants'))

# Blog approval routes
@admin_bp.route('/blogs')
@admin_required
def manage_blogs():

    blogs = Blog.query.all()
    return render_template('admin/manage_blogs.html', blogs=blogs)

@admin_bp.route('/blogs/approve/<int:blog_id>', methods=['POST'])
@admin_required
def approve_blog(blog_id):

    blog = get_or_404(Blog, blog_id)
    blog.is_published = True
    db.session.commit()
    flash('Blog published.', 'success')
    return redirect(url_for('admin.manage_blogs'))

@admin_bp.route('/blogs/reject/<int:blog_id>', methods=['POST'])
@admin_required
def reject_blog(blog_id):

    blog = get_or_404(Blog, blog_id)
    blog.is_published = False
    db.session.commit()
    flash('Blog unpublished.', 'success')
    return redirect(url_for('admin.manage_blogs'))

@admin_bp.route('/blogs/delete/<int:blog_id>', methods=['POST'])
@admin_required
def delete_blog(blog_id):

    blog = get_or_404(Blog, blog_id)
    db.session.delete(blog)
    db.session.commit()
    flash('Blog deleted.', 'success')
    return redirect(url_for('admin.manage_blogs'))

# Orders management
@admin_bp.route('/orders')
@admin_required
def manage_orders():

    from models.product import Order
    page = request.args.get('page', 1, type=int)
    status = request.args.get('status', '', type=str).strip()
    per_page = 20

    query = Order.query
    if status:
        query = query.filter(Order.status == status)

    pagination = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return render_template('admin/manage_orders.html', orders=pagination.items, pagination=pagination, status=status)

@admin_bp.route('/orders/<int:order_id>/update_status', methods=['POST'])
@admin_required
def update_order_status(order_id):

    from models.product import Order
    order = get_or_404(Order, order_id)
    new_status = request.form.get('status', 'pending')
    if new_status not in ['pending', 'paid', 'shipped', 'cancelled']:
        flash('Invalid status.', 'error')
        return redirect(url_for('admin.manage_orders'))

    order.status = new_status
    db.session.commit()
    flash('Order status updated.', 'success')
    return redirect(url_for('admin.manage_orders'))

# Sales reports
@admin_bp.route('/reports/sales')
@admin_required
def sales_report():

    from models.product import Order
    from_date = request.args.get('from', (datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d'))
    to_date = request.args.get('to', datetime.utcnow().strftime('%Y-%m-%d'))

    # Parse dates
    try:
        from_dt = datetime.strptime(from_date, '%Y-%m-%d')
        to_dt = datetime.strptime(to_date, '%Y-%m-%d') + timedelta(days=1)
    except ValueError:
        flash('Invalid date format.', 'error')
        return redirect(url_for('admin.dashboard'))

    # Get orders in date range
    orders = Order.query.filter(Order.created_at >= from_dt, Order.created_at < to_dt).all()

    # Create CSV data
    if orders:
        data = [{
            'Order ID': order.id,
            'User': order.user.name if order.user else 'Unknown',
            'User Email': order.user.email if order.user else 'Unknown',
            'Total Amount': order.total_amount,
            'Status': order.status,
            'Date': order.created_at.strftime('%Y-%m-%d %H:%M:%S')
        } for order in orders]
        df = pd.DataFrame(data)
    else:
        # Empty dataframe with columns
        df = pd.DataFrame(columns=['Order ID', 'User', 'User Email', 'Total Amount', 'Status', 'Date'])
    
    output = StringIO()
    df.to_csv(output, index=False)
    
    response = Response(output.getvalue(), mimetype='text/csv')
    response.headers['Content-Disposition'] = f'attachment; filename=sales_report_{from_date}_to_{to_date}.csv'
    return response
