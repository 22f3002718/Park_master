# ReservePark - Vehicle Parking Management System

A comprehensive, production-ready parking management application with JWT authentication, background jobs, caching, and real-time notifications.

---

## 🚀 Features

### 🔐 Secure Authentication (JWT)
- **JWT Token-based authentication** with 7-day expiration
- **Role-based access control** (Admin/User)
- **Protected routes** with Vue Router navigation guards
- **Auto-logout** on token expiry
- **Session protection** - prevents URL manipulation after logout
- **Token verification** endpoint for frontend validation

### 👤 User Management
- User registration with email validation
- Secure password hashing (bcrypt)
- Profile management with date of birth
- Admin can view and delete users
- Search functionality for users and parking lots

### 🅿️ Parking Management

#### Admin Features:
- Create/Edit/Delete parking lots
- Dynamic spot allocation (auto-creates spots)
- Real-time monitoring dashboard
- Summary statistics with charts
- Cannot delete lots with active reservations

#### User Features:
- Browse available parking lots
- Reserve parking spots (auto-assignment)
- Mark spots as occupied when parking
- Release spots when leaving
- Automatic cost calculation based on duration
- View reservation history

### 📊 Background Jobs (Celery + Redis)

#### 1. Daily Parking Reminders
- **Schedule**: Every day at 6:00 PM (configurable)
- **Purpose**: Remind inactive users to book parking
- **Logic**: 
  - Identifies users without reservations in last X days
  - Shows available parking lots
  - Sends via Google Chat webhook + Email
- **Configuration**: Adjustable time and inactivity threshold

#### 2. Monthly Activity Reports
- **Schedule**: 1st day of every month at 12:00 AM
- **Purpose**: Comprehensive parking summary
- **Includes**:
  - Total reservations made
  - Total amount spent
  - Most used parking lot
  - Detailed parking history with costs
- **Format**: Beautiful HTML email

#### 3. CSV Export (User Triggered)
- **Trigger**: On-demand by user
- **Async Processing**: Background job
- **Notification**: Email when ready
- **Contents**: Complete parking history with all details

### ⚡ Performance Optimization (Redis Caching)
- **Parking Lots**: Cached for 2 minutes
- **Parking Spots**: Cached for 1 minute (per lot)
- **User List**: Cached for 5 minutes
- **Admin Summary**: Cached for 5 minutes
- **Smart Invalidation**: Auto-clears on data changes

### 🔔 Notifications
- **Google Chat Webhook** integration for instant alerts
- **Email notifications** for all important events
- **Configurable** notification preferences

---

## 🛠️ Technology Stack

### Backend:
- **Flask 3.1** - Modern Python web framework
- **SQLAlchemy 2.0** - Advanced ORM
- **Flask-Security-Too** - Authentication & RBAC
- **PyJWT** - JSON Web Token implementation
- **Celery 5.5** - Distributed task queue
- **Redis** - Caching & message broker
- **Flask-Caching** - Performance optimization

### Frontend:
- **Vue.js 2** - Progressive JavaScript framework
- **Vue Router 3** - Client-side routing with guards
- **Bootstrap 5** - Responsive UI framework
- **Chart.js** - Data visualization

### Database:
- **SQLite** (Development)
- **PostgreSQL/MySQL** (Production ready)

---

## 📋 Prerequisites

Before running ParkMaster, ensure you have:

- **Python 3.8+** (with pip)
- **Redis Server** (for caching and Celery)
- **Git** (optional)

### Check Installations:
```bash
python3 --version  # Should show Python 3.8+
pip3 --version     # Should show pip version
redis-server --version  # Should show Redis version
```

---

## 🚀 Quick Start

### Option 1: Using the Management Script (Recommended)

```bash
# Navigate to project directory
cd /app

# Make the script executable (first time only)
chmod +x manage_services.sh

# Start all services
./manage_services.sh start

# Check status
./manage_services.sh status

# View logs
./manage_services.sh logs

# Stop all services
./manage_services.sh stop
```

**Access the application:** `http://localhost:5000`

### Option 2: Manual Service Management

See detailed instructions in [LOCAL_SETUP_GUIDE.md](LOCAL_SETUP_GUIDE.md)

---

## 🔑 Default Login Credentials

### Admin Account:
- **Email**: `user0@admin.com`
- **Password**: `12345`

### User Account:
- **Email**: `user1@user.com`
- **Password**: `12345`

---

## ⚙️ Configuration

### 1. Google Chat Webhook Setup

Edit `/app/application/config.py`:

```python
# Replace with your actual webhook URL
GOOGLE_CHAT_WEBHOOK_URL = "https://chat.googleapis.com/v1/spaces/YOUR_SPACE/messages?key=YOUR_KEY&token=YOUR_TOKEN"
```

**How to get webhook URL:**
1. Open Google Chat
2. Go to desired space → "Manage webhooks"
3. Create new webhook
4. Copy URL and paste in config

### 2. Daily Reminder Configuration

Adjust timing and threshold in `/app/application/config.py`:

```python
DAILY_REMINDER_HOUR = 18  # 6 PM (24-hour format)
DAILY_REMINDER_MINUTE = 0

INACTIVITY_DAYS_THRESHOLD = 2  # Days before reminder
```

### 3. SMTP Configuration (Production)

For production, edit `/app/application/mail.py`:

```python
SMTP_SERVER_HOST = "smtp.gmail.com"  # or your SMTP provider
SMTP_SERVER_PORT = 587
SENDER_ADDRESS = "your-email@gmail.com"
SENDER_PASSWORD = "your-app-password"  # Use app-specific password
```

---

## 🧪 Testing

### Test JWT Authentication:
1. Login with credentials
2. Navigate to dashboard
3. Logout
4. Try accessing dashboard via URL - should redirect to login

### Test Background Jobs:

#### Test Daily Reminder:
```python
# In Python shell
from app import app, celery
from application.tasks import daily_parking_reminder

with app.app_context():
    result = daily_parking_reminder.delay()
    print(f"Task ID: {result.id}")
```

#### Test Monthly Report:
```python
from app import app, celery
from application.tasks import monthly_report

with app.app_context():
    result = monthly_report.delay()
    print(f"Task ID: {result.id}")
```

#### Test CSV Export:
1. Login as user
2. Make some reservations
3. Click "Export CSV"
4. Check email for notification
5. Download CSV from dashboard

### Test Caching:
```python
# Check Redis cache
redis-cli

# View all keys
KEYS *

# Check specific cache
GET "flask_cache_parking_lots_all"

# Clear cache
FLUSHDB
```

---

## 📁 Project Structure

```
/app/
├── app.py                      # Main Flask application
├── celery_config.py            # Celery configuration
├── requirements.txt            # Python dependencies
│
├── application/
│   ├── config.py              # App configuration
│   ├── database.py            # Database initialization
│   ├── models.py              # SQLAlchemy models
│   ├── routes.py              # Flask routes
│   ├── resources.py           # REST API endpoints
│   ├── jwt_utils.py           # JWT authentication utilities
│   ├── tasks.py               # Celery background tasks
│   ├── mail.py                # Email utilities
│   ├── utils.py               # Helper functions
│   ├── cache_init.py          # Cache initialization
│   └── celery_init.py         # Celery initialization
│
├── static/
│   ├── auth.js                # JWT authentication utilities (frontend)
│   ├── script.js              # Main Vue app with route guards
│   └── components/            # Vue components
│       ├── login.js
│       ├── register.js
│       ├── navbar.js
│       ├── admin_dashboard.js
│       ├── user_dashboard.js
│       └── ...
│
├── templates/
│   ├── index.html             # Main HTML template
│   └── mail_details.html      # Monthly report email template
│
├── instance/
│   └── parkmaster.sqlite3     # SQLite database
│
├── manage_services.sh         # Service management script
├── LOCAL_SETUP_GUIDE.md       # Detailed setup guide
└── README.md                  # This file
```

---

## 🔄 Service Management

### Using the Management Script:

```bash
# Start all services
./manage_services.sh start

# Stop all services
./manage_services.sh stop

# Restart all services
./manage_services.sh restart

# Check status
./manage_services.sh status

# View recent logs
./manage_services.sh logs

# Individual service commands
./manage_services.sh start-redis
./manage_services.sh stop-redis
./manage_services.sh start-flask
./manage_services.sh stop-flask
./manage_services.sh start-celery
./manage_services.sh stop-celery
./manage_services.sh start-smtp
./manage_services.sh stop-smtp
```

### Manual Commands:

```bash
# Redis
redis-server --daemonize yes
redis-cli shutdown

# Flask
python3 app.py

# Celery Worker
celery -A app.celery worker --loglevel=info

# Celery Beat
celery -A app.celery beat --loglevel=info

# SMTP Debug Server
python3 -m smtpd -n -c DebuggingServer localhost:1025
```

---

## 🐛 Troubleshooting

### Issue: Services not starting
```bash
# Check if ports are in use
lsof -i :5000  # Flask
lsof -i :6379  # Redis
lsof -i :1025  # SMTP

# Kill processes if needed
kill -9 <PID>
```

### Issue: Redis connection error
```bash
# Verify Redis is running
redis-cli ping  # Should return PONG

# Start Redis if not running
redis-server --daemonize yes
```

### Issue: Celery tasks not running
```bash
# Check Celery worker is running
ps aux | grep celery

# Check Celery logs
./manage_services.sh logs

# Restart Celery
./manage_services.sh stop-celery
./manage_services.sh start-celery
```

### Issue: JWT token expired
- Tokens expire after 7 days
- User will be auto-redirected to login
- Clear browser localStorage if needed

### Issue: Google Chat webhook not working
- Verify webhook URL in config.py
- Test webhook manually with curl
- Check Google Chat space permissions

For more troubleshooting tips, see [LOCAL_SETUP_GUIDE.md](LOCAL_SETUP_GUIDE.md)

---

## 📊 API Endpoints

### Authentication:
- `POST /api/login` - User login
- `POST /api/register` - User registration
- `GET /api/verify-token` - Verify JWT token
- `GET /api/home` - Get user profile (protected)

### Parking Lots:
- `GET /api/parking_lots` - Get all parking lots (cached)
- `POST /api/parking_lots` - Create parking lot (admin only)
- `PUT /api/parking_lots/<id>` - Update parking lot (admin only)
- `DELETE /api/parking_lots/<id>` - Delete parking lot (admin only)

### Parking Spots:
- `GET /api/parking_spots` - Get all parking spots (cached)
- `GET /api/parking_spots?lot_id=X` - Get spots by lot (cached)

### Reservations:
- `GET /api/reservations` - Get user's reservations
- `POST /api/reservations` - Create reservation
- `PUT /api/reservations/<id>` - Update reservation (occupy/complete)

### Admin:
- `GET /api/users/get` - Get all users (admin only, cached)
- `DELETE /api/users/delete/<id>` - Delete user (admin only)
- `GET /api/parking/summary` - Parking summary (admin only, cached)

### Background Jobs:
- `GET /api/export?user_id=X` - Trigger CSV export
- `GET /api/csv_result/<task_id>` - Download CSV result

### Search:
- `GET /api/search?query=X` - Search users and parking lots

---

## 🔒 Security Features

- **JWT Authentication** with secure secret key
- **Password Hashing** using bcrypt
- **Role-Based Access Control** (RBAC)
- **Route Protection** with decorators
- **Token Expiration** (7 days)
- **CSRF Protection** configured
- **SQL Injection Prevention** via SQLAlchemy ORM
- **Session Management** with localStorage

---

## 🚀 Production Deployment

For production deployment:

1. **Use Environment Variables**:
   ```python
   import os
   SECRET_KEY = os.environ.get('SECRET_KEY')
   ```

2. **Use Production Database**:
   ```python
   SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
   ```

3. **Use Production WSGI Server**:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

4. **Configure Redis with Persistence**:
   ```bash
   redis-server --appendonly yes
   ```

5. **Use Supervisor** for process management:
   ```bash
   cp supervisor_parkmaster.conf /etc/supervisor/conf.d/
   supervisorctl reread
   supervisorctl update
   ```

6. **Set up HTTPS** with SSL certificates

7. **Configure Monitoring** (Sentry, New Relic, etc.)

---

## 📝 Development Notes

### Adding New Features:
1. Update models in `application/models.py`
2. Add API endpoints in `application/resources.py` or `application/routes.py`
3. Create Vue components in `static/components/`
4. Add routes in `static/script.js`
5. Update cache invalidation logic if needed

### Database Migrations:
```bash
# Make changes to models.py

# Create tables (development)
python3
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
```

### Testing Celery Tasks:
```python
# Test synchronously (immediate execution)
from application.tasks import daily_parking_reminder
result = daily_parking_reminder()

# Test asynchronously (via Celery)
result = daily_parking_reminder.delay()
print(result.get())
```

---

## 📚 Additional Resources

- [LOCAL_SETUP_GUIDE.md](LOCAL_SETUP_GUIDE.md) - Detailed setup instructions
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Celery Documentation](https://docs.celeryproject.org/)
- [Vue.js Documentation](https://v2.vuejs.org/)
- [Redis Documentation](https://redis.io/documentation)

---

## 🤝 Contributing

This is a coursework project for IITM. Contributions and improvements are welcome!

---

## 📄 License

This project is created for educational purposes as part of IITM coursework.

---

## 👨‍💻 Author

Developed as part of IITM Vehicle Parking Management System coursework.

---

## 🎉 Acknowledgments

- IITM for project requirements
- Flask and Vue.js communities
- Celery for background job processing
- Redis for caching and message broker

---

**Happy Parking! 🚗**

For detailed setup instructions, see [LOCAL_SETUP_GUIDE.md](LOCAL_SETUP_GUIDE.md)
