import pytest
from flask import url_for
from werkzeug.security import generate_password_hash
from app import app, db
from models.user import User
from models.post import Post, Reply


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Create test user
            test_user = User(
                name='Test User',
                email='test@example.com',
                role='user'
            )
            test_user.set_password('testpass')
            db.session.add(test_user)

            # Create test post/thread
            post = Post(
                title='Test Thread',
                content='This is a test thread',
                author_id=test_user.id,
                category='General Discussion',
                subcategory=''
            )
            db.session.add(post)
            db.session.commit()
        yield client


def test_forum_page(client):
    """Test forum page loads"""
    response = client.get('/forum')
    assert response.status_code == 200
    assert b'Forum' in response.data or b'Thread' in response.data


def test_thread_detail_page(client):
    """Test thread detail page loads"""
    response = client.get('/forum/thread/1')
    assert response.status_code == 200
    assert b'Test Thread' in response.data or b'thread' in response.data.lower()


def test_create_thread_requires_login(client):
    """Test creating thread requires login"""
    response = client.get('/forum/new', follow_redirects=True)
    assert response.status_code == 200
    assert b'login' in response.data.lower()


def test_add_reply_requires_login(client):
    """Test adding reply requires login"""
    response = client.post('/forum/thread/1', data={
        'content': 'Test reply'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'login' in response.data.lower()


def test_search_forum(client):
    """Test forum search functionality"""
    response = client.get('/forum?q=test')
    assert response.status_code == 200
    # Should show search results or no results message


def test_category_threads(client):
    """Test viewing threads by category"""
    response = client.get('/forum/category/General%20Discussion')
    assert response.status_code == 200
    # Should handle category filter
    assert response.status_code == 200


def test_pagination(client):
    """Test forum pagination (if implemented)"""
    response = client.get('/forum?page=1')
    assert response.status_code == 200
    # Should handle pagination gracefully