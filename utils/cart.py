"""
Cart utility functions for managing session-based shopping cart
Ensures cart data is always JSON-serializable (no ORM objects)
"""
from flask import session, current_app
from db import db
from models.product import Product
import logging

def _get_logger():
    """Get logger from current app context"""
    try:
        return current_app.logger
    except:
        return logging.getLogger(__name__)

def get_cart():
    """
    Get cart from session in dict format: {product_id: {qty, price, title, image}}
    Returns dict format for easy access
    """
    cart = session.get('cart', {})
    
    logger = _get_logger()
    
    # Migration: Convert old list format to dict format if needed
    if isinstance(cart, list):
        logger.warning("Converting old cart format (list) to new format (dict)")
        new_cart = {}
        for item in cart:
            if isinstance(item, dict) and 'product_id' in item:
                product_id = str(item['product_id'])
                new_cart[product_id] = {
                    'qty': item.get('quantity', 1),
                    'price': float(item.get('price', 0)),
                    'title': item.get('title', 'Unknown Product'),
                    'image': item.get('image', 'placeholder.jpg')
                }
        cart = new_cart
        session['cart'] = cart
        session.modified = True
    
    # Clean up any non-serializable items
    cleaned_cart = {}
    for product_id, item in cart.items():
        try:
            # Ensure all values are serializable
            cleaned_cart[str(product_id)] = {
                'qty': int(item.get('qty', item.get('quantity', 1))),
                'price': float(item.get('price', 0)),
                'title': str(item.get('title', 'Unknown Product')),
                'image': str(item.get('image', 'placeholder.jpg'))
            }
        except (ValueError, TypeError, AttributeError) as e:
            _get_logger().warning(f"Removing invalid cart item {product_id}: {e}")
            continue
    
    if cleaned_cart != cart:
        session['cart'] = cleaned_cart
        session.modified = True
    
    return cleaned_cart

def add_to_cart(product_id, quantity=1):
    """
    Add product to cart (or update quantity if already exists)
    Returns (success: bool, message: str)
    """
    try:
        product = db.session.get(Product, product_id)
        if not product or not product.is_active:
            return False, "Product not available"
        
        if product.quantity <= 0:
            return False, "Product is out of stock"
        
        cart = get_cart()
        product_id_str = str(product_id)
        
        # Get current quantity in cart
        current_qty = cart.get(product_id_str, {}).get('qty', 0)
        new_qty = current_qty + quantity
        
        # Check stock availability
        if new_qty > product.quantity:
            return False, f"Only {product.quantity} items available in stock"
        
        # Get first image or placeholder
        images = product.get_images()
        image = images[0] if images else 'placeholder.jpg'
        # Extract just filename if full path
        if '/' in image:
            image = image.split('/')[-1]
        
        # Update cart
        cart[product_id_str] = {
            'qty': new_qty,
            'price': float(product.price),  # Store price at time of add
            'title': str(product.title),
            'image': str(image)
        }
        
        session['cart'] = cart
        session.modified = True
        
        return True, f"{product.title} added to cart!"
    
    except Exception as e:
        _get_logger().error(f"Error adding to cart: {e}")
        return False, "Error adding product to cart"

def update_cart_item(product_id, quantity):
    """
    Update quantity of item in cart
    Returns (success: bool, message: str)
    """
    try:
        product = db.session.get(Product, product_id)
        if not product or not product.is_active:
            return False, "Product not available"
        
        cart = get_cart()
        product_id_str = str(product_id)
        
        if product_id_str not in cart:
            return False, "Product not in cart"
        
        if quantity <= 0:
            # Remove from cart
            del cart[product_id_str]
            session['cart'] = cart
            session.modified = True
            return True, "Item removed from cart"
        
        # Check stock
        if quantity > product.quantity:
            return False, f"Only {product.quantity} items available in stock"
        
        # Update quantity (keep stored price, but we'll use DB price at checkout)
        cart[product_id_str]['qty'] = quantity
        session['cart'] = cart
        session.modified = True
        
        return True, "Cart updated"
    
    except Exception as e:
        _get_logger().error(f"Error updating cart: {e}")
        return False, "Error updating cart"

def clear_cart():
    """Clear all items from cart"""
    session['cart'] = {}
    session.modified = True

def get_cart_with_products():
    """
    Get cart items enriched with current Product data from DB
    Returns list of dicts with product data and quantities
    """
    cart = get_cart()
    if not cart:
        return []
    
    # Get all product IDs
    product_ids = [int(pid) for pid in cart.keys()]
    
    # Fetch products from DB
    products = db.session.query(Product).filter(
        Product.id.in_(product_ids),
        Product.is_active == True
    ).all()
    
    # Create lookup dict
    products_dict = {p.id: p for p in products}
    
    # Build enriched cart items
    enriched_items = []
    removed_items = []
    
    for product_id_str, cart_item in cart.items():
        product_id = int(product_id_str)
        product = products_dict.get(product_id)
        
        if not product:
            # Product no longer exists or inactive
            removed_items.append(product_id_str)
            continue
        
        # Use DB price (current price) for calculations
        qty = cart_item['qty']
        current_price = float(product.price)
        
        # Validate quantity against current stock
        if qty > product.quantity:
            qty = product.quantity
            cart_item['qty'] = qty
            session.modified = True
        
        enriched_items.append({
            'product_id': product_id,
            'product': product,  # ORM object for template access
            'quantity': qty,
            'price': current_price,  # Use DB price
            'title': product.title,
            'subtotal': current_price * qty,
            'image': cart_item.get('image', 'placeholder.jpg')
        })
    
    # Remove invalid items from cart
    if removed_items:
        for pid in removed_items:
            cart.pop(pid, None)
        session['cart'] = cart
        session.modified = True
        _get_logger().warning(f"Removed {len(removed_items)} invalid items from cart")
    
    return enriched_items

