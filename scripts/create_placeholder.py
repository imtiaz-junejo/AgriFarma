"""
Create placeholder image for marketplace products if it doesn't exist
"""
import os
from PIL import Image, ImageDraw, ImageFont

def create_placeholder_image():
    """Create a simple placeholder image for products"""
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    placeholder_path = os.path.join(basedir, 'static', 'images', 'marketplace', 'placeholder.jpg')
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(placeholder_path), exist_ok=True)
    
    # Check if placeholder already exists
    if os.path.exists(placeholder_path):
        print(f"✅ Placeholder image already exists: {placeholder_path}")
        return
    
    try:
        # Create a simple 400x400 placeholder image
        img = Image.new('RGB', (400, 400), color=(239, 227, 194))  # Light beige background
        draw = ImageDraw.Draw(img)
        
        # Draw a simple border
        draw.rectangle([10, 10, 390, 390], outline=(18, 53, 36), width=3)  # Dark green border
        
        # Try to add text (if font available)
        try:
            # Try to use a default font
            font_size = 40
            text = "No Image"
            # Get text bounding box
            bbox = draw.textbbox((0, 0), text)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            # Center the text
            position = ((400 - text_width) // 2, (400 - text_height) // 2)
            draw.text(position, text, fill=(18, 53, 36))  # Dark green text
        except:
            # If font fails, just draw a simple shape
            draw.ellipse([150, 150, 250, 250], fill=(18, 53, 36))
        
        # Save as JPEG
        img.save(placeholder_path, 'JPEG', quality=85)
        print(f"✅ Created placeholder image: {placeholder_path}")
    except ImportError:
        # PIL not available, create a minimal placeholder using a simple method
        print("⚠️  PIL not available, creating minimal placeholder...")
        # Create a simple text file that can serve as placeholder
        # In production, you should have a real placeholder.jpg file
        with open(placeholder_path.replace('.jpg', '.txt'), 'w') as f:
            f.write("Placeholder image - replace with actual placeholder.jpg")
        print(f"⚠️  Please manually add placeholder.jpg to: {os.path.dirname(placeholder_path)}")
    except Exception as e:
        print(f"⚠️  Error creating placeholder: {e}")
        print(f"⚠️  Please manually add placeholder.jpg to: {os.path.dirname(placeholder_path)}")

if __name__ == '__main__':
    create_placeholder_image()





