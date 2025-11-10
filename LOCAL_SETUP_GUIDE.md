# ParkMaster - Local Development Setup Guide

Complete guide to set up and run the ParkMaster parking management application on your local machine.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Starting Services](#starting-services)
5. [Testing the Application](#testing-the-application)
6. [Background Jobs](#background-jobs)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, ensure you have the following installed on your system:

- **Python 3.8+** (with pip)
- **Redis Server** (for caching and Celery broker)
- **Git** (optional, for version control)

### Check if Python is installed:
```bash
python3 --version
# Should output: Python 3.x.x
```

### Check if pip is installed:
```bash
pip3 --version
# Should output: pip x.x.x
```

---

## Installation

### Step 1: Navigate to Project Directory
```bash
cd /path/to/app
# For this project, it's typically:
cd /app
```

### Step 2: Install Python Dependencies
```bash
pip3 install -r requirements.txt
```

This will install all required Python packages including:
- Flask and Flask extensions
- Celery for background jobs
- Redis for caching
- SQLAlchemy for database
- PyJWT for authentication
- And more...

---

## Configuration

### Step 3: Configure Google Chat Webhook (Optional but Recommended)

Edit `/app/application/config.py` and update the Google Chat webhook URL:

```python
# Google Chat Webhook Configuration
GOOGLE_CHAT_WEBHOOK_URL = "https://chat.googleapis.com/v1/spaces/YOUR_SPACE/messages?key=YOUR_KEY&token=YOUR_TOKEN"
```

**How to get your Google Chat Webhook URL:**
1. Go to Google Chat
2. Open the space where you want to receive notifications
3. Click on the space name → "Manage webhooks"
4. Create a new webhook
5. Copy the webhook URL and paste it in config.py

**Note:** If you don't configure this, email notifications will still work.

### Step 4: Configure Daily Reminder Settings (Optional)

In `/app/application/config.py`, you can adjust:

```python
# Daily Reminder Configuration
DAILY_REMINDER_HOUR = 18  # Hour (24-hour format, default: 6 PM)
DAILY_REMINDER_MINUTE = 0  # Minute

# Days of inactivity before sending reminder
INACTIVITY_DAYS_THRESHOLD = 2  # Default: 2 days
```

---

## Starting Services

You need to start **4 services** to run ParkMaster completely:

### Service 1: Redis Server (Required for caching and Celery)

**Option A: Start Redis in the background**
```bash
redis-server --daemonize yes
```

**Option B: Start Redis in a separate terminal**
```bash
redis-server
```

**Verify Redis is running:**
```bash
redis-cli ping
# Should output: PONG
```

---

### Service 2: Flask Application (Main Backend)

**Open a new terminal window and run:**

```bash
cd /app
python3 app.py
```

The Flask app will start on `http://localhost:5000`

You should see output like:
```
* Running on http://127.0.0.1:5000
* Debug mode: on
```

**Keep this terminal running.**

---

### Service 3: Celery Worker (For Background Jobs)

**Open a new terminal window and run:**

```bash
cd /app
celery -A app.celery worker --loglevel=info
```

You should see output showing Celery is connected and ready:
```
[tasks]
  . download_csv_report
  . monthly_report
  . daily_parking_reminder

[2024-xx-xx] [INFO/MainProcess] Connected to redis://localhost:6379/0
[2024-xx-xx] [INFO/MainProcess] celery@hostname ready.
```

**Keep this terminal running.**

---

### Service 4: Celery Beat (For Scheduled Jobs)

**Open a new terminal window and run:**

```bash
cd /app
celery -A app.celery beat --loglevel=info
```

You should see output showing scheduled tasks:
```
Scheduler: Starting...
LocalTime -> 2024-xx-xx xx:xx:xx
Configuration:
    . monthly_parking_report_task
    . daily_parking_reminder_task
```

**Keep this terminal running.**

---

### Service 5: SMTP Debug Server (For Email Testing - Optional)

For testing email notifications locally, you can use Python's built-in SMTP debug server:

**Open a new terminal window and run:**

```bash
cd /app
python3 smtp_debug_server.py
```

Or use Python's built-in module:
```bash
python3 -m smtpd -n -c DebuggingServer localhost:1025
```

This will show all emails in the terminal instead of sending them.

**Keep this terminal running if you want to see email output.**

---

## Testing the Application

### Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

### Default Login Credentials

**Admin Account:**
- Email: `user0@admin.com`
- Password: `12345`

**User Account:**
- Email: `user1@user.com`
- Password: `12345`

### Testing JWT Authentication

1. **Login**: Use the credentials above to login
2. **Navigate**: Try accessing dashboard, reservations, etc.
3. **Logout**: Click logout button
4. **Test Protection**: Try accessing dashboard by typing URL directly - you should be redirected to login

### Testing Background Jobs

#### Test CSV Export (User Triggered Job)
1. Login as a user
2. Make some reservations
3. Go to "My Reservations" or "Summary" page
4. Click "Export CSV" button
5. Check the Celery worker terminal - you should see job processing
6. You'll receive an email notification when complete
7. Download the CSV file

#### Test Daily Reminder (Scheduled Job)

**Option 1: Wait for scheduled time (6 PM by default)**

**Option 2: Trigger manually for testing**

In a Python shell:
```bash
cd /app
python3
```

```python
from app import app, celery
from application.tasks import daily_parking_reminder

# Run with app context
with app.app_context():
    result = daily_parking_reminder.delay()
    print(f"Task ID: {result.id}")
```

Check:
- Celery worker terminal for task execution
- SMTP debug server for email output
- Google Chat space for webhook message (if configured)

#### Test Monthly Report (Scheduled Job)

**Manually trigger for testing:**

```bash
cd /app
python3
```

```python
from app import app, celery
from application.tasks import monthly_report

# Run with app context
with app.app_context():
    result = monthly_report.delay()
    print(f"Task ID: {result.id}")
```

Check:
- Celery worker terminal for task execution
- SMTP debug server for email with HTML report
- Your inbox if using real SMTP

---

## Background Jobs Details

### 1. Daily Parking Reminder
- **Schedule**: Every day at 6:00 PM (configurable)
- **Purpose**: Reminds inactive users to book parking spots
- **Trigger**: Automatically by Celery Beat
- **Logic**: 
  - Identifies users who haven't made reservations in last X days
  - Sends list of available parking lots
  - Sends via Google Chat webhook + Email

### 2. Monthly Activity Report
- **Schedule**: First day of every month at 12:00 AM
- **Purpose**: Sends monthly parking activity summary to all users
- **Trigger**: Automatically by Celery Beat
- **Content**:
  - Total reservations made
  - Total amount spent
  - Most used parking lot
  - Detailed parking history
- **Format**: HTML email

### 3. CSV Export (User Triggered)
- **Trigger**: User clicks "Export CSV" button
- **Purpose**: Exports user's complete parking history
- **Process**:
  1. User triggers export
  2. Celery job runs in background
  3. CSV file is generated
  4. User receives email notification
  5. User can download from dashboard

---

## Caching

ParkMaster uses Redis caching to improve performance:

### Cached Endpoints:
- **Parking Lots List**: Cached for 2 minutes
- **Parking Spots**: Cached for 1 minute (per lot)
- **User List**: Cached for 5 minutes
- **Admin Summary**: Cached for 5 minutes

### Cache Invalidation:
Cache is automatically cleared when:
- Parking lot is created/updated/deleted
- Parking spot is reserved/released
- User is created/deleted

---

## Troubleshooting

### Issue: Redis connection error
**Error**: `redis.exceptions.ConnectionError: Error connecting to Redis`

**Solution**:
```bash
# Check if Redis is running
redis-cli ping

# If not running, start Redis
redis-server --daemonize yes

# Or check Redis status
ps aux | grep redis
```

---

### Issue: Celery worker not starting
**Error**: `ImportError: cannot import name 'celery'`

**Solution**:
```bash
# Make sure you're in the correct directory
cd /app

# Verify app.py exists
ls -la app.py

# Try starting with full path
celery -A app:celery worker --loglevel=info
```

---

### Issue: Database locked error
**Error**: `sqlite3.OperationalError: database is locked`

**Solution**:
```bash
# Stop all services
# Delete the lock file
rm /app/instance/parkmaster.sqlite3-journal

# Restart services
```

---

### Issue: Port 5000 already in use
**Error**: `Address already in use`

**Solution**:
```bash
# Find and kill process using port 5000
lsof -i :5000
kill -9 <PID>

# Or run Flask on different port
python3 app.py --port 5001
```

---

### Issue: Emails not being sent
**Problem**: Email notifications not working

**Solution**:
1. Make sure SMTP debug server is running:
   ```bash
   python3 -m smtpd -n -c DebuggingServer localhost:1025
   ```

2. Check `/app/application/mail.py` configuration:
   ```python
   SMTP_SERVER_HOST = "localhost"
   SMTP_SERVER_PORT = 1025
   ```

3. For production, configure real SMTP settings (Gmail, SendGrid, etc.)

---

### Issue: Google Chat webhook not working
**Problem**: Not receiving Google Chat notifications

**Solution**:
1. Verify webhook URL is correctly configured in `/app/application/config.py`
2. Test webhook manually:
   ```bash
   curl -X POST "YOUR_WEBHOOK_URL" \
     -H "Content-Type: application/json" \
     -d '{"text": "Test message"}'
   ```
3. Check Google Chat space permissions

---

### Issue: Scheduled jobs not running
**Problem**: Daily reminders or monthly reports not executing

**Solution**:
1. Make sure Celery Beat is running:
   ```bash
   celery -A app.celery beat --loglevel=info
   ```

2. Check schedule in terminal output

3. Verify timezone in `/app/celery_config.py`:
   ```python
   Timezone="Asia/kolkata"  # Change to your timezone
   ```

---

## Quick Start Summary

For a quick start, run these commands in **separate terminal windows**:

```bash
# Terminal 1: Redis
redis-server

# Terminal 2: Flask App
cd /app && python3 app.py

# Terminal 3: Celery Worker
cd /app && celery -A app.celery worker --loglevel=info

# Terminal 4: Celery Beat
cd /app && celery -A app.celery beat --loglevel=info

# Terminal 5 (Optional): SMTP Debug Server
cd /app && python3 -m smtpd -n -c DebuggingServer localhost:1025
```

Then open browser: `http://localhost:5000`

---

## Service Status Check

To check if all services are running:

```bash
# Check Redis
redis-cli ping

# Check Flask (should return HTML)
curl http://localhost:5000

# Check Celery Worker (look for process)
ps aux | grep "celery worker"

# Check Celery Beat (look for process)
ps aux | grep "celery beat"
```

---

## Stopping All Services

To stop all services:

```bash
# Stop Redis
redis-cli shutdown

# Stop Flask, Celery Worker, and Celery Beat
# Press Ctrl+C in each terminal window

# Or kill all at once
pkill -f "celery"
pkill -f "python3 app.py"
```

---

## Production Deployment Notes

For production deployment, you should:

1. **Use Supervisor or Systemd** to manage services
2. **Configure real SMTP** (Gmail, SendGrid, AWS SES)
3. **Use PostgreSQL/MySQL** instead of SQLite
4. **Set up proper environment variables**
5. **Use Gunicorn/uWSGI** instead of Flask development server
6. **Configure Redis with persistence**
7. **Set up monitoring** (Sentry, New Relic, etc.)
8. **Use HTTPS** with SSL certificates

---

## Need Help?

If you encounter any issues not covered here:

1. Check application logs
2. Check Celery worker logs
3. Check Redis logs
4. Check browser console for frontend errors

---

**Happy Parking! 🚗**
