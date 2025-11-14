# 🚀 Financial Dashboard - Setup Guide

## Table of Contents
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Environment Configuration](#environment-configuration)
- [Database Setup](#database-setup)
- [Running the Application](#running-the-application)
- [Docker Deployment](#docker-deployment)
- [Plaid Integration Setup](#plaid-integration-setup)
- [Email Configuration](#email-configuration)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## Prerequisites

- Python 3.10+
- PostgreSQL 13+ (or SQLite for development)
- Redis (optional, for caching)
- Node.js 16+ (for frontend build, if needed)

## Quick Start

### 1. Clone and Navigate
```bash
cd /home/user/Finance
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
cp .env.example .env
# Edit .env with your settings
```

### 5. Initialize Database
```bash
cd backend
python run.py
# This will create tables automatically
```

### 6. Create First User
```bash
# Use the API or Python shell
python
>>> from app import create_app, db
>>> from app.services.auth_service import AuthService
>>> app = create_app()
>>> with app.app_context():
...     user, error = AuthService.register_user('admin@example.com', 'admin', 'Admin123!')
...     print(f"User created: {user.email}")
```

### 7. Run Application
```bash
python run.py
```

Visit: `http://localhost:5000`

## Environment Configuration

### Required Settings

Edit `.env`:

```bash
# Flask
SECRET_KEY=your-super-secret-key-change-this
FLASK_ENV=development
DEBUG=True

# Database
DATABASE_URL=sqlite:///finance.db
# For PostgreSQL: postgresql://user:password@localhost:5432/finance

# JWT
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_EXPIRES=3600
JWT_REFRESH_TOKEN_EXPIRES=2592000
```

### Optional Settings

#### Email Notifications
```bash
MAIL_ENABLED=True
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password  # Use Gmail App Password
MAIL_DEFAULT_SENDER=your-email@gmail.com
```

**Gmail Setup:**
1. Go to Google Account settings
2. Enable 2-Factor Authentication
3. Generate App Password
4. Use App Password in `.env`

#### Plaid Integration
```bash
PLAID_ENABLED=True
PLAID_CLIENT_ID=your-plaid-client-id
PLAID_SECRET=your-plaid-secret-sandbox
PLAID_ENV=sandbox  # sandbox, development, or production
```

**Plaid Setup:**
1. Sign up at https://dashboard.plaid.com
2. Get Sandbox credentials (free)
3. Add credentials to `.env`

#### Redis (Optional)
```bash
REDIS_ENABLED=True
REDIS_URL=redis://localhost:6379/0
```

## Database Setup

### SQLite (Development)
No setup needed - auto-created on first run

### PostgreSQL (Production)

```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Create database
sudo -u postgres psql
CREATE DATABASE finance_db;
CREATE USER finance_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE finance_db TO finance_user;
\q

# Update .env
DATABASE_URL=postgresql://finance_user:your_password@localhost:5432/finance_db
```

### Migrations

```bash
# Initialize migrations (first time only)
flask db init

# Create migration
flask db migrate -m "Initial migration"

# Apply migration
flask db upgrade
```

## Running the Application

### Development Mode
```bash
cd backend
python run.py
```

### Production Mode with Gunicorn
```bash
gunicorn -w 4 -b 0.0.0.0:5000 backend.run:app
```

### Background Workers (for scheduled tasks)
```bash
# TODO: Add Celery/Redis queue for email notifications
# For now, email notifications must be triggered manually via API
```

## Docker Deployment

### Build and Run
```bash
# Build image
docker-compose build

# Start services
docker-compose up -d

# View logs
docker-compose logs -f web

# Stop services
docker-compose down
```

### Access Application
- Web: http://localhost:5000
- Database: localhost:5432
- Redis: localhost:6379

## Plaid Integration Setup

### 1. Create Plaid Account
- Go to https://dashboard.plaid.com/signup
- Create account (free for Sandbox)

### 2. Get Credentials
- Navigate to Team Settings > Keys
- Copy `client_id` and `sandbox secret`

### 3. Configure
```bash
PLAID_ENABLED=True
PLAID_CLIENT_ID=your_client_id_here
PLAID_SECRET=your_sandbox_secret_here
PLAID_ENV=sandbox
```

### 4. Test Integration
```bash
# Create link token
curl -X POST http://localhost:5000/api/v1/plaid/create-link-token \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json"
```

### 5. Plaid Link Flow
1. Frontend calls `/api/v1/plaid/create-link-token`
2. Initialize Plaid Link with token
3. User connects bank account
4. Frontend receives `public_token`
5. Exchange token: `POST /api/v1/plaid/exchange-token`
6. Sync accounts: `POST /api/v1/plaid/items/{id}/sync`

## Email Configuration

### Gmail Setup

1. **Enable 2FA**
   - Go to Google Account
   - Security > 2-Step Verification
   - Turn on

2. **Generate App Password**
   - Security > App Passwords
   - Select app: Mail
   - Select device: Other (Custom name)
   - Generate
   - Copy 16-character password

3. **Configure**
```bash
MAIL_ENABLED=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-16-char-app-password
```

## Testing

### API Testing

```bash
# Register user
curl -X POST http://localhost:5000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "Test123!"
  }'

# Login
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email_or_username": "testuser",
    "password": "Test123!"
  }'

# Get bills (with token)
curl http://localhost:5000/api/v1/bills \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Run Unit Tests
```bash
pytest backend/tests/
```

## Troubleshooting

### Database Connection Error
```
Solution: Check DATABASE_URL in .env
For SQLite: Ensure backend/ directory is writable
For PostgreSQL: Verify credentials and database exists
```

### Import Errors
```
Solution: Ensure you're in virtual environment
source venv/bin/activate
pip install -r requirements.txt
```

### Port Already in Use
```
Solution: Kill process on port 5000
sudo lsof -t -i:5000 | xargs kill -9
```

### Plaid 'Invalid Credentials'
```
Solution:
1. Check PLAID_CLIENT_ID and PLAID_SECRET
2. Ensure no extra spaces in .env
3. Verify sandbox vs development vs production
```

### Email Not Sending
```
Solution:
1. Check MAIL_ENABLED=True
2. Use Gmail App Password, not regular password
3. Check spam folder
4. View logs: logs/finance_app.log
```

## Next Steps

1. ✅ Register first user
2. ✅ Set up financial settings
3. ✅ Add bills and credit accounts
4. ✅ Connect bank via Plaid
5. ✅ Set up 2FA for security
6. ✅ Enable email notifications

## Support

- Documentation: See API_DOCS.md
- Issues: Create GitHub issue
- Roadmap: See FUTURE_ROADMAP.md

---
**Note:** This is a complete rewrite with modern architecture. All v6.3 features are included plus new features like auth, 2FA, Plaid, and more!
