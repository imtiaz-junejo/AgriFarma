from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from db import db
from models.post import Post, Reply
from sqlalchemy import or_
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.sample_data import FORUM_SAMPLE_DATA
from utils.db_helpers import get_or_404, get
from utils.rbac import role_required

forum_bp = Blueprint('forum', __name__, template_folder='../templates/forum')

@forum_bp.route('/')
def forum_list():
    q = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('THREADS_PER_PAGE', 20)

    query = Post.query.filter_by(is_deleted=False)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Post.title.ilike(like), Post.content.ilike(like)))

    pagination = query.order_by(Post.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    
    # Use sample data if database is empty
    posts = pagination.items
    if not posts and page == 1:
        # Filter sample data if search query exists
        if q:
            filtered_samples = [p for p in FORUM_SAMPLE_DATA if q.lower() in p.title.lower() or q.lower() in p.content.lower()]
            posts = filtered_samples[:per_page]
        else:
            posts = FORUM_SAMPLE_DATA[:per_page]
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
        pagination = MockPagination(posts, 1, per_page, len(FORUM_SAMPLE_DATA) if not q else len(filtered_samples))
    
    return render_template('forum.html', posts=posts, pagination=pagination, q=q)

@forum_bp.route('/category/<category>')
def category_threads(category):
    q = request.args.get('q', '', type=str).strip()
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('THREADS_PER_PAGE', 20)

    query = Post.query.filter(Post.category.ilike(f"%{category}%"), Post.is_deleted == False)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Post.title.ilike(like), Post.content.ilike(like)))

    pagination = query.order_by(Post.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    return render_template('forum.html', posts=pagination.items, pagination=pagination, q=q, category=category)

@forum_bp.route('/thread/<int:post_id>')
def thread_detail(post_id):
    # Try to get post from database
    post = get(Post, post_id)
    
    # If not found in database, try sample data
    if not post:
        sample_post = next((p for p in FORUM_SAMPLE_DATA if p.id == post_id), None)
        if sample_post:
            post = sample_post
        else:
            flash('Thread not found.', 'error')
            return redirect(url_for('forum.forum_list'))
    
    # Check if deleted (only for database posts)
    if hasattr(post, 'is_deleted') and post.is_deleted:
        flash('Thread not found.', 'error')
        return redirect(url_for('forum.forum_list'))

    # Get replies (only for database posts) - organize by parent for nested display
    if hasattr(post, 'id') and isinstance(post.id, int) and post.id > 0:
        # Get all replies for this post
        all_replies = db.session.query(Reply).filter_by(post_id=post_id).order_by(Reply.created_at.asc()).all()
        # Organize replies: top-level replies (no parent) and their children
        top_level_replies = [r for r in all_replies if r.parent_id is None]
        replies = top_level_replies  # Template will handle nested display
    else:
        replies = []  # Sample data has empty replies list
        all_replies = []
    
    return render_template('forum_detail.html', post=post, replies=replies, all_replies=all_replies if hasattr(post, 'id') and isinstance(post.id, int) and post.id > 0 else [])

@forum_bp.route('/thread/<int:post_id>/reply', methods=['POST'])
@login_required
def add_reply(post_id):
    """Add a reply to a forum thread"""
    try:
        # Try to get post from database first
        post = get(Post, post_id)
        
        # If not found in database, check if it's sample data and create it
        if not post:
            sample_post = next((p for p in FORUM_SAMPLE_DATA if p.id == post_id), None)
            if sample_post:
                # Create the post in database from sample data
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
                
                post = Post(
                    title=sample_post.title,
                    content=sample_post.content,
                    author_id=author.id,
                    category=sample_post.category if hasattr(sample_post, 'category') else '',
                    subcategory=sample_post.subcategory if hasattr(sample_post, 'subcategory') else ''
                )
                db.session.add(post)
                db.session.commit()
                db.session.refresh(post)
                # Update post_id to the new database ID
                post_id = post.id
            else:
                flash('Thread not found.', 'error')
                return redirect(url_for('forum.forum_list'))
        
        if post.is_deleted:
            flash('Thread not found.', 'error')
            return redirect(url_for('forum.forum_list'))
        
        if hasattr(post, 'is_locked') and post.is_locked and current_user.role != 'admin':
            flash('This thread is locked.', 'error')
            return redirect(url_for('forum.thread_detail', post_id=post_id))

        content = request.form.get('content', '').strip()
        parent_id_str = request.form.get('parent_id', '').strip()  # Get as string first
        
        if not content:
            flash('Reply cannot be empty.', 'error')
            return redirect(url_for('forum.thread_detail', post_id=post_id))
        
        if len(content) > 10000:  # Reasonable limit
            flash('Reply is too long. Maximum 10,000 characters.', 'error')
            return redirect(url_for('forum.thread_detail', post_id=post_id))

        # Safely convert parent_id to integer if provided
        parent_id = None
        if parent_id_str:
            try:
                parent_id = int(parent_id_str)
            except (ValueError, TypeError):
                flash('Invalid parent reply ID.', 'error')
                return redirect(url_for('forum.thread_detail', post_id=post_id))
            
            # Validate parent_id if provided (ensure parent reply exists and belongs to same post)
            parent_reply = get(Reply, parent_id)
            if not parent_reply:
                flash('Parent reply not found.', 'error')
                return redirect(url_for('forum.thread_detail', post_id=post_id))
            
            if parent_reply.post_id != post_id:
                flash('Parent reply does not belong to this thread.', 'error')
                return redirect(url_for('forum.thread_detail', post_id=post_id))

        # Create the reply
        try:
            reply = Reply(
                post_id=post_id,
                author_id=current_user.id,
                content=content,
                parent_id=parent_id  # None for top-level, integer for nested
            )
            db.session.add(reply)
            db.session.commit()
            flash('Reply added successfully!', 'success')
            return redirect(url_for('forum.thread_detail', post_id=post_id))
        except Exception as create_error:
            db.session.rollback()
            current_app.logger.error(f"Error creating reply: {create_error}")
            flash(f'Error creating reply: {str(create_error)}. Please try again.', 'error')
            return redirect(url_for('forum.thread_detail', post_id=post_id))
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback_str = traceback.format_exc()
        current_app.logger.error(f"Error adding reply: {error_msg}\n{traceback_str}")
        db.session.rollback()
        flash(f'Error: {error_msg}. Please try again.', 'error')
        return redirect(url_for('forum.thread_detail', post_id=post_id))

@forum_bp.route('/new', methods=['GET','POST'])
@login_required
def create_thread():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        category = request.form.get('category', '').strip()
        subcategory = request.form.get('subcategory', '').strip()

        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('new_discussion.html')

        post = Post(
            title=title,
            content=content,
            author_id=current_user.id,
            category=category,
            subcategory=subcategory
        )
        db.session.add(post)
        db.session.commit()
        flash('Thread created successfully!', 'success')
        return redirect(url_for('forum.thread_detail', post_id=post.id))

    return render_template('new_discussion.html')

# API endpoint for search
@forum_bp.route('/api/search')
def api_search():
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])

    posts = Post.query.filter(
        Post.is_deleted == False,
        or_(Post.title.ilike(f"%{q}%"), Post.content.ilike(f"%{q}%"))
    ).limit(10).all()

    results = [{
        'id': post.id,
        'title': post.title,
        'category': post.category,
        'author': post.author.name if post.author else 'Unknown',
        'created_at': post.created_at.strftime('%Y-%m-%d')
    } for post in posts]

    return jsonify(results)
