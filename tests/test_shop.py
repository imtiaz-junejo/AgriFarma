import pytest
from flask import url_for
from werkzeug.security import generate_password_hash
from app import app, db
from models.user import User
from models.product import Product


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Create test user
            test_user = User(
                name='Test Seller',
                email='seller@example.com',
                role='user'
            )
            test_user.set_password('testpass')
            db.session.add(test_user)
            db.session.commit()

            # Create test product
            product = Product(
                title='Test Product',
                description='A test product',
                price=10.0,
                quantity=5,
                seller_id=test_user.id,
                category='Test'
            )
            db.session.add(product)
            db.session.commit()
        yield client


def test_marketplace_page(client):
    """Test marketplace page loads"""
    response = client.get('/shop')
    assert response.status_code == 200
    assert b'Product' in response.data or b'Shop' in response.data


def test_product_detail_page(client):
    """Test product detail page loads"""
    response = client.get('/shop/1')
    assert response.status_code == 200
    assert b'Test Product' in response.data


def test_add_product_requires_login(client):
    """Test adding product requires login"""
    response = client.get('/shop/create', follow_redirects=True)
    assert response.status_code == 200
    assert b'login' in response.data.lower()


def test_cart_page(client):
    """Test cart page loads"""
    response = client.get('/cart')
    assert response.status_code == 200
    assert b'Cart' in response.data or b'cart' in response.data


def test_checkout_requires_login(client):
    """Test checkout requires login"""
    response = client.get('/checkout', follow_redirects=True)
    assert response.status_code == 200
    assert b'login' in response.data.lower()


def test_create_order_flow(client):
    """Test creating an order (mocked)"""
    # Login first
    client.post('/auth/login', data={
        'email': 'seller@example.com',
        'password': 'testpass'
    })

    # Add to cart (assuming session-based cart)
    with client.session_transaction() as sess:
        sess['cart'] = [{'product_id': 1, 'quantity': 2}]

    # Attempt checkout
    response = client.post('/checkout', data={
        'payment_method': 'mock'
    }, follow_redirects=True)
    assert response.status_code == 200
    # Should show success or redirect to orders page