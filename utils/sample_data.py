"""
Sample/Dummy data for AgriFarma platform
Used as fallback when database is empty
"""

from datetime import datetime, timedelta
from collections import namedtuple

# Simple data classes to mimic model structure
class SamplePost:
    def __init__(self, id, title, content, category, subcategory, created_at, author, replies_count):
        self.id = id
        self.title = title
        self.content = content
        self.category = category
        self.subcategory = subcategory
        self.created_at = created_at
        self.author = author
        self.replies_count = replies_count
        # Create a list-like object for template compatibility
        self.replies = [None] * replies_count  # Mock replies list

class SampleBlog:
    def __init__(self, id, title, content, category, created_at, author, cover_image, short_description, is_published):
        self.id = id
        self.title = title
        self.content = content
        self.category = category
        self.created_at = created_at
        self.author = author
        self.cover_image = cover_image
        self.short_description = short_description
        self.is_published = is_published
        self.comments = []  # Empty comments list for template compatibility
        self.attachments = None  # For get_attachments() method
    
    def get_attachments(self):
        """Return list of attachment paths"""
        if self.cover_image:
            return [self.cover_image]
        return []

SampleStory = namedtuple('SampleStory', ['id', 'title', 'content', 'image', 'author_name', 'created_at', 'farmer', 'location', 'summary'])

class SampleConsultant:
    def __init__(self, id, name, expertise, experience, contact, photo, bio, skills, categories, approved, user):
        self.id = id
        self.name = name
        self.expertise = expertise
        self.experience = experience
        self.contact_email = contact
        self.photo = photo
        self.bio = bio
        self.skills = skills
        self.categories_list = categories
        self.approved = approved
        self.user = user
        # Store categories as JSON string for compatibility
        import json
        self.categories = json.dumps(categories) if categories else None
    
    def get_categories(self):
        """Return list of categories"""
        return self.categories_list if self.categories_list else []

# Sample User for author relationships
class SampleUser:
    def __init__(self, name):
        self.name = name
        self.id = 0

# Forum Sample Data
FORUM_SAMPLE_DATA = [
    SamplePost(
        id=1,
        title="Best Fertilizers for Wheat Growth in Sindh?",
        content="I'm growing wheat near Hyderabad — any recommendations for organic fertilizers that boost yield?",
        category="Crop Care",
        subcategory="Fertilizers",
        created_at=datetime.now() - timedelta(days=2),
        author=SampleUser("FarmerAhmed"),
        replies_count=12
    ),
    SamplePost(
        id=2,
        title="How to Control Aphids Naturally?",
        content="Looking for natural solutions to get rid of aphids without harming soil quality.",
        category="Pest Control",
        subcategory="Organic Solutions",
        created_at=datetime.now() - timedelta(days=3),
        author=SampleUser("SindhGrower"),
        replies_count=8
    ),
    SamplePost(
        id=3,
        title="Is Drip Irrigation Worth the Cost?",
        content="Planning to install a drip system — does it really save water and increase output?",
        category="Irrigation",
        subcategory="Water Management",
        created_at=datetime.now() - timedelta(days=7),
        author=SampleUser("GreenField"),
        replies_count=15
    ),
    SamplePost(
        id=4,
        title="Current Market Price for Sugarcane?",
        content="Anyone has recent sugarcane market rates in Sindh region?",
        category="Market Prices",
        subcategory="Crop Pricing",
        created_at=datetime.now() - timedelta(hours=4),
        author=SampleUser("AgriBoss"),
        replies_count=5
    ),
    SamplePost(
        id=5,
        title="Wheat Diseases Early Warning Signs",
        content="How to identify early symptoms of wheat rust and protect the crop effectively.",
        category="Crop Protection",
        subcategory="Disease Management",
        created_at=datetime.now() - timedelta(days=14),
        author=SampleUser("TechFarmer"),
        replies_count=10
    ),
    SamplePost(
        id=6,
        title="Best Crop Rotation Plans for Cotton",
        content="Which crops work best after cotton for soil restoration?",
        category="Crop Planning",
        subcategory="Rotation",
        created_at=datetime.now() - timedelta(days=7),
        author=SampleUser("RuralGrow"),
        replies_count=7
    ),
    SamplePost(
        id=7,
        title="How to Register as a Verified Farmer on AgriFarma?",
        content="Anyone knows the process of getting verified on the platform?",
        category="Community",
        subcategory="Platform Help",
        created_at=datetime.now() - timedelta(days=5),
        author=SampleUser("FarmLife"),
        replies_count=9
    ),
    SamplePost(
        id=8,
        title="What Are the Best Organic Pesticides in 2025?",
        content="Looking for tested and effective organic pesticides available in Pakistan.",
        category="Pest Control",
        subcategory="Organic Solutions",
        created_at=datetime.now() - timedelta(days=3),
        author=SampleUser("EcoAgro"),
        replies_count=11
    ),
]

# Blog Sample Data
BLOG_SAMPLE_DATA = [
    SampleBlog(
        id=1,
        title="Top 5 Smart Irrigation Techniques Every Farmer Should Know",
        content="Smart irrigation saves water, energy, and time. Here's how you can implement it on your farm. Modern irrigation systems use sensors and automation to optimize water usage, reducing waste by up to 50% while maintaining crop health.",
        category="Irrigation",
        created_at=datetime(2025, 11, 10),
        author=SampleUser("AgriTech News"),
        cover_image="https://images.unsplash.com/photo-1581090700227-1e37b190418e?w=800&h=600&fit=crop",
        short_description="Smart irrigation saves water, energy, and time. Here's how you can implement it on your farm.",
        is_published=True
    ),
    SampleBlog(
        id=2,
        title="The Rise of Organic Farming in Sindh",
        content="More farmers in Sindh are adopting organic methods — here's what's driving the change. The organic movement is gaining momentum as consumers become more health-conscious and environmentally aware.",
        category="Organic Farming",
        created_at=datetime(2025, 11, 5),
        author=SampleUser("EcoFarm Journal"),
        cover_image="https://images.unsplash.com/photo-1501004318641-b39e6451bec6?w=800&h=600&fit=crop",
        short_description="More farmers in Sindh are adopting organic methods — here's what's driving the change.",
        is_published=True
    ),
    SampleBlog(
        id=3,
        title="How AI is Transforming Crop Prediction and Planning",
        content="Artificial Intelligence tools are helping farmers plan crops efficiently based on soil and weather data. AI-powered platforms analyze historical data, weather patterns, and soil conditions to provide accurate yield predictions.",
        category="Technology",
        created_at=datetime(2025, 10, 29),
        author=SampleUser("TechAgro"),
        cover_image="https://images.unsplash.com/photo-1556740738-b6a63e27c4df?w=800&h=600&fit=crop",
        short_description="Artificial Intelligence tools are helping farmers plan crops efficiently based on soil and weather data.",
        is_published=True
    ),
    SampleBlog(
        id=4,
        title="5 Common Mistakes New Farmers Make",
        content="Avoid these common pitfalls that reduce yield and increase cost for beginner farmers. From improper soil preparation to overwatering, learn what to avoid in your farming journey.",
        category="Farming Tips",
        created_at=datetime(2025, 10, 20),
        author=SampleUser("AgriMentor"),
        cover_image="https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800&h=600&fit=crop",
        short_description="Avoid these common pitfalls that reduce yield and increase cost for beginner farmers.",
        is_published=True
    ),
    SampleBlog(
        id=5,
        title="Building a Sustainable Agriculture Future for Pakistan",
        content="From renewable energy to eco-friendly fertilizer — Pakistan's journey toward sustainable farming. Discover how local farmers are leading the way in sustainable agricultural practices.",
        category="Sustainability",
        created_at=datetime(2025, 10, 10),
        author=SampleUser("Green Sindh Foundation"),
        cover_image="https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800&h=600&fit=crop",
        short_description="From renewable energy to eco-friendly fertilizer — Pakistan's journey toward sustainable farming.",
        is_published=True
    ),
    SampleBlog(
        id=6,
        title="Why Soil Testing is the Key to Better Yield",
        content="Knowing your soil's health is essential — here's how to interpret test results and improve fertility. Regular soil testing helps farmers make informed decisions about fertilizers and amendments.",
        category="Soil Management",
        created_at=datetime(2025, 9, 25),
        author=SampleUser("SoilLab Experts"),
        cover_image="https://images.unsplash.com/photo-1605733160314-4b2a17e1a9e8?w=800&h=600&fit=crop",
        short_description="Knowing your soil's health is essential — here's how to interpret test results and improve fertility.",
        is_published=True
    ),
    SampleBlog(
        id=7,
        title="Agri Startups: Young Entrepreneurs Revolutionizing Rural Economy",
        content="Meet the new generation of farmers who are combining technology with traditional wisdom. These innovative startups are bringing modern solutions to age-old farming challenges.",
        category="Agribusiness",
        created_at=datetime(2025, 9, 10),
        author=SampleUser("AgriFarma Team"),
        cover_image="https://images.unsplash.com/photo-1599423300746-b62533397364?w=800&h=600&fit=crop",
        short_description="Meet the new generation of farmers who are combining technology with traditional wisdom.",
        is_published=True
    ),
    SampleBlog(
        id=8,
        title="Water Scarcity Solutions: Tips for Arid Regions",
        content="Learn how small-scale farmers in dry zones can conserve water and maintain crop quality. Effective water management strategies for regions facing water shortages.",
        category="Water Management",
        created_at=datetime(2025, 8, 22),
        author=SampleUser("Irrigation Experts"),
        cover_image="https://images.unsplash.com/photo-1520024146166-5f12f69bbf1b?w=800&h=600&fit=crop",
        short_description="Learn how small-scale farmers in dry zones can conserve water and maintain crop quality.",
        is_published=True
    ),
]

# Stories Sample Data
STORIES_SAMPLE_DATA = [
    SampleStory(
        id=1,
        title="Ali Increased Mango Yield by 40% Using Organic Compost",
        content="Ali adopted organic compost and water-efficient irrigation, improving his orchard's productivity significantly. His success story demonstrates the power of sustainable farming practices.",
        image="https://images.unsplash.com/photo-1556767576-cfba5b17b7a7?w=800&h=600&fit=crop",
        author_name="Ali Hassan",
        created_at=datetime.now() - timedelta(days=10),
        farmer="Ali Hassan",
        location="Larkana, Sindh",
        summary="Ali adopted organic compost and water-efficient irrigation, improving his orchard's productivity significantly."
    ),
    SampleStory(
        id=2,
        title="Zahra's Journey from Home Garden to Agri Startup",
        content="What began as a backyard project turned into a successful organic vegetable delivery business. Zahra's entrepreneurial spirit and dedication to organic farming have inspired many in her community.",
        image="https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=800&h=600&fit=crop",
        author_name="Zahra Baloch",
        created_at=datetime.now() - timedelta(days=15),
        farmer="Zahra Baloch",
        location="Hyderabad, Sindh",
        summary="What began as a backyard project turned into a successful organic vegetable delivery business."
    ),
    SampleStory(
        id=3,
        title="Turning Saline Land into Productive Fields",
        content="With guidance from AgriFarma consultants, Rehman successfully reclaimed his saline land using gypsum treatment. His land, once considered unusable, now produces healthy crops.",
        image="https://images.unsplash.com/photo-1581090700227-1e37b190418e?w=800&h=600&fit=crop",
        author_name="Rehman Soomro",
        created_at=datetime.now() - timedelta(days=20),
        farmer="Rehman Soomro",
        location="Badin",
        summary="With guidance from AgriFarma consultants, Rehman successfully reclaimed his saline land using gypsum treatment."
    ),
    SampleStory(
        id=4,
        title="Women Empowerment Through Mushroom Farming",
        content="Sana trained 25 women in her community to cultivate and sell mushrooms profitably. This initiative has created sustainable income opportunities for rural women.",
        image="https://images.unsplash.com/photo-1501004318641-b39e6451bec6?w=800&h=600&fit=crop",
        author_name="Sana Mir",
        created_at=datetime.now() - timedelta(days=25),
        farmer="Sana Mir",
        location="Nawabshah",
        summary="Sana trained 25 women in her community to cultivate and sell mushrooms profitably."
    ),
    SampleStory(
        id=5,
        title="Solar-Powered Irrigation Changed My Farm",
        content="Faraz switched to solar irrigation, cutting costs by 60% while maintaining consistent water supply. The solar-powered system has proven to be both cost-effective and environmentally friendly.",
        image="https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800&h=600&fit=crop",
        author_name="Faraz Qureshi",
        created_at=datetime.now() - timedelta(days=30),
        farmer="Faraz Qureshi",
        location="Sukkur",
        summary="Faraz switched to solar irrigation, cutting costs by 60% while maintaining consistent water supply."
    ),
    SampleStory(
        id=6,
        title="Bushra's Organic Rice Brand Goes National",
        content="Her locally grown, chemical-free rice gained recognition in organic stores across Pakistan. Bushra's commitment to quality and sustainability has made her brand a household name.",
        image="https://images.unsplash.com/photo-1556767576-cfba5b17b7a7?w=800&h=600&fit=crop",
        author_name="Bushra Sheikh",
        created_at=datetime.now() - timedelta(days=35),
        farmer="Bushra Sheikh",
        location="Thatta",
        summary="Her locally grown, chemical-free rice gained recognition in organic stores across Pakistan."
    ),
    SampleStory(
        id=7,
        title="From Debt to Profit: The Power of Crop Rotation",
        content="Imran adopted crop rotation techniques, improving soil fertility and achieving record profits. His strategic approach to farming has transformed his financial situation.",
        image="https://images.unsplash.com/photo-1520024146166-5f12f69bbf1b?w=800&h=600&fit=crop",
        author_name="Imran Abbas",
        created_at=datetime.now() - timedelta(days=40),
        farmer="Imran Abbas",
        location="Mirpurkhas",
        summary="Imran adopted crop rotation techniques, improving soil fertility and achieving record profits."
    ),
    SampleStory(
        id=8,
        title="Urban Hydroponics Success Story",
        content="Asma set up a rooftop hydroponics farm, providing fresh greens to over 100 families monthly. Her innovative approach to urban farming has inspired many city dwellers.",
        image="https://images.unsplash.com/photo-1599423300746-b62533397364?w=800&h=600&fit=crop",
        author_name="Asma Noor",
        created_at=datetime.now() - timedelta(days=45),
        farmer="Asma Noor",
        location="Karachi Rural",
        summary="Asma set up a rooftop hydroponics farm, providing fresh greens to over 100 families monthly."
    ),
]

# Consultant Sample Data
CONSULTANT_SAMPLE_DATA = [
    SampleConsultant(
        id=1,
        name="Dr. Imran Qureshi",
        expertise="Crop Disease Management",
        experience="10 years",
        contact="imran.qureshi@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/men/32.jpg",
        bio="Expert in identifying and managing crop diseases with over 10 years of experience helping farmers protect their yields.",
        skills="Disease diagnosis, Treatment planning, Preventive measures, Integrated pest management",
        categories=["Crop Disease Management", "Pest Control"],
        approved=True,
        user=SampleUser("Dr. Imran Qureshi")
    ),
    SampleConsultant(
        id=2,
        name="Engr. Fatima Shah",
        expertise="Smart Irrigation & Precision Agriculture",
        experience="8 years",
        contact="fatima.shah@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/women/44.jpg",
        bio="Specialist in modern irrigation systems and precision agriculture technologies for optimal resource management.",
        skills="Drip irrigation, Sensor-based systems, Water management, Automation",
        categories=["Irrigation", "Technology"],
        approved=True,
        user=SampleUser("Engr. Fatima Shah")
    ),
    SampleConsultant(
        id=3,
        name="Dr. Rashid Memon",
        expertise="Soil Fertility & Crop Nutrition",
        experience="12 years",
        contact="rashid.memon@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/men/54.jpg",
        bio="Leading expert in soil science and crop nutrition with extensive research background in agricultural chemistry.",
        skills="Soil testing, Nutrient management, Fertilizer recommendations, Soil health improvement",
        categories=["Soil Management", "Crop Nutrition"],
        approved=True,
        user=SampleUser("Dr. Rashid Memon")
    ),
    SampleConsultant(
        id=4,
        name="Sara Tariq",
        expertise="Agribusiness & Export Consulting",
        experience="7 years",
        contact="sara.tariq@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/women/33.jpg",
        bio="Business consultant specializing in agricultural exports and market development for farming enterprises.",
        skills="Market analysis, Export procedures, Business planning, Value chain optimization",
        categories=["Agribusiness", "Export"],
        approved=True,
        user=SampleUser("Sara Tariq")
    ),
    SampleConsultant(
        id=5,
        name="Bilal Ahmed",
        expertise="Organic Farming & Sustainability",
        experience="9 years",
        contact="bilal.ahmed@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/men/23.jpg",
        bio="Dedicated to promoting sustainable and organic farming practices for environmental and economic benefits.",
        skills="Organic certification, Composting, Natural pest control, Sustainable practices",
        categories=["Organic Farming", "Sustainability"],
        approved=True,
        user=SampleUser("Bilal Ahmed")
    ),
    SampleConsultant(
        id=6,
        name="Dr. Nadia Khan",
        expertise="Pest & Disease Control Specialist",
        experience="11 years",
        contact="nadia.khan@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/women/47.jpg",
        bio="Comprehensive expertise in integrated pest and disease management for various crops and farming systems.",
        skills="IPM strategies, Biological control, Chemical safety, Monitoring techniques",
        categories=["Pest Control", "Disease Management"],
        approved=True,
        user=SampleUser("Dr. Nadia Khan")
    ),
    SampleConsultant(
        id=7,
        name="Hamza Ali",
        expertise="Agritech & Digital Farming Tools",
        experience="6 years",
        contact="hamza.ali@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/men/65.jpg",
        bio="Tech-savvy consultant helping farmers adopt digital tools and modern technology for improved productivity.",
        skills="Farm management software, IoT sensors, Data analytics, Automation systems",
        categories=["Technology", "Digital Farming"],
        approved=True,
        user=SampleUser("Hamza Ali")
    ),
    SampleConsultant(
        id=8,
        name="Dr. Ayesha Malik",
        expertise="Climate-Smart Agriculture",
        experience="9 years",
        contact="ayesha.malik@agrifarma.pk",
        photo="https://randomuser.me/api/portraits/women/50.jpg",
        bio="Expert in climate-resilient farming practices and adaptation strategies for changing weather patterns.",
        skills="Climate adaptation, Weather forecasting, Risk management, Resilient crop varieties",
        categories=["Climate Adaptation", "Sustainability"],
        approved=True,
        user=SampleUser("Dr. Ayesha Malik")
    ),
]
