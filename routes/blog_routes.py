from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from db import db
from models.story import Blog, BlogComment
import os
import uuid
from werkzeug.utils import secure_filename
from sqlalchemy import or_
import sys
import os as os_module
sys.path.append(os_module.path.dirname(os_module.path.dirname(os.path.abspath(__file__))))
from utils.sample_data import BLOG_SAMPLE_DATA
from utils.db_helpers import get_or_404, get
from utils.rbac import admin_required

blog_bp = Blueprint('blog', __name__, template_folder='../templates/blog')

@blog_bp.route('/')
def blog_list():
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('POSTS_PER_PAGE', 10)

    query = Blog.query.filter_by(is_published=True)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Blog.title.ilike(like), Blog.content.ilike(like)))
    if category:
        query = query.filter(Blog.category.ilike(f"%{category}%"))

    pagination = query.order_by(Blog.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

    # Get trending blogs (most recent)
    trending = Blog.query.filter_by(is_published=True).order_by(Blog.created_at.desc()).limit(5).all()
    
    # Use sample data if database is empty
    blogs = pagination.items
    if not blogs and page == 1:
        # Filter sample data if search query or category exists
        filtered_samples = BLOG_SAMPLE_DATA
        if q:
            filtered_samples = [b for b in filtered_samples if q.lower() in b.title.lower() or q.lower() in b.content.lower()]
        if category:
            filtered_samples = [b for b in filtered_samples if category.lower() in b.category.lower()]
        blogs = filtered_samples[:per_page]
        # Create a mock pagination object
        class MockPagination:
            def __init__(self, items, page, per_page, total):
                self.items = items
                self.page = page
                self.per_page = per_page
                self.total = total
                self.pages = (total + per_page - 1) // per_page if total > 0 else 1
                self.has_prev = page > 1
                self.has_next = page < self.pages
                self.prev_num = page - 1 if self.has_prev else None
                self.next_num = page + 1 if self.has_next else None
            
            def iter_pages(self, left_edge=1, right_edge=1, left_current=2, right_current=2):
                """Generate page numbers for pagination"""
                last = self.pages
                for num in range(1, last + 1):
                    if num <= left_edge or (num > self.page - left_current - 1 and num < self.page + right_current) or num > last - right_edge:
                        yield num
                    elif num == left_edge + 1 or num == last - right_edge:
                        yield None
        pagination = MockPagination(blogs, 1, per_page, len(filtered_samples))
        # Use sample data for trending if empty
        if not trending:
            trending = BLOG_SAMPLE_DATA[:5]

    return render_template('blog/blog.html', blogs=blogs, pagination=pagination, q=q, category=category, trending=trending)

@blog_bp.route('/<int:blog_id>')
def blog_detail(blog_id):
    # Try to get blog from database
    blog = get(Blog, blog_id)
    
    # If not found in database, try sample data
    if not blog:
        sample_blog = next((b for b in BLOG_SAMPLE_DATA if b.id == blog_id), None)
        if sample_blog:
            blog = sample_blog
        else:
            flash('Blog not found.', 'error')
            return redirect(url_for('blog.blog_list'))
    
    # Allow admin to see unpublished blogs (only for database blogs)
    if hasattr(blog, 'is_published') and not blog.is_published:
        if not current_user.is_authenticated or not hasattr(current_user, 'role') or current_user.role != 'admin':
            flash('Blog not found.', 'error')
            return redirect(url_for('blog.blog_list'))

    # Get comments (only for database blogs)
    if hasattr(blog, 'id') and isinstance(blog.id, int) and blog.id > 0:
        comments = BlogComment.query.filter_by(blog_id=blog_id).order_by(BlogComment.created_at.asc()).all()
    else:
        comments = []  # Sample data has empty comments
    
    return render_template('blog/blog_post.html', blog=blog, comments=comments)

@blog_bp.route('/new', methods=['GET','POST'])
@login_required
def create_blog():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        category = request.form.get('category', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('blog/blog_create.html')

        blog = Blog(
            title=title,
            content=content,
            author_id=current_user.id,
            category=category,
            is_published=False  # Requires admin approval
        )

        # Handle file uploads
        attachments = []
        files = request.files.getlist('attachments')
        for file in files:
            if file and file.filename:
                filename = secure_filename(file.filename)
                ext = os.path.splitext(filename)[1].lower()
                if ext in ['.jpg','.jpeg','.png','.gif','.webp','.pdf','.doc','.docx','.ppt','.pptx']:
                    unique = f"{uuid.uuid4().hex}{ext}"
                    folder = current_app.config.get('BLOG_UPLOAD_FOLDER', os.path.join(current_app.root_path, 'static', 'uploads', 'blog'))
                    os.makedirs(folder, exist_ok=True)
                    save_path = os.path.join(folder, unique)
                    file.save(save_path)
                    attachments.append(f"uploads/blog/{unique}")

        if attachments:
            blog.set_attachments(attachments)

        db.session.add(blog)
        db.session.commit()
        flash('Blog submitted for approval!', 'success')
        return redirect(url_for('blog.blog_detail', blog_id=blog.id))

    return render_template('blog/blog_create.html')

@blog_bp.route('/<int:blog_id>/comment', methods=['POST'])
@login_required
def add_comment(blog_id):
    """Add a comment to a blog post"""
    try:
        # Try to get blog from database first
        blog = get(Blog, blog_id)
        
        # If not found in database, check if it's sample data and create it
        if not blog:
            sample_blog = next((b for b in BLOG_SAMPLE_DATA if b.id == blog_id), None)
            if sample_blog:
                # Create the blog in database from sample data
                from models.user import User, ExpertiseLevel
                # Find or create a default author
                author = db.session.query(User).filter_by(email='admin@agrifarma.com').first()
                if not author:
                    try:
                        author = User(
                            name='Administrator',
                            email='admin@agrifarma.com',
                            mobile='',
                            location_city='',
                            location_state='',
                            location_country='',
                            profession='Administrator',
                            expertise_level='expert',  # Use string value
                            role='admin'
                        )
                        author.set_password('admin123')
                        db.session.add(author)
                        db.session.flush()
                    except Exception as user_error:
                        # If enum error, try with string value
                        current_app.logger.warning(f"Enum error creating user, trying with string: {user_error}")
                        db.session.rollback()
                        author = User(
                            name='Administrator',
                            email='admin@agrifarma.com',
                            mobile='',
                            location_city='',
                            location_state='',
                            location_country='',
                            profession='Administrator',
                            expertise_level='expert',  # Use string value
                            role='admin'
                        )
                        author.set_password('admin123')
                        db.session.add(author)
                        db.session.flush()
                
                blog = Blog(
                    title=sample_blog.title,
                    content=sample_blog.content,
                    author_id=author.id,
                    category=sample_blog.category if hasattr(sample_blog, 'category') else '',
                    is_published=True  # Auto-publish sample blogs
                )
                db.session.add(blog)
                db.session.commit()
                db.session.refresh(blog)
                # Update blog_id to the new database ID
                blog_id = blog.id
            else:
                flash('Blog not found.', 'error')
                return redirect(url_for('blog.blog_list'))
        
        if not blog.is_published and (not current_user.is_authenticated or current_user.role != 'admin'):
            flash('Cannot comment on unpublished blog.', 'error')
            return redirect(url_for('blog.blog_list'))

        content = request.form.get('content', '').strip()
        if not content:
            flash('Comment cannot be empty.', 'error')
            return redirect(url_for('blog.blog_detail', blog_id=blog_id))
        
        if len(content) > 5000:  # Reasonable limit
            flash('Comment is too long. Maximum 5,000 characters.', 'error')
            return redirect(url_for('blog.blog_detail', blog_id=blog_id))

        comment = BlogComment(
            blog_id=blog_id,
            author_id=current_user.id if current_user.is_authenticated else None,
            author_name=current_user.name if current_user.is_authenticated else request.form.get('author_name', 'Anonymous'),
            content=content
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment added successfully!', 'success')
        return redirect(url_for('blog.blog_detail', blog_id=blog_id))
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        current_app.logger.error(f"Error adding comment: {error_msg}\n{traceback_str}")
        db.session.rollback()
        flash(f'Error: {error_msg}. Please try again.', 'error')
        return redirect(url_for('blog.blog_detail', blog_id=blog_id))

# API endpoint for search
@blog_bp.route('/api/search')
def api_search():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])

    blogs = Blog.query.filter(
        Blog.is_published == True,
        or_(Blog.title.ilike(f"%{q}%"), Blog.content.ilike(f"%{q}%"))
    ).limit(10).all()

    results = [{
        'id': blog.id,
        'title': blog.title,
        'category': blog.category,
        'author': blog.author.name if blog.author else 'Unknown',
        'created_at': blog.created_at.strftime('%Y-%m-%d')
    } for blog in blogs]

    return jsonify(results)

# Admin: categories and moderation
# Note: Admin categories functionality removed - using simple category string field
# Admin can manage blogs directly through /admin/blogs route

# Category deletion removed - using simple string categories

# Blog deletion handled in admin routes

@blog_bp.route('/admin/comment/<int:comment_id>/delete', methods=['POST'])
@admin_required
def admin_delete_comment(comment_id):
    """Admin-only: Delete a blog comment"""
    c = get_or_404(BlogComment, comment_id)
    blog_id = c.blog_id
    db.session.delete(c)
    db.session.commit()
    flash('Comment removed.', 'success')
    return redirect(url_for('blog.blog_detail', blog_id=blog_id))
