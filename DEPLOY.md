# AgriFarma Deployment Guide

## Prerequisites

- Python 3.10+
- pip package manager
- (Optional) Gunicorn or Waitress for production server

## Environment Variables

Set these environment variables before running in production:

```bash
export SECRET_KEY="your-secret-key-here-min-32-chars"
export DATABASE_URL="sqlite:///path/to/agrifarma.db"  # Optional, defaults to local
export SESSION_COOKIE_SECURE="True"  # Set to True when using HTTPS
export FLASK_ENV="production"  # Disables debug mode
```

### Generate SECRET_KEY

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

## Local Development Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create placeholder image:**
   ```bash
   python scripts/create_placeholder.py
   ```

3. **Initialize database:**
   ```bash
   python app.py
   ```
   This will:
   - Create all database tables
   - Create admin user (admin@agrifarma.com / admin123)
   - Seed marketplace products

4. **Run development server:**
   ```bash
   python app.py
   ```
   Or:
   ```bash
   flask run
   ```

5. **Access the application:**
   - URL: http://localhost:5000
   - Admin: admin@agrifarma.com / admin123

## Production Deployment

### Option 1: Using Gunicorn (Recommended for Linux/Mac)

1. **Install Gunicorn:**
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn:**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

3. **With environment variables:**
   ```bash
   export SECRET_KEY="your-secret-key"
   export FLASK_ENV="production"
   gunicorn -w 4 -b 0.0.0.0:8000 app:app
   ```

### Option 2: Using Waitress (Recommended for Windows)

1. **Install Waitress:**
   ```bash
   pip install waitress
   ```

2. **Run with Waitress:**
   ```bash
   waitress-serve --host=0.0.0.0 --port=8000 app:app
   ```

### Option 3: Using Flask Development Server (NOT for production)

Only use for testing:
```bash
export FLASK_ENV=production
python app.py
```

## Database Migration

If you need to update the database schema:

1. **Backup existing database:**
   ```bash
   cp database/agrifarma.db database/agrifarma.db.backup
   ```

2. **Run migration script:**
   ```bash
   python scripts/fix_database.py
   ```

3. **Or recreate database (⚠️ deletes all data):**
   ```bash
   rm database/agrifarma.db
   python app.py  # Will recreate tables
   ```

## Seeding Products

Products are automatically seeded on first run. To re-seed:

1. **Delete existing products** (if needed):
   ```sql
   DELETE FROM product;
   ```

2. **Restart the app** - seeder will run automatically

Or manually trigger:
```python
from app import app, seed_marketplace_data
with app.app_context():
    seed_marketplace_data()
```

## Testing

### Test Cart Functionality

Run the test script:
```bash
python scripts/test_cart.py
```

### Manual Testing Checklist

1. **Browse Products:**
   - Visit `/shop`
   - Verify all product images load (no 404s)
   - Missing images should show placeholder

2. **Add to Cart:**
   - Add products to cart
   - Verify no serialization errors in logs
   - Check `/cart` page loads correctly

3. **Checkout:**
   - Go to `/checkout`
   - Verify totals calculate correctly
   - Complete checkout (mock payment)
   - Verify order is created

4. **Admin Functions:**
   - Login as admin
   - Create/edit products
   - Verify images save correctly

## Troubleshooting

### Issue: "TypeError: Object of type Product is not JSON serializable"

**Solution:** Clear your session/cookies and try again. The cart utility now handles this automatically.

### Issue: Image 404 errors

**Solution:**
1. Run: `python scripts/create_placeholder.py`
2. Verify images exist in `static/images/marketplace/`
3. Check product images in DB are stored as filenames only

### Issue: Cart shows old prices

**Solution:** Cart now uses DB prices at checkout. Old session prices are only for display in cart.

### Issue: Products not seeding

**Solution:**
1. Check admin user exists
2. Check database permissions
3. Review logs for errors
4. Run seeder manually: `python -c "from app import app, seed_marketplace_data; app.app_context().push(); seed_marketplace_data()"`

## Security Checklist

- [ ] SECRET_KEY set in environment variable
- [ ] SESSION_COOKIE_SECURE=True (if using HTTPS)
- [ ] SESSION_COOKIE_HTTPONLY=True (default)
- [ ] SESSION_COOKIE_SAMESITE='Lax' (default)
- [ ] Debug mode disabled (FLASK_ENV=production)
- [ ] Using production WSGI server (Gunicorn/Waitress)
- [ ] Database file permissions restricted
- [ ] Upload directories have proper permissions

## Production Server Configuration

### Nginx Reverse Proxy (Example)

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/AgriFarma_starter/static;
    }
}
```

### Systemd Service (Example)

Create `/etc/systemd/system/agrifarma.service`:

```ini
[Unit]
Description=AgriFarma Flask Application
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/AgriFarma_starter
Environment="PATH=/path/to/venv/bin"
Environment="SECRET_KEY=your-secret-key"
Environment="FLASK_ENV=production"
ExecStart=/path/to/venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 app:app

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable agrifarma
sudo systemctl start agrifarma
```

## Monitoring

- Check application logs: `tail -f logs/app.log` (if configured)
- Monitor Gunicorn: `ps aux | grep gunicorn`
- Check database size: `ls -lh database/agrifarma.db`

## Backup

Regular backups recommended:

```bash
# Backup database
cp database/agrifarma.db database/backups/agrifarma_$(date +%Y%m%d).db

# Backup uploads
tar -czf backups/uploads_$(date +%Y%m%d).tar.gz static/uploads/
```

## Support

For issues, check:
- Application logs
- Database integrity: `sqlite3 database/agrifarma.db "PRAGMA integrity_check;"`
- Cart session format: Check `utils/cart.py` for expected format





