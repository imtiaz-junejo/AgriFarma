import pytest
from flask import url_for
from flask_login import current_user
from app import app, db
from models.user import User, ExpertiseLevel


@pytest.fixture
def client():
    """Test client fixture with in-memory database"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False  # Disable CSRF for testing

    with app.test_client() as client:
        with app.app_context():
            db.create_all()

            # Note: Don't create test user here to avoid conflicts with tests that create their own users

        yield client


def test_register_get(client):
    """Test registration page loads"""
    response = client.get('/auth/register')
    assert response.status_code == 200
    assert b'Register' in response.data


def test_register_post_success(client):
    """Test successful user registration"""
    response = client.post('/auth/register', data={
        'name': 'New User',
        'email': 'newuser@example.com',
        'password': 'newpassword123',
        'location_city': 'Test City',
        'location_state': 'Test State',
        'location_country': 'Test Country',
        'profession': 'Farmer',
        'expertise_level': 'beginner',
        'role': 'user'
    }, follow_redirects=True)

    assert response.status_code == 200
    # Should redirect to login page
    assert b'login' in response.data.lower()

    # Verify user was created
    user = User.query.filter_by(email='newuser@example.com').first()
    assert user is not None
    assert user.name == 'New User'
    assert user.check_password('newpassword123')


def test_register_duplicate_email(client):
    """Test registration with duplicate email fails"""
    # First register a user
    client.post('/auth/register', data={
        'name': 'First User',
        'email': 'duplicate@example.com',
        'password': 'password123',
        'location_city': 'City',
        'location_state': 'State',
        'location_country': 'Country',
        'profession': 'Farmer',
        'expertise_level': 'beginner',
        'role': 'user'
    })

    # Try to register with same email
    response = client.post('/auth/register', data={
        'name': 'Second User',
        'email': 'duplicate@example.com',
        'password': 'password456',
        'location_city': 'City',
        'location_state': 'State',
        'location_country': 'Country',
        'profession': 'Farmer',
        'expertise_level': 'beginner',
        'role': 'user'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'already registered' in response.data.lower()


def test_login_get(client):
    """Test login page loads"""
    response = client.get('/auth/login')
    assert response.status_code == 200
    assert b'Login' in response.data


def test_login_post_success(client):
    """Test successful login"""
    # First create a test user
    with app.app_context():
        from models.user import User
        test_user = User(
            name='Test User',
            email='test@example.com',
            role='user'
        )
        test_user.set_password('testpass')
        db.session.add(test_user)
        db.session.commit()
    
    response = client.post('/auth/login', data={
        'email': 'test@example.com',
        'password': 'testpass'
    }, follow_redirects=True)

    assert response.status_code == 200
    # Should redirect to dashboard or show success
    assert b'dashboard' in response.data.lower() or b'welcome' in response.data.lower() or b'success' in response.data.lower()


def test_login_post_failure(client):
    """Test failed login"""
    # First create a test user
    with app.app_context():
        from models.user import User
        test_user = User(
            name='Test User',
            email='test@example.com',
            role='user'
        )
        test_user.set_password('testpass')
        db.session.add(test_user)
        db.session.commit()
    
    response = client.post('/auth/login', data={
        'email': 'test@example.com',
        'password': 'wrongpass'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'invalid' in response.data.lower() or b'wrong' in response.data.lower() or b'error' in response.data.lower()


def test_protected_route_without_login(client):
    """Test accessing protected route without login"""
    response = client.get('/dashboard', follow_redirects=True)
    assert response.status_code == 200
    assert b'login' in response.data.lower()


def test_logout(client):
    """Test logout functionality"""
    # First create and login user
    with app.app_context():
        from models.user import User
        test_user = User(
            name='Test User',
            email='test@example.com',
            role='user'
        )
        test_user.set_password('testpass')
        db.session.add(test_user)
        db.session.commit()
    
    # Login
    client.post('/auth/login', data={
        'email': 'test@example.com',
        'password': 'testpass'
    })

    # Then logout
    response = client.get('/auth/logout', follow_redirects=True)
    assert response.status_code == 200
    assert b'logged out' in response.data.lower() or b'logout' in response.data.lower()


def test_user_model_methods():
    """Test User model Flask-Login methods"""
    with app.app_context():
        db.create_all()
        user = User(
            name='Test User',
            email='test@example.com',
            role='user'
        )
        user.set_password('testpass')
        db.session.add(user)
        db.session.commit()

        # Test Flask-Login required methods
        assert user.get_id() == str(user.id)
        assert user.is_authenticated == True
        assert user.is_active == True  # Default value
        assert user.is_anonymous == False

        # Test password methods
        assert user.check_password('testpass') == True
        assert user.check_password('wrongpass') == False

        # Test role methods
        assert user.has_role('user') == True
        assert user.has_role('admin') == False
        assert user.is_admin() == False
        assert user.is_consultant() == False