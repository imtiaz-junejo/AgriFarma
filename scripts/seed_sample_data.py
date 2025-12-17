"""
Seed Sample Data for AgriFarma
Adds 7-8 sample entries for Forum, Blog, Stories, and Consultancy sections
Run with: python scripts/seed_sample_data.py
"""
import sys
import os
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
from db import db
from models.post import Post, Reply
from models.story import Blog, BlogComment, Story
from models.consultant import ConsultantProfile
from models.product import Product
from models.user import User, ExpertiseLevel
from werkzeug.security import generate_password_hash
import json

def create_sample_users():
    """Create sample users for forum posts, blogs, and consultants"""
    users = []
    
    # Forum users
    forum_users = [
        {"name": "FarmerAhmed", "email": "farmer.ahmed@example.com", "location_city": "Hyderabad"},
        {"name": "SindhGrower", "email": "sindh.grower@example.com", "location_city": "Karachi"},
        {"name": "GreenField", "email": "green.field@example.com", "location_city": "Larkana"},
        {"name": "AgriBoss", "email": "agri.boss@example.com", "location_city": "Sukkur"},
        {"name": "TechFarmer", "email": "tech.farmer@example.com", "location_city": "Nawabshah"},
        {"name": "RuralGrow", "email": "rural.grow@example.com", "location_city": "Badin"},
        {"name": "FarmLife", "email": "farm.life@example.com", "location_city": "Thatta"},
        {"name": "EcoAgro", "email": "eco.agro@example.com", "location_city": "Mirpurkhas"},
    ]
    
    # Blog authors
    blog_authors = [
        {"name": "AgriTech News", "email": "agritech.news@example.com"},
        {"name": "EcoFarm Journal", "email": "ecofarm.journal@example.com"},
        {"name": "TechAgro", "email": "tech.agro@example.com"},
        {"name": "AgriMentor", "email": "agri.mentor@example.com"},
        {"name": "Green Sindh Foundation", "email": "green.sindh@example.com"},
        {"name": "SoilLab Experts", "email": "soillab.experts@example.com"},
        {"name": "AgriFarma Team", "email": "agrifarma.team@example.com"},
        {"name": "Irrigation Experts", "email": "irrigation.experts@example.com"},
    ]
    
    # Admin user
    admin_users = [
        {"name": "Administrator", "email": "admin@agrifarma.com", "location_city": "Sindh"},
    ]

    # Consultant users
    consultant_users = [
        {"name": "Dr. Imran Qureshi", "email": "imran.qureshi@agrifarma.pk", "expertise": "Crop Disease Management"},
        {"name": "Engr. Fatima Shah", "email": "fatima.shah@agrifarma.pk", "expertise": "Smart Irrigation & Precision Agriculture"},
        {"name": "Dr. Rashid Memon", "email": "rashid.memon@agrifarma.pk", "expertise": "Soil Fertility & Crop Nutrition"},
        {"name": "Sara Tariq", "email": "sara.tariq@agrifarma.pk", "expertise": "Agribusiness & Export Consulting"},
        {"name": "Bilal Ahmed", "email": "bilal.ahmed@agrifarma.pk", "expertise": "Organic Farming & Sustainability"},
        {"name": "Dr. Nadia Khan", "email": "nadia.khan@agrifarma.pk", "expertise": "Pest & Disease Control Specialist"},
        {"name": "Hamza Ali", "email": "hamza.ali@agrifarma.pk", "expertise": "Agritech & Digital Farming Tools"},
        {"name": "Dr. Ayesha Malik", "email": "ayesha.malik@agrifarma.pk", "expertise": "Climate-Smart Agriculture"},
    ]
    
    all_users = forum_users + blog_authors + consultant_users + admin_users
    default_password = generate_password_hash("sample123")
    
    created_users = {}
    
    for user_data in all_users:
        email = user_data["email"]
        existing = User.query.filter_by(email=email).first()
        if not existing:
            # Determine role and expertise
            is_consultant = email.endswith("@agrifarma.pk")
            is_admin = email == "admin@agrifarma.com"
            has_title = "Dr." in user_data["name"] or "Engr." in user_data["name"]
            
            user = User(
                name=user_data["name"],
                email=email,
                password_hash=default_password,
                location_city=user_data.get("location_city", "Sindh"),
                location_state="Sindh",
                location_country="Pakistan",
                profession=user_data.get("expertise", "Farmer"),
                expertise_level=ExpertiseLevel.EXPERT if has_title else ExpertiseLevel.INTERMEDIATE,
                role="admin" if is_admin else "consultant" if is_consultant else "user",
                is_active=True,
                is_approved=True if is_consultant or is_admin else False
            )
            db.session.add(user)
            db.session.flush()
            created_users[email] = user
        else:
            created_users[email] = existing
    
    db.session.commit()
    return created_users

def seed_forum_posts(users):
    """Seed forum posts"""
    forum_data = [
        {
            "title": "Best Fertilizers for Wheat Growth in Sindh?",
            "author_email": "farmer.ahmed@example.com",
            "category": "Crop Care",
            "content": "I'm growing wheat near Hyderabad — any recommendations for organic fertilizers that boost yield? I've been using traditional methods but want to improve my harvest this season.",
            "replies_count": 12,
            "days_ago": 2
        },
        {
            "title": "How to Control Aphids Naturally?",
            "author_email": "sindh.grower@example.com",
            "category": "Pest Control",
            "content": "Looking for natural solutions to get rid of aphids without harming soil quality. Has anyone tried neem oil or other organic methods?",
            "replies_count": 8,
            "days_ago": 3
        },
        {
            "title": "Is Drip Irrigation Worth the Cost?",
            "author_email": "green.field@example.com",
            "category": "Irrigation",
            "content": "Planning to install a drip system — does it really save water and increase output? What's the initial investment and payback period?",
            "replies_count": 15,
            "days_ago": 7
        },
        {
            "title": "Current Market Price for Sugarcane?",
            "author_email": "agri.boss@example.com",
            "category": "Market Prices",
            "content": "Anyone has recent sugarcane market rates in Sindh region? Looking to sell my harvest and want to know the best time.",
            "replies_count": 5,
            "days_ago": 0
        },
        {
            "title": "Wheat Diseases Early Warning Signs",
            "author_email": "tech.farmer@example.com",
            "category": "Crop Protection",
            "content": "How to identify early symptoms of wheat rust and protect the crop effectively. Need advice on preventive measures.",
            "replies_count": 10,
            "days_ago": 14
        },
        {
            "title": "Best Crop Rotation Plans for Cotton",
            "author_email": "rural.grow@example.com",
            "category": "Crop Planning",
            "content": "Which crops work best after cotton for soil restoration? I want to maintain soil fertility for next season.",
            "replies_count": 7,
            "days_ago": 7
        },
        {
            "title": "How to Register as a Verified Farmer on AgriFarma?",
            "author_email": "farm.life@example.com",
            "category": "Community",
            "content": "Anyone knows the process of getting verified on the platform? What are the benefits?",
            "replies_count": 9,
            "days_ago": 5
        },
        {
            "title": "What Are the Best Organic Pesticides in 2025?",
            "author_email": "eco.agro@example.com",
            "category": "Pest Control",
            "content": "Looking for tested and effective organic pesticides available in Pakistan. Prefer locally available options.",
            "replies_count": 11,
            "days_ago": 3
        }
    ]
    
    for data in forum_data:
        existing = Post.query.filter_by(title=data["title"]).first()
        if existing:
            continue
            
        author = users.get(data["author_email"])
        if not author:
            continue
            
        post = Post(
            title=data["title"],
            content=data["content"],
            author_id=author.id,
            category=data["category"],
            created_at=datetime.utcnow() - timedelta(days=data["days_ago"]),
            is_deleted=False
        )
        db.session.add(post)
        db.session.flush()
        
        # Add some sample replies
        for i in range(min(3, data["replies_count"])):
            reply_author = list(users.values())[i % len(users)]
            reply = Reply(
                post_id=post.id,
                author_id=reply_author.id,
                content=f"This is a helpful reply #{i+1} to the discussion about {data['title']}.",
                created_at=datetime.utcnow() - timedelta(days=data["days_ago"] - i)
            )
            db.session.add(reply)
    
    db.session.commit()
    print("[OK] Forum posts seeded")

def seed_blog_posts(users):
    """Seed blog posts"""
    blog_data = [
        {
            "title": "Top 5 Smart Irrigation Techniques Every Farmer Should Know",
            "author_email": "agritech.news@example.com",
            "date": "Nov 10, 2025",
            "coverImage": "https://images.unsplash.com/photo-1581090700227-1e37b190418e?w=800&h=600&fit=crop",
            "content": "Smart irrigation saves water, energy, and time. Here's how you can implement it on your farm. Modern irrigation systems use sensors and automation to optimize water usage, reducing waste by up to 50% while maintaining crop health.",
            "category": "Irrigation"
        },
        {
            "title": "The Rise of Organic Farming in Sindh",
            "author_email": "ecofarm.journal@example.com",
            "date": "Nov 5, 2025",
            "coverImage": "https://images.unsplash.com/photo-1501004318641-b39e6451bec6?w=800&h=600&fit=crop",
            "content": "More farmers in Sindh are adopting organic methods — here's what's driving the change. The demand for chemical-free produce is growing, and farmers are seeing better prices and healthier soil.",
            "category": "Organic Farming"
        },
        {
            "title": "How AI is Transforming Crop Prediction and Planning",
            "author_email": "tech.agro@example.com",
            "date": "Oct 29, 2025",
            "coverImage": "https://images.unsplash.com/photo-1556740738-b6a63e27c4df?w=800&h=600&fit=crop",
            "content": "Artificial Intelligence tools are helping farmers plan crops efficiently based on soil and weather data. AI can predict yields, identify diseases early, and optimize planting schedules.",
            "category": "Technology"
        },
        {
            "title": "5 Common Mistakes New Farmers Make",
            "author_email": "agri.mentor@example.com",
            "date": "Oct 20, 2025",
            "coverImage": "https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800&h=600&fit=crop",
            "content": "Avoid these common pitfalls that reduce yield and increase cost for beginner farmers. Learn from experienced farmers' mistakes and start your farming journey on the right foot.",
            "category": "Farming Tips"
        },
        {
            "title": "Building a Sustainable Agriculture Future for Pakistan",
            "author_email": "green.sindh@example.com",
            "date": "Oct 10, 2025",
            "coverImage": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800&h=600&fit=crop",
            "content": "From renewable energy to eco-friendly fertilizer — Pakistan's journey toward sustainable farming. Discover how local farmers are leading the change.",
            "category": "Sustainability"
        },
        {
            "title": "Why Soil Testing is the Key to Better Yield",
            "author_email": "soillab.experts@example.com",
            "date": "Sep 25, 2025",
            "coverImage": "https://images.unsplash.com/photo-1605733160314-4b2a17e1a9e8?w=800&h=600&fit=crop",
            "content": "Knowing your soil's health is essential — here's how to interpret test results and improve fertility. Regular soil testing helps you make informed decisions about fertilizers and amendments.",
            "category": "Soil Management"
        },
        {
            "title": "Agri Startups: Young Entrepreneurs Revolutionizing Rural Economy",
            "author_email": "agrifarma.team@example.com",
            "date": "Sep 10, 2025",
            "coverImage": "https://images.unsplash.com/photo-1599423300746-b62533397364?w=800&h=600&fit=crop",
            "content": "Meet the new generation of farmers who are combining technology with traditional wisdom. These young entrepreneurs are creating innovative solutions for modern farming challenges.",
            "category": "Innovation"
        },
        {
            "title": "Water Scarcity Solutions: Tips for Arid Regions",
            "author_email": "irrigation.experts@example.com",
            "date": "Aug 22, 2025",
            "coverImage": "https://images.unsplash.com/photo-1520024146166-5f12f69bbf1b?w=800&h=600&fit=crop",
            "content": "Learn how small-scale farmers in dry zones can conserve water and maintain crop quality. Practical tips for water-efficient farming in arid conditions.",
            "category": "Water Management"
        }
    ]
    
    for data in blog_data:
        existing = Blog.query.filter_by(title=data["title"]).first()
        if existing:
            continue
            
        author = users.get(data["author_email"])
        if not author:
            continue
        
        # Parse date
        date_parts = data["date"].split()
        month_map = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
                     "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
        created_date = datetime(int(date_parts[2]), month_map[date_parts[0]], int(date_parts[1].rstrip(',')))
        
        blog = Blog(
            title=data["title"],
            content=data["content"],
            author_id=author.id,
            category=data["category"],
            created_at=created_date,
            is_published=True
        )
        
        # Add cover image as attachment
        if data.get("coverImage"):
            blog.set_attachments([data["coverImage"]])
        
        db.session.add(blog)
    
    db.session.commit()
    print("[OK] Blog posts seeded")

def seed_stories():
    """Seed success stories"""
    stories_data = [
        {
            "farmer": "Ali Hassan",
            "location": "Larkana, Sindh",
            "title": "Ali Increased Mango Yield by 40% Using Organic Compost",
            "image": "https://images.unsplash.com/photo-1556767576-cfba5b17b7a7?w=800&h=600&fit=crop",
            "content": "Ali adopted organic compost and water-efficient irrigation, improving his orchard's productivity significantly. His mango yield increased by 40% in just one season, and the quality of fruits improved dramatically. He now shares his knowledge with other farmers in the region."
        },
        {
            "farmer": "Zahra Baloch",
            "location": "Hyderabad, Sindh",
            "title": "Zahra's Journey from Home Garden to Agri Startup",
            "image": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800&h=600&fit=crop",
            "content": "What began as a backyard project turned into a successful organic vegetable delivery business. Zahra now supplies fresh, chemical-free vegetables to over 200 families weekly and employs 5 local women."
        },
        {
            "farmer": "Rehman Soomro",
            "location": "Badin",
            "title": "Turning Saline Land into Productive Fields",
            "image": "https://images.unsplash.com/photo-1581090700227-1e37b190418e?w=800&h=600&fit=crop",
            "content": "With guidance from AgriFarma consultants, Rehman successfully reclaimed his saline land using gypsum treatment. His previously unusable 10 acres now produce healthy crops, and he's planning to expand."
        },
        {
            "farmer": "Sana Mir",
            "location": "Nawabshah",
            "title": "Women Empowerment Through Mushroom Farming",
            "image": "https://images.unsplash.com/photo-1501004318641-b39e6451bec6?w=800&h=600&fit=crop",
            "content": "Sana trained 25 women in her community to cultivate and sell mushrooms profitably. The initiative has created a sustainable income source for many families and empowered women in agriculture."
        },
        {
            "farmer": "Faraz Qureshi",
            "location": "Sukkur",
            "title": "Solar-Powered Irrigation Changed My Farm",
            "image": "https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800&h=600&fit=crop",
            "content": "Faraz switched to solar irrigation, cutting costs by 60% while maintaining consistent water supply. The investment paid off in 18 months, and he's now energy-independent."
        },
        {
            "farmer": "Bushra Sheikh",
            "location": "Thatta",
            "title": "Bushra's Organic Rice Brand Goes National",
            "image": "https://images.unsplash.com/photo-1556767576-cfba5b17b7a7?w=800&h=600&fit=crop",
            "content": "Her locally grown, chemical-free rice gained recognition in organic stores across Pakistan. Bushra's brand 'Green Sindh Rice' is now available in major cities and exports are growing."
        },
        {
            "farmer": "Imran Abbas",
            "location": "Mirpurkhas",
            "title": "From Debt to Profit: The Power of Crop Rotation",
            "image": "https://images.unsplash.com/photo-1520024146166-5f12f69bbf1b?w=800&h=600&fit=crop",
            "content": "Imran adopted crop rotation techniques, improving soil fertility and achieving record profits. He cleared all debts and is now planning to expand his operations with modern equipment."
        },
        {
            "farmer": "Asma Noor",
            "location": "Karachi Rural",
            "title": "Urban Hydroponics Success Story",
            "image": "https://images.unsplash.com/photo-1599423300746-b62533397364?w=800&h=600&fit=crop",
            "content": "Asma set up a rooftop hydroponics farm, providing fresh greens to over 100 families monthly. Her innovative approach has inspired many urban farmers and reduced food miles significantly."
        }
    ]
    
    for data in stories_data:
        existing = Story.query.filter_by(title=data["title"]).first()
        if existing:
            continue
            
        story = Story(
            title=data["title"],
            content=data["content"],
            image=data["image"],
            author_name=data["farmer"],
            author_email=f"{data['farmer'].lower().replace(' ', '.')}@example.com",
            created_at=datetime.utcnow() - timedelta(days=len(stories_data) - stories_data.index(data))
        )
        db.session.add(story)
    
    db.session.commit()
    print("[OK] Success stories seeded")

def seed_consultants(users):
    """Seed consultant profiles"""
    consultants_data = [
        {
            "name": "Dr. Imran Qureshi",
            "email": "imran.qureshi@agrifarma.pk",
            "expertise": "Crop Disease Management",
            "experience": "10 years",
            "bio": "Expert in identifying and treating crop diseases. Specialized in wheat, rice, and cotton diseases with over 10 years of field experience.",
            "skills": "Plant Pathology, Disease Diagnosis, Integrated Pest Management, Crop Protection",
            "categories": ["Crop Disease Management", "Plant Pathology", "Crop Protection"]
        },
        {
            "name": "Engr. Fatima Shah",
            "email": "fatima.shah@agrifarma.pk",
            "expertise": "Smart Irrigation & Precision Agriculture",
            "experience": "8 years",
            "bio": "Agricultural engineer specializing in smart irrigation systems and precision farming technologies. Helps farmers optimize water usage and increase yields.",
            "skills": "Irrigation Design, Sensor Technology, Water Management, Precision Agriculture",
            "categories": ["Smart Irrigation", "Precision Agriculture", "Water Management"]
        },
        {
            "name": "Dr. Rashid Memon",
            "email": "rashid.memon@agrifarma.pk",
            "expertise": "Soil Fertility & Crop Nutrition",
            "experience": "12 years",
            "bio": "Soil scientist with extensive experience in soil testing, nutrient management, and organic farming. Helps farmers improve soil health and crop nutrition.",
            "skills": "Soil Analysis, Nutrient Management, Organic Fertilizers, Soil Health",
            "categories": ["Soil Fertility", "Crop Nutrition", "Organic Farming"]
        },
        {
            "name": "Sara Tariq",
            "email": "sara.tariq@agrifarma.pk",
            "expertise": "Agribusiness & Export Consulting",
            "experience": "7 years",
            "bio": "Business consultant specializing in agricultural exports and market access. Helps farmers connect with international markets and improve profitability.",
            "skills": "Export Documentation, Market Analysis, Business Planning, Value Chain Development",
            "categories": ["Agribusiness", "Export Consulting", "Market Access"]
        },
        {
            "name": "Bilal Ahmed",
            "email": "bilal.ahmed@agrifarma.pk",
            "expertise": "Organic Farming & Sustainability",
            "experience": "9 years",
            "bio": "Organic farming expert and sustainability consultant. Specializes in transitioning conventional farms to organic practices.",
            "skills": "Organic Certification, Sustainable Practices, Composting, Natural Pest Control",
            "categories": ["Organic Farming", "Sustainability", "Eco-Friendly Practices"]
        },
        {
            "name": "Dr. Nadia Khan",
            "email": "nadia.khan@agrifarma.pk",
            "expertise": "Pest & Disease Control Specialist",
            "experience": "11 years",
            "bio": "Entomologist and pest management specialist. Expert in biological and integrated pest management strategies for various crops.",
            "skills": "Pest Identification, Biological Control, IPM Strategies, Pesticide Management",
            "categories": ["Pest Control", "Disease Management", "IPM"]
        },
        {
            "name": "Hamza Ali",
            "email": "hamza.ali@agrifarma.pk",
            "expertise": "Agritech & Digital Farming Tools",
            "experience": "6 years",
            "bio": "Technology consultant helping farmers adopt digital tools, farm management software, and IoT solutions for modern agriculture.",
            "skills": "Farm Management Software, IoT Sensors, Data Analytics, Digital Agriculture",
            "categories": ["Agritech", "Digital Farming", "Technology"]
        },
        {
            "name": "Dr. Ayesha Malik",
            "email": "ayesha.malik@agrifarma.pk",
            "expertise": "Climate-Smart Agriculture",
            "experience": "9 years",
            "bio": "Climate adaptation specialist helping farmers cope with changing weather patterns and implement climate-resilient farming practices.",
            "skills": "Climate Adaptation, Weather Forecasting, Resilient Crops, Risk Management",
            "categories": ["Climate-Smart Agriculture", "Climate Adaptation", "Risk Management"]
        }
    ]
    
    for data in consultants_data:
        user = users.get(data["email"])
        if not user:
            continue
            
        existing = ConsultantProfile.query.filter_by(user_id=user.id).first()
        if existing:
            continue
        
        consultant = ConsultantProfile(
            user_id=user.id,
            bio=data["bio"],
            skills=data["skills"],
            contact_email=data["email"],
            approved=True
        )
        consultant.set_categories(data["categories"])
        db.session.add(consultant)
    
    db.session.commit()
    print("[OK] Consultants seeded")

def seed_products(users):
    """Seed sample products"""
    products_data = [
        {
            "title": "Organic Wheat Seeds - Premium Quality",
            "description": "High-yield organic wheat seeds suitable for Sindh region. Resistant to common diseases and adapted to local climate conditions.",
            "price": 2500.00,
            "quantity": 50,
            "category": "Seeds",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-karolina-grabowska-4207910.jpg"]
        },
        {
            "title": "Neem Oil - Natural Pesticide (1L)",
            "description": "Pure neem oil extracted from neem seeds. Effective against aphids, mites, and other pests. 100% organic and safe for crops.",
            "price": 450.00,
            "quantity": 100,
            "category": "Pesticides",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-prashanth-r-7160461-15014490.jpg"]
        },
        {
            "title": "Drip Irrigation Kit - Complete Set",
            "description": "Complete drip irrigation system for small farms. Includes pipes, emitters, filters, and installation guide. Saves up to 60% water.",
            "price": 8500.00,
            "quantity": 25,
            "category": "Irrigation",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-rachel-claire-5531372.jpg"]
        },
        {
            "title": "Organic Compost - 50kg Bag",
            "description": "Premium organic compost made from farm waste and green manure. Rich in nutrients and improves soil structure.",
            "price": 1200.00,
            "quantity": 75,
            "category": "Fertilizers",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-soubhik96-31258561.jpg"]
        },
        {
            "title": "Cotton Seeds - BT Variety",
            "description": "High-quality BT cotton seeds resistant to bollworm. Suitable for Sindh cotton belt with excellent fiber quality.",
            "price": 3200.00,
            "quantity": 40,
            "category": "Seeds",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-alex-jaison-1690209427-29037025.jpg"]
        },
        {
            "title": "Solar Water Pump - 2HP",
            "description": "Solar-powered water pump for irrigation. 2HP capacity, suitable for medium-sized farms. Includes solar panels and controller.",
            "price": 45000.00,
            "quantity": 10,
            "category": "Equipment",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-kkwritesofficial-11583025.jpg"]
        },
        {
            "title": "Rice Seeds - Basmati Variety",
            "description": "Premium basmati rice seeds for export quality rice. Long grain, aromatic, and high market value.",
            "price": 2800.00,
            "quantity": 60,
            "category": "Seeds",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-asim-raza-khan-621461-12558312.jpg"]
        },
        {
            "title": "Soil Testing Kit - Complete",
            "description": "Professional soil testing kit for pH, nutrients, and organic matter. Includes all reagents and testing guide.",
            "price": 3500.00,
            "quantity": 30,
            "category": "Tools",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/project-4.jpg"]
        },
        {
            "title": "Organic Tomato Seeds - Hybrid Variety",
            "description": "High-yield hybrid tomato seeds perfect for home gardens and commercial farming. Disease-resistant and produces large, juicy tomatoes.",
            "price": 850.00,
            "quantity": 80,
            "category": "Seeds",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-karolina-grabowska-4207910.jpg"]
        },
        {
            "title": "NPK Fertilizer - 20-20-20 (25kg)",
            "description": "Balanced NPK fertilizer with equal parts nitrogen, phosphorus, and potassium. Suitable for all crops and promotes healthy growth.",
            "price": 2800.00,
            "quantity": 45,
            "category": "Fertilizers",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-soubhik96-31258561.jpg"]
        },
        {
            "title": "Urea Fertilizer - 46% Nitrogen (50kg)",
            "description": "High-nitrogen urea fertilizer for rapid plant growth. Essential for leafy vegetables and crops requiring nitrogen boost.",
            "price": 3200.00,
            "quantity": 35,
            "category": "Fertilizers",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/organic-subsidy.jpg"]
        },
        {
            "title": "Garden Pruning Shears - Professional Grade",
            "description": "Heavy-duty pruning shears with sharp stainless steel blades. Perfect for trimming plants, trees, and maintaining healthy crops.",
            "price": 1200.00,
            "quantity": 55,
            "category": "Tools",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/certified.jpg"]
        },
        {
            "title": "Backpack Sprayer - 20L Capacity",
            "description": "Professional backpack sprayer for pesticides and fertilizers. Adjustable nozzle, comfortable straps, and durable construction.",
            "price": 4500.00,
            "quantity": 20,
            "category": "Tools",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/irrigation.jpg"]
        },
        {
            "title": "Corn Seeds - Sweet Corn Variety",
            "description": "Premium sweet corn seeds with high sugar content. Fast-growing variety suitable for Sindh climate with excellent yield potential.",
            "price": 1500.00,
            "quantity": 70,
            "category": "Seeds",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-asim-raza-khan-621461-12558312.jpg"]
        },
        {
            "title": "Broad-Spectrum Insecticide - 500ml",
            "description": "Effective insecticide for controlling aphids, whiteflies, and other common pests. Safe for use on vegetables and fruits when used as directed.",
            "price": 650.00,
            "quantity": 90,
            "category": "Pesticides",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-prashanth-r-7160461-15014490.jpg"]
        },
        {
            "title": "Fungicide - Copper-Based (1L)",
            "description": "Copper-based fungicide for preventing and treating fungal diseases in crops. Effective against blight, rust, and mildew.",
            "price": 850.00,
            "quantity": 65,
            "category": "Pesticides",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-prashanth-r-7160461-15014490.jpg"]
        },
        {
            "title": "Tractor Plow Attachment - Heavy Duty",
            "description": "Heavy-duty plow attachment for tractors. Perfect for soil preparation and tilling. Compatible with most standard tractors.",
            "price": 25000.00,
            "quantity": 15,
            "category": "Equipment",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-kkwritesofficial-11583025.jpg"]
        },
        {
            "title": "Portable Harvester - Manual Operation",
            "description": "Manual portable harvester for small-scale farming. Lightweight, easy to use, and perfect for harvesting grains and vegetables.",
            "price": 15000.00,
            "quantity": 18,
            "category": "Equipment",
            "seller_email": "admin@agrifarma.com",
            "images": ["images/marketplace/pexels-rachel-claire-5531372.jpg"]
        }
    ]

    for data in products_data:
        existing = Product.query.filter_by(title=data["title"]).first()
        if existing:
            continue

        seller = users.get(data["seller_email"])
        if not seller:
            continue

        product = Product(
            title=data["title"],
            description=data["description"],
            price=data["price"],
            quantity=data["quantity"],
            category=data["category"],
            seller_id=seller.id,
            is_active=True
        )
        product.set_images(data["images"])
        db.session.add(product)

    db.session.commit()
    print("[OK] Products seeded")

def main():
    """Main function to seed all sample data"""
    with app.app_context():
        print("Starting to seed sample data...")
        
        # Create sample users
        users = create_sample_users()
        print("[OK] Sample users created")
        
        # Seed data
        seed_forum_posts(users)
        seed_blog_posts(users)
        seed_stories()
        seed_consultants(users)
        seed_products(users)
        
        print("\n[SUCCESS] All sample data seeded successfully!")
        print(f"   - Forum posts: {Post.query.count()}")
        print(f"   - Blog posts: {Blog.query.filter_by(is_published=True).count()}")
        print(f"   - Success stories: {Story.query.count()}")
        print(f"   - Consultants: {ConsultantProfile.query.filter_by(approved=True).count()}")
        print(f"   - Products: {Product.query.filter_by(is_active=True).count()}")

if __name__ == '__main__':
    main()

