from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify
from flask_login import login_required, current_user
from db import db
from models.product import Product, Order
from models.user import User
from forms.product_form import ProductForm
import os
import uuid
from werkzeug.utils import secure_filename
from sqlalchemy import or_
from utils.db_helpers import get_or_404, get
from utils.rbac import role_required, admin_required, farmer_required

ecommerce_bp = Blueprint('ecommerce', __name__, template_folder='../templates/ecommerce')

def _ensure_marketplace_seeded():
    """Ensure all 20 dummy products exist - only create if they don't exist (to preserve old timestamps)"""
    try:
        # Get or create admin user as seller
        admin_user = db.session.query(User).filter_by(email='admin@agrifarma.com').first()
        if not admin_user:
            from werkzeug.security import generate_password_hash
            from models.user import ExpertiseLevel
            admin_user = User(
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
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.flush()
        
        # All 20 essential products with images stored as filenames only
        essential_products = [
            {"title": "Fresh Tomatoes", "description": "Juicy red farm-grown tomatoes, perfect for salads and cooking.", "price": 250.00, "quantity": 100, "category": "Vegetables", "images": ["product_1.jpg"]},
            {"title": "Sindhri Mangoes", "description": "Sweet and aromatic mangoes from Sindh, premium quality.", "price": 400.00, "quantity": 80, "category": "Fruits", "images": ["product_2.jpg"]},
            {"title": "Organic Wheat", "description": "High-quality golden wheat grains, perfect for flour making.", "price": 180.00, "quantity": 200, "category": "Grains", "images": ["product_3.jpg"]},
            {"title": "Long-Grain Rice", "description": "Aromatic Basmati rice, perfect for Sindhi biryani and daily meals.", "price": 220.00, "quantity": 150, "category": "Grains", "images": ["product_4.jpg"]},
            {"title": "Potatoes", "description": "Freshly harvested potatoes directly from farm, ideal for all cooking needs.", "price": 160.00, "quantity": 120, "category": "Vegetables", "images": ["product_5.jpg"]},
            {"title": "Fertilizer (Urea)", "description": "High-nitrogen urea fertilizer (5kg bag). Essential for plant growth and crop yield.", "price": 850.00, "quantity": 50, "category": "Fertilizers", "images": ["product_6.jpg"]},
            {"title": "Cabbage", "description": "Healthy and fresh green cabbage, locally grown and pesticide-free.", "price": 200.00, "quantity": 90, "category": "Vegetables", "images": ["product_7.jpg"]},
            {"title": "Onions", "description": "Locally grown fresh onions, essential kitchen staple with long shelf life.", "price": 180.00, "quantity": 110, "category": "Vegetables", "images": ["product_8.jpg"]},
            {"title": "Apples", "description": "Crisp red apples from Balochistan, sweet and nutritious.", "price": 350.00, "quantity": 70, "category": "Fruits", "images": ["product_9.jpg"]},
            {"title": "Bananas", "description": "Organic yellow bananas, rich in potassium and vitamins.", "price": 300.00, "quantity": 85, "category": "Fruits", "images": ["product_10.jpg"]},
            {"title": "Carrots", "description": "Sweet and crunchy carrots, perfect for salads and cooking.", "price": 220.00, "quantity": 95, "category": "Vegetables", "images": ["product_11.jpg"]},
            {"title": "Corn", "description": "Fresh golden corn on the cob, sweet and tender.", "price": 250.00, "quantity": 75, "category": "Vegetables", "images": ["product_12.jpg"]},
            {"title": "Chili Seeds", "description": "Hybrid chili seeds (50g pack). High-yield variety suitable for Sindh climate.", "price": 500.00, "quantity": 60, "category": "Seeds", "images": ["product_13.jpg"]},
            {"title": "Tomato Seeds", "description": "Heirloom tomato seeds (50g pack). Disease-resistant and high-yielding variety.", "price": 450.00, "quantity": 65, "category": "Seeds", "images": ["product_14.jpg"]},
            {"title": "Compost Fertilizer", "description": "Organic compost fertilizer (10kg bag). Rich in nutrients and improves soil health.", "price": 950.00, "quantity": 40, "category": "Fertilizers", "images": ["product_15.jpg"]},
            {"title": "Pesticide Spray", "description": "Eco-friendly pesticide spray (2L bottle). Safe for organic farming and effective pest control.", "price": 1200.00, "quantity": 35, "category": "Pesticides", "images": ["product_16.jpg"]},
            {"title": "Drip Irrigation Kit", "description": "Complete drip irrigation setup for small farms. Includes pipes, emitters, and filters. Saves water and increases yield.", "price": 5500.00, "quantity": 25, "category": "Tools", "images": ["product_17.jpg"]},
            {"title": "Natural Fertilizer Mix", "description": "Premium natural fertilizer mix (15kg). Balanced nutrients for all crops and vegetables.", "price": 1100.00, "quantity": 45, "category": "Fertilizers", "images": ["product_18.jpg"]},
            {"title": "Wheat Seeds - Premium Quality", "description": "High-yield organic wheat seeds suitable for Sindh region. Resistant to common diseases and adapted to local climate conditions.", "price": 2500.00, "quantity": 50, "category": "Seeds", "images": ["product_19.jpg"]},
            {"title": "Cotton Seeds - BT Variety", "description": "High-quality BT cotton seeds resistant to bollworm. Suitable for Sindh cotton belt with excellent fiber quality.", "price": 3200.00, "quantity": 40, "category": "Seeds", "images": ["product_20.jpg"]}
        ]
        
        # Only create products if they don't exist (to preserve old timestamps so user products appear on top)
        inserted_count = 0
        from datetime import datetime, timedelta
        
        for product_data in essential_products:
            existing = Product.query.filter_by(title=product_data["title"], seller_id=admin_user.id).first()
            if not existing:
                # Create new product with old timestamp so it appears below user products
                product = Product(
                    title=product_data["title"],
                    description=product_data["description"],
                    price=product_data["price"],
                    quantity=product_data["quantity"],
                    category=product_data["category"],
                    seller_id=admin_user.id,
                    is_active=True,
                    created_at=datetime.utcnow() - timedelta(days=100)  # Old timestamp so newer user products appear on top
                )
                product.set_images(product_data["images"])
                db.session.add(product)
                inserted_count += 1
        
        if inserted_count > 0:
            db.session.commit()
            current_app.logger.info(f"✅ Created {inserted_count} new marketplace products")
    except Exception as e:
        current_app.logger.error(f"❌ Error seeding marketplace: {e}")
        import traceback
        current_app.logger.error(traceback.format_exc())
        db.session.rollback()

@ecommerce_bp.route('/')
def product_list():
    q = request.args.get('q', '', type=str).strip()
    category = request.args.get('category', '', type=str).strip()
    sort = request.args.get('sort', 'newest', type=str)
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('PRODUCTS_PER_PAGE', 12)

    # Ensure marketplace has products
    _ensure_marketplace_seeded()

    # Build query for active products only
    query = Product.query.filter_by(is_active=True)
    
    # Apply search filter if provided
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Product.title.ilike(like), Product.description.ilike(like)))
    
    # Apply category filter if provided
    if category:
        query = query.filter(Product.category.ilike(f"%{category}%"))

    # Apply sorting
    if sort == 'price_asc':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Product.price.desc())
    elif sort == 'title_asc':
        query = query.order_by(Product.title.asc())
    elif sort == 'title_desc':
        query = query.order_by(Product.title.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    # Paginate results
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('ecommerce/product_list.html', 
                         products=pagination.items, 
                         pagination=pagination, 
                         q=q, 
                         category=category, 
                         sort=sort)

@ecommerce_bp.route('/<int:product_id>')
def product_detail(product_id):
    product = get_or_404(Product, product_id)
    return render_template('ecommerce/product_detail.html', product=product)

@ecommerce_bp.route('/create', methods=['GET','POST'])
@role_required('admin', 'farmer', 'user', 'consultant')  # All authenticated users can create products
def create():

    form = ProductForm()
    if form.validate_on_submit():
        product = Product(
            title=form.title.data,
            description=form.description.data,
            price=form.price.data,
            quantity=form.quantity.data,
            category=form.category.data,
            seller_id=current_user.id
        )

        # Handle multiple image uploads
        images = []
        files = request.files.getlist('images')
        products_folder = current_app.config.get('PRODUCTS_UPLOAD_FOLDER', os.path.join(current_app.root_path, 'static', 'uploads', 'products'))
        os.makedirs(products_folder, exist_ok=True)
        for file in files:
            if file and file.filename:
                filename = secure_filename(file.filename)
                ext = os.path.splitext(filename)[1].lower()
                if ext in ['.jpg','.jpeg','.png','.gif','.webp']:
                    unique = f"{uuid.uuid4().hex}{ext}"
                    save_path = os.path.join(products_folder, unique)
                    file.save(save_path)
                    images.append(f"uploads/products/{unique}")

        if images:
            product.set_images(images)

        db.session.add(product)
        db.session.commit()
        flash('Product created successfully!', 'success')
        return redirect(url_for('ecommerce.product_detail', product_id=product.id))
    return render_template('ecommerce/product_create.html', form=form)

@ecommerce_bp.route('/<int:product_id>/edit', methods=['GET','POST'])
@login_required
def edit(product_id):
    product = get_or_404(Product, product_id)
    # Check if user owns the product or is admin
    if product.seller_id != current_user.id and current_user.role != 'admin':
        flash('Access denied. You can only edit your own products.', 'error')
        return redirect(url_for('ecommerce.product_list'))

    form = ProductForm(obj=product)
    if form.validate_on_submit():
        form.populate_obj(product)

        # Handle image uploads
        files = request.files.getlist('images')
        if files and any(f.filename for f in files):
            images = []
            products_folder = current_app.config.get('PRODUCTS_UPLOAD_FOLDER', os.path.join(current_app.root_path, 'static', 'uploads', 'products'))
            os.makedirs(products_folder, exist_ok=True)
            for file in files:
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    ext = os.path.splitext(filename)[1].lower()
                    if ext in ['.jpg','.jpeg','.png','.gif','.webp']:
                        unique = f"{uuid.uuid4().hex}{ext}"
                        save_path = os.path.join(products_folder, unique)
                        file.save(save_path)
                        images.append(f"uploads/products/{unique}")
            if images:
                product.set_images(images)

        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('ecommerce.product_detail', product_id=product.id))
    return render_template('ecommerce/product_create.html', form=form, product=product)

@ecommerce_bp.route('/<int:product_id>/delete', methods=['POST'])
@login_required
def delete(product_id):
    product = get_or_404(Product, product_id)
    # Check if user owns the product or is admin
    if product.seller_id != current_user.id and current_user.role != 'admin':
        flash('Access denied. You can only delete your own products.', 'error')
        return redirect(url_for('ecommerce.product_list'))

    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('ecommerce.product_list'))

# API endpoint for AJAX search
@ecommerce_bp.route('/api/search')
def api_search():
    q = request.args.get('q', '', type=str).strip()
    if not q:
        return jsonify([])

    products = Product.query.filter(
        Product.is_active == True,
        or_(Product.title.ilike(f"%{q}%"), Product.description.ilike(f"%{q}%"))
    ).limit(10).all()

    results = [{
        'id': p.id,
        'title': p.title,
        'price': p.price,
        'image': p.get_images()[0] if p.get_images() else None
    } for p in products]

    return jsonify(results)
