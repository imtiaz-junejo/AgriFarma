# AgriFarma - Agricultural Marketplace & Knowledge Platform

AgriFarma is a comprehensive web application for agricultural communities in Sindh, Pakistan. It provides a marketplace for agricultural products, a knowledge-sharing forum, blog platform, and consultant network.

## Features

### 🛒 Marketplace
- Product listing and purchasing
- Cart and checkout system
- Seller dashboard
- Product categories and search

### 💬 Forum
- Discussion threads and replies
- Category-based organization
- Search functionality
- User engagement features

### 📝 Blog/Knowledge Base
- Article creation and publishing
- Admin approval workflow
- File attachments support
- Comment system

### 👥 Consultant Network
- Consultant registration and profiles
- Admin approval system
- Contact messaging
- Expertise categorization

### 👨‍💼 Admin Panel
- User management
- Content moderation
- Analytics and reporting
- Sales tracking

## Technology Stack

- **Backend**: Python Flask
- **Database**: SQLite (default), MySQL support
- **Frontend**: Bootstrap 5, Jinja2 templates
- **Authentication**: Flask-Login, Werkzeug security
- **File Uploads**: Secure file handling with type validation
- **Charts**: Chart.js for analytics

## Installation

### Prerequisites
- Python 3.10+
- pip package manager

### Setup
1. Clone the repository:
```bash
git clone <repository-url>
cd agrifarma
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variables (optional):
```bash
export SECRET_KEY='your-secret-key'
export FLASK_ENV='development'
export DATABASE_URL='sqlite:///database/agrifarma.db'
```

5. Initialize database and import sample data:
```bash
python scripts/import_data.py
```

6. (Optional) Seed sample data for Forum, Blog, Stories, and Consultants:
```bash
python scripts/seed_sample_data.py
```

**Default Admin Credentials:**
- Email: `admin@agrifarma.com`
- Password: `admin123`

**Note:** 
- All imported users from CSV have default password: `password123`. Please change passwords after first login!
- Sample data seed script creates 7-8 entries each for Forum, Blog, Stories, and Consultants with default password: `sample123`

## Running the Application

### Development
```bash
python app.py
```
Or:
```bash
export FLASK_APP=app.py
export FLASK_ENV=development
flask run
```

The application will be available at `http://localhost:5000`

### Production
For production deployment, consider using:
- **PythonAnywhere**: Simple Python hosting
- **Render**: Cloud application hosting
- **Heroku**: Cloud platform
- **AWS/GCP/Azure**: Cloud infrastructure

## Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key for sessions
- `DATABASE_URL`: Database connection string
- `FLASK_ENV`: Environment (development/production)
- `MAIL_SERVER`: SMTP server for email (optional)
- `MAIL_USERNAME`: SMTP username (optional)
- `MAIL_PASSWORD`: SMTP password (optional)

### Database
The application supports both SQLite (default) and MySQL:

**SQLite (default):**
```python
DATABASE_URL='sqlite:///database/agrifarma.db'
```

**MySQL:**
```python
DATABASE_URL='mysql://user:password@localhost/agrifarma'
```

## Sample Data

The application includes sample data for testing. You can populate the database with sample content using:

### Seed Sample Data Script
Run the seed script to add 7-8 sample entries for each section:
```bash
python scripts/seed_sample_data.py
```

This will create:
- **8 Forum Posts**: Discussion threads with categories, authors, and reply counts
- **8 Blog Posts**: Published articles with cover images and categories
- **8 Success Stories**: Farmer success stories with images and locations
- **8 Consultant Profiles**: Approved consultant profiles with expertise areas

All sample users have default password: `sample123`

### CSV Import
The application includes sample data for testing:
- Users (admin, farmers, consultants)
- Products (agricultural goods)
- Blog posts (knowledge articles)

Import sample data using:
```bash
python scripts/import_data.py
```

## File Structure

```
agrifarma/
├── app.py                 # Main application
├── config.py             # Configuration settings
├── db.py                 # Database initialization
├── requirements.txt      # Python dependencies
├── scripts/
│   └── import_data.py    # Data import utility
├── data/                 # Sample data files
│   ├── products.csv
│   ├── users.csv
│   └── blog_data.json
├── models/               # Database models
│   ├── __init__.py
│   ├── user.py
│   ├── post.py
│   ├── product.py
│   ├── consultant.py
│   └── story.py
├── routes/               # Route handlers
│   ├── __init__.py
│   ├── auth_routes.py
│   ├── forum_routes.py
│   ├── blog_routes.py
│   ├── ecommerce_routes.py
│   ├── consultant_routes.py
│   └── admin_routes.py
├── templates/            # Jinja2 templates
│   ├── base.html
│   ├── home.html
│   ├── auth/
│   ├── forum/
│   ├── blog/
│   ├── ecommerce/
│   ├── consultant/
│   └── admin/
├── static/               # Static assets
│   ├── css/
│   ├── js/
│   └── uploads/
├── tests/                # Unit tests
│   ├── test_auth.py
│   ├── test_shop.py
│   └── test_forum.py
└── database/             # Database files
    └── agrifarma.db
```

## Testing

Run unit tests:
```bash
pytest
```

Or run specific test files:
```bash
pytest tests/test_auth.py
pytest tests/test_shop.py
pytest tests/test_forum.py
```

## Security Features

- Password hashing with Werkzeug
- CSRF protection on forms
- Secure file upload validation
- Input sanitization
- Session management
- Admin role-based access control

## Key Features & Usage

### User Registration & Authentication
- Users can register with email, name, location, profession, and expertise level
- Profile picture upload supported (jpg, png, gif, webp)
- Password hashing with Werkzeug security
- Role-based access: `user`, `admin`, `consultant`

### Marketplace Features
- **Product Listing:** Users and admins can create products with multiple images
- **Shopping Cart:** Session-based cart system
- **Checkout:** Order creation with mock payment (status: paid)
- **Inventory Management:** Automatic quantity updates, low stock alerts (≤5 items)
- **Product Search:** Search by title, description, category
- **Pagination:** Products paginated (12 per page)

### Forum Features
- **Threads:** Create discussion threads with categories and subcategories
- **Replies:** Reply to threads (login required)
- **Search:** Search threads by title and content
- **Pagination:** Threads paginated (20 per page)
- **Categories:** Filter threads by category

### Blog/Knowledge Base
- **Create Posts:** Users can create blog posts with file attachments
- **Admin Approval:** Posts require admin approval before publishing
- **File Attachments:** Support for images, PDFs, DOCX, PPTX
- **Comments:** Users can comment on published posts
- **Categories:** Organize posts by category
- **Trending:** Sidebar shows trending/recent posts

### Consultant Network
- **Apply:** Users can apply to become consultants
- **Admin Approval:** Consultants require admin approval
- **Profile:** Approved consultants have public profiles
- **Contact Form:** Users can contact consultants via message form
- **Categories:** Consultants can specify expertise categories

### Admin Panel
- **Dashboard:** 
  - Statistics (users, posts, products, consultants, blogs)
  - Sales analytics chart (last 30 days) using Chart.js
  - Low inventory alerts
  - Quick actions
- **User Management:** View, edit, delete users, change roles
- **Product Management:** View all products, manage inventory
- **Blog Management:** Approve/reject/publish blog posts
- **Consultant Management:** Approve/reject consultant applications
- **Order Management:** View orders, update status (pending/paid/shipped/cancelled)
- **Sales Reports:** Export CSV reports with date range filter

## API Endpoints

### AJAX Endpoints (JSON)
- `/shop/api/search?q=query` - Product search (returns JSON)
- `/forum/api/search?q=query` - Forum search (returns JSON)
- `/blog/api/search?q=query` - Blog search (returns JSON)

### Admin Endpoints
- `/admin/` - Admin dashboard
- `/admin/manage_users` - User management (view, edit, delete, change role)
- `/admin/consultants` - Consultant management (approve/reject)
- `/admin/blogs` - Blog management (approve/reject/delete)
- `/admin/orders` - Order management (view, update status)
- `/admin/reports/sales?from=YYYY-MM-DD&to=YYYY-MM-DD` - Sales report CSV export

## Deployment Notes

### Default Admin Account
After running `python app.py` for the first time, an admin account is automatically created:
- **Email:** `admin@agrifarma.com`
- **Password:** `admin123`

**⚠️ IMPORTANT:** Change the admin password immediately after first login in production!

### PythonAnywhere
1. Upload code to PythonAnywhere via Git or file upload
2. Set up virtual environment:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 agrifarma
   pip install -r requirements.txt
   ```
3. Create WSGI file (`/var/www/yourusername_pythonanywhere_com_wsgi.py`):
   ```python
   import sys
   path = '/home/yourusername/agrifarma'
   if path not in sys.path:
       sys.path.append(path)
   
   from app import app as application
   ```
4. Set environment variables in Web tab:
   - `SECRET_KEY`: Your secret key
   - `FLASK_ENV`: production
   - `DATABASE_URL`: sqlite:///database/agrifarma.db
5. Run import script: `python3.10 scripts/import_data.py`
6. Reload web app

### Render
1. Create new Web Service on Render
2. Connect your Git repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn app:app`
5. Add environment variables:
   - `SECRET_KEY`: Your secret key
   - `FLASK_ENV`: production
   - `DATABASE_URL`: (Render provides PostgreSQL, or use SQLite)
6. Deploy

### Heroku
1. Create Heroku app: `heroku create agrifarma-app`
2. Set environment variables:
   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set FLASK_ENV=production
   ```
3. Deploy: `git push heroku main`
4. Run migrations: `heroku run python scripts/import_data.py`

### Local Production with Gunicorn
```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
export FLASK_ENV=production
export SECRET_KEY=your-secret-key-here
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

### Using MySQL (Production)
1. Install MySQL server
2. Create database: `CREATE DATABASE agrifarma;`
3. Update `config.py` or set environment variable:
   ```bash
   export DATABASE_URL='mysql://user:password@localhost/agrifarma'
   ```
4. Install MySQL driver: `pip install pymysql`
5. Update requirements.txt to include `pymysql==1.1.0`

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## License

This project is licensed under the MIT License.

## Support

For support or questions, please contact the development team.

## File Upload Security

- **Allowed Types:** Images (jpg, jpeg, png, gif, webp), PDFs, DOCX, PPTX
- **Max Size:** 5MB per file
- **Storage:** Files stored in `static/uploads/` with secure filenames (UUID)
- **Validation:** Server-side validation using `werkzeug.utils.secure_filename`
- **Paths:**
  - Avatars: `static/uploads/avatars/`
  - Products: `static/uploads/products/`
  - Blog: `static/uploads/blog/`

## Email Functionality (Stub)

Currently, email functionality is stubbed (prints to console). To enable real email:
1. Install Flask-Mail: `pip install Flask-Mail`
2. Set environment variables:
   ```bash
   export MAIL_SERVER=smtp.gmail.com
   export MAIL_PORT=587
   export MAIL_USE_TLS=True
   export MAIL_USERNAME=your-email@gmail.com
   export MAIL_PASSWORD=your-app-password
   ```
3. Update `config.py` to use Flask-Mail
4. Implement email sending in contact/consultant message routes

## Payment Integration (Stub)

Payment is currently mocked (orders marked as 'paid' automatically). To integrate real payments:

### Stripe Integration
1. Install: `pip install stripe`
2. Add Stripe keys to environment variables
3. Update checkout route to create Stripe payment intent
4. Handle webhooks for payment confirmation

### PayPal Integration
1. Install: `pip install paypalrestsdk`
2. Add PayPal credentials to environment variables
3. Update checkout route to create PayPal payment
4. Handle payment callbacks

## Acceptance Criteria Verification

✅ **User Registration/Login:** Registration with profile pictures, login with Flask-Login
✅ **Forum:** Create threads, post replies, search functionality, pagination
✅ **Blog:** Create posts with attachments, admin approval workflow, comments
✅ **Consultant:** Registration, admin approval, profile listing, contact forms
✅ **Marketplace:** Product CRUD, cart system, order flow, inventory management
✅ **Admin Panel:** User/product/blog/consultant management, sales analytics (Chart.js), low inventory alerts, CSV reports
✅ **CSV Import:** Functional import script with proper password hashing
✅ **Unit Tests:** Tests for auth, shop, forum (pytest)
✅ **UI/UX:** Responsive Bootstrap 5 UI, modern design
✅ **Security:** File upload validation, CSRF protection, password hashing, input sanitization
✅ **File Uploads:** Secure file handling with type validation and size limits
✅ **Database:** SQLAlchemy models, migrations support, SQLite/MySQL compatibility

## Troubleshooting

### Database Issues
- If database doesn't exist, run: `python scripts/import_data.py`
- To reset database: Delete `database/agrifarma.db` and run import script again

### File Upload Issues
- Ensure `static/uploads/` directories exist and have write permissions
- Check file size (max 5MB)
- Verify file extension is allowed

### Admin Access Issues
- Default admin: `admin@agrifarma.com` / `admin123`
- If admin doesn't exist, run `python app.py` once to create it
- Check user role in database: `role='admin'`

### Import Data Issues
- Ensure CSV files are in `data/` directory
- Check CSV format matches expected schema
- Verify user emails are unique
- Check that seller_id in products.csv matches user IDs

## Support & Contribution

For issues, questions, or contributions:
1. Check existing issues on GitHub
2. Create a new issue with detailed description
3. Follow contribution guidelines
4. Submit pull requests for fixes/features
