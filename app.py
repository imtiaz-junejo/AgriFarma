from flask import Flask, render_template, url_for, session, flash, redirect, request, jsonify
from flask_migrate import Migrate
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime
import os

# Import db instance (no app binding yet)
from db import db
from config import Config

# Import models to ensure they are registered
from models.user import User, ExpertiseLevel

# =====================================================
# 🚀 Initialize Flask App
# =====================================================
app = Flask(__name__)
app.config.from_object(Config)

# =====================================================
# 🧩 Initialize Database + Migration
# =====================================================
db.init_app(app)
migrate = Migrate(app, db)

# =====================================================
# 🔐 Initialize Flask-Login
# =====================================================
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'
login_manager.session_protection = 'strong'

@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login session management"""
    from models.user import User
    from db import db
    return db.session.get(User, int(user_id))

@login_manager.unauthorized_handler
def unauthorized():
    """Handle unauthorized access attempts"""
    from flask import flash, redirect, url_for, request
    flash('You must be logged in to access this page.', 'warning')
    return redirect(url_for('auth.login', next=request.url))

# =====================================================
# 🕒 Jinja Filter
# =====================================================
@app.template_filter('strftime')
def _jinja2_filter_datetime(date, fmt=None):
    if isinstance(date, str) and date.lower() == 'now':
        date = datetime.now()
    fmt = fmt or "%B %d, %Y"
    return date.strftime(fmt)

@app.template_filter('product_image')
def product_image_filter(image_path):
    """
    Template filter to normalize product image paths
    - If image_path starts with http/https, return as-is
    - Extract filename from any path (removes 'images/marketplace/' if present)
    - Always prepend 'images/marketplace/' to filename
    - Returns full URL using url_for('static', filename=...)
    """
    from flask import url_for
    
    if not image_path:
        return url_for('static', filename='images/marketplace/placeholder.jpg')
    
    if isinstance(image_path, str):
        # External URL - return as-is
        if image_path.startswith('http://') or image_path.startswith('https://'):
            return image_path
        
        # Extract just the filename (remove any path prefixes)
        filename = image_path
        if '/' in filename:
            filename = filename.split('/')[-1]
        
        # Remove any duplicate path prefixes
        if 'images/marketplace/' in filename:
            filename = filename.replace('images/marketplace/', '')
        
        # Always use the filename with 'images/marketplace/' prefix
        return url_for('static', filename=f'images/marketplace/{filename}')
    
    return url_for('static', filename='images/marketplace/placeholder.jpg')

# =====================================================
# 🛡️ Error Handlers
# =====================================================
@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle Request Entity Too Large errors (file upload size exceeded)"""
    flash('File size exceeds the 16MB limit. Please upload a smaller file.', 'error')
    return redirect(request.referrer or url_for('home')), 413

@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found errors"""
    flash('The page you are looking for was not found.', 'error')
    return redirect(url_for('home')), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server errors"""
    db.session.rollback()
    flash('An internal error occurred. Please try again later.', 'error')
    return redirect(url_for('home')), 500

# =====================================================
# 📦 Import Models & Blueprints
# =====================================================
with app.app_context():
    try:
        # Import all models AFTER db.init_app()
        from models import *

        # Import blueprints
        from routes.auth_routes import auth_bp
        from routes.forum_routes import forum_bp
        from routes.blog_routes import blog_bp
        from routes.ecommerce_routes import ecommerce_bp
        from routes.consultant_routes import consultant_bp
        from routes.admin_routes import admin_bp
        from routes.stories_routes import stories_bp

        # Register blueprints
        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(forum_bp, url_prefix='/forum')
        app.register_blueprint(blog_bp, url_prefix='/blog')
        app.register_blueprint(ecommerce_bp, url_prefix='/shop')
        app.register_blueprint(consultant_bp, url_prefix='/consultant')
        app.register_blueprint(admin_bp, url_prefix='/admin')
        app.register_blueprint(stories_bp, url_prefix='/stories')
    except ImportError as e:
        app.logger.error(f"Blueprint import error: {e}")

# =====================================================
# 🌐 Routes
# =====================================================
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/marketplace')
def marketplace():
    """Marketplace route - redirects to shop"""
    return redirect(url_for('ecommerce.product_list'))

@app.route('/consultant')
def consultant():
    return redirect(url_for('consultant.consultant_list'))

@app.route('/consultancy')
def consultancy():
    return redirect(url_for('consultant.consultant_list'))

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

# =====================================================
# 🛒 Cart Management (Session-based)
# =====================================================
@app.route('/cart')
def cart():
    """Display shopping cart with fresh product data from DB"""
    from utils.cart import get_cart_with_products
    
    try:
        cart_items = get_cart_with_products()
        total = sum(item['subtotal'] for item in cart_items)
        
        if not cart_items:
            flash('Your cart is empty!', 'info')
        
        return render_template('cart.html', cart_items=cart_items, total=total)
    except Exception as e:
        app.logger.error(f"Error loading cart: {e}", exc_info=True)
        flash('Error loading cart. Please try again.', 'error')
        return render_template('cart.html', cart_items=[], total=0.0)

@app.route('/add-to-cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    """Add product to cart using cart utility"""
    from utils.cart import add_to_cart as cart_add
    
    quantity = int(request.form.get('quantity', 1))
    success, message = cart_add(product_id, quantity)
    
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error' if 'not available' in message.lower() or 'out of stock' in message.lower() else 'warning')
    
    return redirect(request.referrer or url_for('ecommerce.product_list'))

@app.route('/update-cart/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    """Update cart item quantity using cart utility"""
    from utils.cart import update_cart_item
    
    quantity = int(request.form.get('quantity', 0))
    success, message = update_cart_item(product_id, quantity)
    
    if success:
        flash(message, 'success')
    else:
        flash(message, 'warning')
    
    return redirect(url_for('cart'))

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout page - uses fresh product data from DB"""
    from utils.cart import get_cart_with_products, clear_cart
    from models.product import Order
    import json
    
    cart_items = get_cart_with_products()
    
    if not cart_items:
        flash('Your cart is empty!', 'warning')
        return redirect(url_for('ecommerce.product_list'))

    # Calculate total using DB prices
    total = sum(item['subtotal'] for item in cart_items)
    
    # Prepare items for order (serializable format)
    order_items = []
    for item in cart_items:
        order_items.append({
            'product_id': item['product_id'],
            'quantity': item['quantity'],
            'price': item['price'],
            'title': item['title']
        })

    if request.method == 'POST':
        try:
            # Create order (mock payment)
            order = Order(
                user_id=current_user.id,
                items=json.dumps(order_items),
                total_amount=total,
                status='paid'  # Mock payment success
            )
            db.session.add(order)
            
            # Update product quantities
            for item in cart_items:
                product = item['product']
                product.quantity -= item['quantity']
                if product.quantity < 0:
                    product.quantity = 0
            
            db.session.commit()
            
            # Clear cart
            clear_cart()
            
            flash('Order placed successfully! Payment processed (mocked).', 'success')
            return redirect(url_for('dashboard'))
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error during checkout: {e}", exc_info=True)
            flash('Error processing order. Please try again.', 'error')
            return redirect(url_for('checkout'))

    return render_template('checkout.html', cart_items=cart_items, total=total)

# =====================================================
# 🌾 Marketplace Auto-Seeding
# =====================================================
def seed_marketplace_data():
    """Idempotent marketplace seeder - validates images and uses placeholder if missing"""
    from models.product import Product
    from models.user import User
    import os
    
    try:
        # Ensure placeholder image exists
        placeholder_path = os.path.join(app.root_path, 'static', 'images', 'marketplace', 'placeholder.jpg')
        if not os.path.exists(placeholder_path):
            # Create placeholder directory if needed
            os.makedirs(os.path.dirname(placeholder_path), exist_ok=True)
            # Create a simple placeholder image
            try:
                from PIL import Image, ImageDraw
                img = Image.new('RGB', (400, 400), color=(239, 227, 194))
                draw = ImageDraw.Draw(img)
                draw.rectangle([10, 10, 390, 390], outline=(18, 53, 36), width=3)
                draw.text((150, 180), "No Image", fill=(18, 53, 36))
                img.save(placeholder_path, 'JPEG', quality=85)
                app.logger.info(f"✅ Created placeholder image: {placeholder_path}")
            except ImportError:
                # PIL not available, create a minimal file
                with open(placeholder_path, 'wb') as f:
                    # Write a minimal valid JPEG header
                    f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00\xff\xdb')
                app.logger.warning("Created minimal placeholder (install PIL for better quality)")
            except Exception as e:
                app.logger.error(f"Could not create placeholder: {e}")
        
        # Get or create admin user as seller
        admin_user = db.session.query(User).filter_by(email='admin@agrifarma.com').first()
        if not admin_user:
            admin_user = User(
                name='Administrator',
                email='admin@agrifarma.com',
                mobile='',
                location_city='',
                location_state='',
                location_country='',
                profession='Administrator',
                expertise_level='expert',
                role='admin'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.flush()
        
        # Helper function to validate and normalize image path
        def validate_image(image_path):
            """Validate image exists, return filename only (no path prefix)"""
            if not image_path:
                return 'placeholder.jpg'
            
            # Remove any path prefixes to get just the filename
            filename = image_path
            if '/' in filename:
                filename = filename.split('/')[-1]
            
            # Remove any duplicate path prefixes that might be in the filename itself
            if 'images/marketplace/' in filename:
                filename = filename.replace('images/marketplace/', '')
            
            # Check if file exists
            full_path = os.path.join(app.root_path, 'static', 'images', 'marketplace', filename)
            if os.path.exists(full_path):
                return filename
            else:
                # Don't log warning for placeholder itself
                if filename != 'placeholder.jpg':
                    app.logger.warning(f"Image not found: {filename}, using placeholder")
                return 'placeholder.jpg'
        
        # Marketplace dummy products - images stored as filenames only
        marketplace_products = [
            {
                "title": "Fresh Tomatoes",
                "description": "Juicy red farm-grown tomatoes, perfect for salads and cooking.",
                "price": 250.00,
                "quantity": 100,
                "category": "Vegetables",
                "images": ["product_1.jpg"]
            },
            {
                "title": "Sindhri Mangoes",
                "description": "Sweet and aromatic mangoes from Sindh, premium quality.",
                "price": 400.00,
                "quantity": 80,
                "category": "Fruits",
                "images": ["product_2.jpg"]
            },
            {
                "title": "Organic Wheat",
                "description": "High-quality golden wheat grains, perfect for flour making.",
                "price": 180.00,
                "quantity": 200,
                "category": "Grains",
                "images": ["product_3.jpg"]
            },
            {
                "title": "Long-Grain Rice",
                "description": "Aromatic Basmati rice, perfect for Sindhi biryani and daily meals.",
                "price": 220.00,
                "quantity": 150,
                "category": "Grains",
                "images": ["product_4.jpg"]
            },
            {
                "title": "Potatoes",
                "description": "Freshly harvested potatoes directly from farm, ideal for all cooking needs.",
                "price": 160.00,
                "quantity": 120,
                "category": "Vegetables",
                "images": ["product_5.jpg"]
            },
            {
                "title": "Fertilizer (Urea)",
                "description": "High-nitrogen urea fertilizer (5kg bag). Essential for plant growth and crop yield.",
                "price": 850.00,
                "quantity": 50,
                "category": "Fertilizers",
                "images": ["product_6.jpg"]
            },
            {
                "title": "Cabbage",
                "description": "Healthy and fresh green cabbage, locally grown and pesticide-free.",
                "price": 200.00,
                "quantity": 90,
                "category": "Vegetables",
                "images": ["product_7.jpg"]
            },
            {
                "title": "Onions",
                "description": "Locally grown fresh onions, essential kitchen staple with long shelf life.",
                "price": 180.00,
                "quantity": 110,
                "category": "Vegetables",
                "images": ["product_8.jpg"]
            },
            {
                "title": "Apples",
                "description": "Crisp red apples from Balochistan, sweet and nutritious.",
                "price": 350.00,
                "quantity": 70,
                "category": "Fruits",
                "images": ["product_9.jpg"]
            },
            {
                "title": "Bananas",
                "description": "Organic yellow bananas, rich in potassium and vitamins.",
                "price": 300.00,
                "quantity": 85,
                "category": "Fruits",
                "images": ["product_10.jpg"]
            },
            {
                "title": "Carrots",
                "description": "Sweet and crunchy carrots, perfect for salads and cooking.",
                "price": 220.00,
                "quantity": 95,
                "category": "Vegetables",
                "images": ["product_11.jpg"]
            },
            {
                "title": "Corn",
                "description": "Fresh golden corn on the cob, sweet and tender.",
                "price": 250.00,
                "quantity": 75,
                "category": "Vegetables",
                "images": ["product_12.jpg"]
            },
            {
                "title": "Chili Seeds",
                "description": "Hybrid chili seeds (50g pack). High-yield variety suitable for Sindh climate.",
                "price": 500.00,
                "quantity": 60,
                "category": "Seeds",
                "images": ["product_13.jpg"]
            },
            {
                "title": "Tomato Seeds",
                "description": "Heirloom tomato seeds (50g pack). Disease-resistant and high-yielding variety.",
                "price": 450.00,
                "quantity": 65,
                "category": "Seeds",
                "images": ["product_14.jpg"]
            },
            {
                "title": "Compost Fertilizer",
                "description": "Organic compost fertilizer (10kg bag). Rich in nutrients and improves soil health.",
                "price": 950.00,
                "quantity": 40,
                "category": "Fertilizers",
                "images": ["product_15.jpg"]
            },
            {
                "title": "Pesticide Spray",
                "description": "Eco-friendly pesticide spray (2L bottle). Safe for organic farming and effective pest control.",
                "price": 1200.00,
                "quantity": 35,
                "category": "Pesticides",
                "images": ["product_16.jpg"]
            },
            {
                "title": "Drip Irrigation Kit",
                "description": "Complete drip irrigation setup for small farms. Includes pipes, emitters, and filters. Saves water and increases yield.",
                "price": 5500.00,
                "quantity": 25,
                "category": "Tools",
                "images": ["product_17.jpg"]
            },
            {
                "title": "Natural Fertilizer Mix",
                "description": "Premium natural fertilizer mix (15kg). Balanced nutrients for all crops and vegetables.",
                "price": 1100.00,
                "quantity": 45,
                "category": "Fertilizers",
                "images": ["product_18.jpg"]
            },
            {
                "title": "Wheat Seeds - Premium Quality",
                "description": "High-yield organic wheat seeds suitable for Sindh region. Resistant to common diseases and adapted to local climate conditions.",
                "price": 2500.00,
                "quantity": 50,
                "category": "Seeds",
                "images": ["product_19.jpg"]
            },
            {
                "title": "Cotton Seeds - BT Variety",
                "description": "High-quality BT cotton seeds resistant to bollworm. Suitable for Sindh cotton belt with excellent fiber quality.",
                "price": 3200.00,
                "quantity": 40,
                "category": "Seeds",
                "images": ["product_20.jpg"]
            }
        ]
        
        # Idempotent seeding: update existing or create new
        updated_count = 0
        inserted_count = 0
        
        for product_data in marketplace_products:
            # Validate and normalize images
            validated_images = []
            for img_path in product_data.get("images", []):
                validated_img = validate_image(img_path)
                validated_images.append(validated_img)
            
            if not validated_images:
                validated_images = ['placeholder.jpg']
            
            # Check if product with same title already exists
            existing = db.session.query(Product).filter_by(title=product_data["title"]).first()
            
            if existing:
                # Update existing product (idempotent)
                existing.description = product_data["description"]
                existing.price = product_data["price"]
                existing.quantity = product_data["quantity"]
                existing.category = product_data["category"]
                existing.is_active = True
                existing.set_images(validated_images)
                updated_count += 1
            else:
                # Create new product
                product = Product(
                    title=product_data["title"],
                    description=product_data["description"],
                    price=product_data["price"],
                    quantity=product_data["quantity"],
                    category=product_data["category"],
                    seller_id=admin_user.id,
                    is_active=True
                )
                product.set_images(validated_images)
                db.session.add(product)
                inserted_count += 1
        
        # Also fix existing products with invalid images
        all_products = db.session.query(Product).all()
        fixed_images_count = 0
        for product in all_products:
            images = product.get_images()
            if images:
                fixed_images = []
                for img in images:
                    validated = validate_image(img)
                    fixed_images.append(validated)
                if fixed_images != images:
                    product.set_images(fixed_images)
                    fixed_images_count += 1
        
        if inserted_count > 0 or updated_count > 0 or fixed_images_count > 0:
            db.session.commit()
            app.logger.info(f"✅ Seeded/updated products: {inserted_count} new, {updated_count} updated, {fixed_images_count} images fixed")
        else:
            app.logger.info(f"ℹ️  All products up to date. Current count: {product_count}")
            
    except Exception as e:
        app.logger.error(f"Error seeding marketplace data: {e}", exc_info=True)
        db.session.rollback()

# =====================================================
# 🧠 Database Setup (Admin Creation)
# =====================================================
if __name__ == '__main__':
    from models.user import User

    with app.app_context():
        try:
            # Ensure all tables exist
            db.create_all()

            # Create default admin user
            admin_user = db.session.query(User).filter_by(email='admin@agrifarma.com').first()
            if not admin_user:
                admin = User(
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
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                app.logger.info('✅ Admin user created: admin@agrifarma.com / admin123')
            
            # Auto-seed marketplace data if needed
            seed_marketplace_data()
        except Exception as e:
            app.logger.error(f'Error during DB setup: {e}', exc_info=True)

    app.logger.info(f"Database Path: {app.config['SQLALCHEMY_DATABASE_URI']}")
    app.logger.info("Starting AgriFarma Flask App...")
    
    # Production: Use Gunicorn or Waitress instead
    # Development: Run with debug mode
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)
