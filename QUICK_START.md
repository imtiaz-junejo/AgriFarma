# AgriFarma - Quick Start Guide

## ✅ All Issues Fixed!

All critical errors have been resolved:
- ✅ SQLAlchemy 2.x compatibility (no more deprecation warnings)
- ✅ Forum & Blog reply/comment 404 errors fixed
- ✅ Enum errors resolved (expertise_level now uses strings)
- ✅ File upload configuration fixed (STORIES_UPLOAD_FOLDER)
- ✅ Role-based access control properly enforced
- ✅ Database setup with initial data

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Fix Database (First Time Only)
```bash
python scripts/fix_database.py
```

### 3. Run the Application
```bash
python app.py
```

### 4. Access the Application
- **URL**: http://localhost:5000
- **Admin Login**: 
  - Email: `admin@agrifarma.com`
  - Password: `admin123`

---

## 🔑 Default Accounts

### Admin User
- **Email**: admin@agrifarma.com
- **Password**: admin123
- **Role**: Admin
- **Permissions**: Full access to all features

### Create Additional Users
- Register at `/auth/register`
- Select role: User, Farmer, or Consultant
- Consultants require admin approval

---

## 📋 Features

### ✅ Discussion Forum
- Create threads and replies
- Nested replies support
- Search functionality
- Admin moderation (lock/pin/delete)

### ✅ Knowledge Base / Blogs
- Create blog posts with categories
- File attachments (images, PDF, DOCX, PPTX)
- Comments on blog posts
- Tag filtering
- Admin moderation

### ✅ Consultancy Services
- Apply to become a consultant
- Admin approval workflow
- Consultant listing and search
- Contact consultant form

### ✅ E-Commerce / Marketplace
- Product CRUD (Admin/Farmer/User/Consultant can create)
- Shopping cart
- Checkout flow
- Order management (Admin)
- Product search and filters

### ✅ Admin Panel
- User management
- Consultant approval
- Blog approval
- Order management
- Sales reports

---

## 🛠️ Troubleshooting

### If you see enum errors:
```bash
python scripts/fix_database.py
```

### If you see 404 errors on replies/comments:
- The system automatically creates posts/blogs from sample data when needed
- Make sure you're logged in
- Check that the post/blog ID exists

### If file uploads fail:
- Check that upload directories exist in `static/uploads/`
- Verify file size is under 16MB
- Check file extension is allowed

---

## 📁 Project Structure

```
AgriFarma_starter/
├── app.py                 # Main Flask application
├── config.py              # Configuration (upload folders, etc.)
├── models/                 # Database models
├── routes/                 # Route blueprints
├── templates/              # Jinja2 templates
├── static/                 # CSS, JS, images
├── utils/                  # Helper utilities (RBAC, DB helpers)
├── scripts/                # Database scripts
└── database/               # SQLite database (created automatically)
```

---

## 🔒 Role Permissions

### Admin
- Full access to all features
- User management
- Approve consultants and blogs
- Manage orders
- View reports

### Farmer
- Create products
- Create forum threads and blogs
- Comment and reply
- View marketplace

### User
- Create forum threads and blogs
- Comment and reply
- View marketplace
- Add to cart and checkout

### Consultant
- All user permissions
- Register as consultant (requires approval)
- Manage consultant profile

---

## 📝 Notes

- Database is SQLite (stored in `database/agrifarma.db`)
- All file uploads are stored in `static/uploads/`
- Maximum file size: 16MB
- Image URLs support both local files and external URLs (http/https)

---

## 🐛 Known Issues & Solutions

### Issue: "expert is not among the defined enum values"
**Solution**: Run `python scripts/fix_database.py` to fix the database schema

### Issue: 404 when replying to forum posts
**Solution**: The system now automatically creates posts from sample data when needed. Make sure you're logged in.

### Issue: File upload fails
**Solution**: Check that `STORIES_UPLOAD_FOLDER` is set in config.py and the directory exists

---

## ✅ Verification

To verify everything is working:

1. **Login as admin**: `admin@agrifarma.com / admin123`
2. **Test forum**: Create a thread and reply to it
3. **Test blog**: Create a blog post and comment on it
4. **Test marketplace**: View products, add to cart, checkout
5. **Test admin panel**: Go to `/admin` and verify all features work

---

## 📞 Support

If you encounter any issues:
1. Check the terminal output for error messages
2. Review `FIXES_APPLIED.md` for detailed fix information
3. Run `python scripts/fix_database.py` to reset database schema
4. Check that all dependencies are installed: `pip install -r requirements.txt`





