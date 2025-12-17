"""
Test script for cart functionality
Tests that cart operations work without serialization errors
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from db import db
from models.product import Product
from utils.cart import get_cart, add_to_cart, get_cart_with_products, clear_cart

def test_cart():
    """Test cart functionality"""
    with app.app_context():
        print("🧪 Testing Cart Functionality\n")
        
        # Get some products from DB
        products = db.session.query(Product).filter_by(is_active=True).limit(3).all()
        
        if not products:
            print("❌ No products found in database. Please seed products first.")
            return False
        
        print(f"✅ Found {len(products)} products to test\n")
        
        # Test 1: Get empty cart
        print("Test 1: Get empty cart")
        with app.test_request_context():
            from flask import session
            session.clear()
            cart = get_cart()
            assert isinstance(cart, dict), "Cart should be a dict"
            assert len(cart) == 0, "Cart should be empty"
            print("   ✅ Empty cart is a dict\n")
        
        # Test 2: Add products to cart
        print("Test 2: Add products to cart")
        with app.test_request_context():
            from flask import session
            session.clear()
            
            for i, product in enumerate(products[:2], 1):
                success, message = add_to_cart(product.id, i)
                assert success, f"Failed to add product {product.id}: {message}"
                print(f"   ✅ Added {product.title} (qty: {i})")
            
            cart = get_cart()
            assert len(cart) == 2, f"Expected 2 items, got {len(cart)}"
            print(f"   ✅ Cart has {len(cart)} items\n")
        
        # Test 3: Verify cart is JSON serializable
        print("Test 3: Verify cart is JSON serializable")
        import json
        try:
            cart_json = json.dumps(cart)
            cart_loaded = json.loads(cart_json)
            assert isinstance(cart_loaded, dict), "Cart should be a dict after JSON round-trip"
            print("   ✅ Cart is JSON serializable\n")
        except TypeError as e:
            print(f"   ❌ Cart is NOT JSON serializable: {e}\n")
            return False
        
        # Test 4: Get cart with products
        print("Test 4: Get cart with products (enriched)")
        with app.test_request_context():
            from flask import session
            session['cart'] = cart  # Restore cart
            
            enriched = get_cart_with_products()
            assert len(enriched) == 2, f"Expected 2 enriched items, got {len(enriched)}"
            
            total = sum(item['subtotal'] for item in enriched)
            print(f"   ✅ Got {len(enriched)} enriched items")
            print(f"   ✅ Total: PKR {total:.2f}\n")
            
            # Verify each item has required fields
            for item in enriched:
                assert 'product_id' in item
                assert 'quantity' in item
                assert 'price' in item
                assert 'subtotal' in item
                assert 'product' in item  # ORM object for template
                assert isinstance(item['product'], Product)
            print("   ✅ All items have required fields\n")
        
        # Test 5: Clear cart
        print("Test 5: Clear cart")
        with app.test_request_context():
            from flask import session
            session['cart'] = cart
            clear_cart()
            cart_after = get_cart()
            assert len(cart_after) == 0, "Cart should be empty after clear"
            print("   ✅ Cart cleared successfully\n")
        
        print("✅ All cart tests passed!\n")
        return True

if __name__ == '__main__':
    try:
        success = test_cart()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)





