from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session
from flask_login import login_required, current_user
from db import db
from models.story import Story  # This should be Blog now, but keeping for compatibility
import os
import uuid
from werkzeug.utils import secure_filename
import sys
import os as os_module
sys.path.append(os_module.path.dirname(os_module.path.dirname(os.path.abspath(__file__))))
from utils.sample_data import STORIES_SAMPLE_DATA
from utils.db_helpers import get_or_404, get

stories_bp = Blueprint('stories', __name__, template_folder='../templates/stories')


@stories_bp.route('/')
def stories_list():
    q = request.args.get('q', '', type=str).strip()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 9, type=int)
    
    # Get all database stories
    query = Story.query
    if q:
        like = f"%{q}%"
        query = query.filter((Story.title.ilike(like)) | (Story.content.ilike(like)) | (Story.author_name.ilike(like)))
    db_stories = query.order_by(Story.created_at.desc()).all()
    
    # Always include dummy/sample stories
    filtered_samples = STORIES_SAMPLE_DATA
    if q:
        filtered_samples = [s for s in STORIES_SAMPLE_DATA if q.lower() in s.title.lower() or q.lower() in s.content.lower() or q.lower() in s.author_name.lower()]
    
    # Combine database stories with dummy stories
    all_stories = list(db_stories) + list(filtered_samples)
    
    # Sort all stories by created_at descending (newer on top)
    all_stories.sort(key=lambda x: x.created_at, reverse=True)
    
    # Manual pagination
    total = len(all_stories)
    start = (page - 1) * per_page
    end = start + per_page
    stories = all_stories[start:end]
    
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
    
    pagination = MockPagination(stories, page, per_page, total)
    
    return render_template('stories/story_list.html', stories=stories, pagination=pagination, q=q, per_page=per_page)


@stories_bp.route('/create', methods=['GET', 'POST'])
def story_create():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        author_name = request.form.get('author_name', (session.get('user_name') or '')).strip()
        author_email = request.form.get('author_email', (session.get('user_email') or '')).strip()

        image_path = None
        file = request.files.get('image')
        if file and file.filename:
            filename = secure_filename(file.filename)
            ext = os.path.splitext(filename)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
                unique = f"{uuid.uuid4().hex}{ext}"
                # Get stories upload folder from config
                stories_folder = current_app.config.get('STORIES_UPLOAD_FOLDER')
                if not stories_folder:
                    stories_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'stories')
                os.makedirs(stories_folder, exist_ok=True)
                save_path = os.path.join(stories_folder, unique)
                file.save(save_path)
                image_path = f"uploads/stories/{unique}"

        s = Story(title=title, content=content, author_name=author_name, author_email=author_email, image=image_path)
        db.session.add(s)
        db.session.commit()
        flash('Story submitted successfully.', 'success')
        return redirect(url_for('stories.stories_list'))
    return render_template('stories/story_create.html')


@stories_bp.route('/<int:story_id>')
def story_detail(story_id):
    # Try to get story from database
    s = get(Story, story_id)
    
    # If not found in database, try sample data
    if not s:
        from utils.sample_data import STORIES_SAMPLE_DATA
        sample_story = next((story for story in STORIES_SAMPLE_DATA if story.id == story_id), None)
        if sample_story:
            s = sample_story
        else:
            flash('Story not found.', 'error')
            return redirect(url_for('stories.stories_list'))
    
    return render_template('stories/story_detail.html', story=s)
