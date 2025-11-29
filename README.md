# ReservePark - Vehicle Parking Management System

## Project Overview

ReservePark is a comprehensive vehicle parking management application built for IITM (Indian Institute of Technology Madras) coursework. The system allows administrators to manage multiple parking lots while enabling users to reserve, occupy, and release parking spots seamlessly.

### Key Features

#### Admin Features:
- **Parking Lot Management**: Create, edit, and delete parking lots
- **Dynamic Spot Allocation**: Automatically manage parking spots based on lot capacity
- **Real-time Monitoring**: View status of all parking spots (available/reserved/occupied)
- **User Management**: View and manage all registered users
- **Analytics Dashboard**: View summary charts and statistics
- **Validation**: Cannot delete lots with active reservations

#### User Features:
- **User Registration & Authentication**: Secure login system with role-based access
- **Smart Parking Reservation**: Reserve parking from available lots
- **Auto-spot Assignment**: First available spot automatically assigned
- **Status Management**: Mark spot as occupied when parking, released when leaving
- **Cost Tracking**: Automatic cost calculation based on hourly rates and duration
- **Parking History**: View complete parking history with timestamps
- **CSV Export**: Download parking history as CSV (async background job)
- **Summary Analytics**: View personal parking statistics and spending

#### Background Jobs (Celery):
- **Daily Reminders**: Evening reminders sent to users with active reservations
- **Monthly Reports**: Comprehensive monthly parking activity reports sent via email
- **CSV Generation**: Asynchronous export of user parking data

---

## Technology Stack

### Backend:
- **Flask** - Python web framework for API development
- **SQLAlchemy** - ORM for database operations
- **Flask-Security** - Authentication and role-based access control (RBAC)
- **Celery** - Distributed task queue for background jobs
- **Redis** - Message broker for Celery and caching
- **Flask-Caching** - Performance optimization
- **SQLite** - Database

### Frontend:
- **Vue.js 2** - Progressive JavaScript framework
- **Vue Router** - Client-side routing
- **Bootstrap 5** - CSS framework for responsive UI
- **Chart.js** - Data visualization (for summary charts)

### Additional Tools:
- **Supervisor** - Process management for Flask, Celery, and Redis
- **MailHog** - Local SMTP server for email testing

---

## Database Schema

### Models:

1. **User**
   - id (Primary Key)
   - email (Unique)
   - username (Unique)
   - password (Hashed)
   - dob, qualification
   - roles (Many-to-Many with Role)

2. **Role**
   - id (Primary Key)
   - name (admin/user)
   - description

3. **ParkingLot**
   - id (Primary Key)
   - prime_location_name
   - address
   - pin_code
   - price_per_hour
   - number_of_spots
   - created_at

4. **ParkingSpot**
   - id (Primary Key)
   - spot_number
   - parking_lot_id (Foreign Key)
   - status (available/reserved/occupied)

5. **Reservation**
   - id (Primary Key)
   - user_id (Foreign Key)
   - spot_id (Foreign Key)
   - parking_timestamp
   - leaving_timestamp
   - parking_cost
   - status (reserved/occupied/completed)
   - remarks

---

## Project Structure

```
/app/
├── app.py                      # Main Flask application entry point
├── requirements.txt            # Python dependencies
├── celery_config.py            # Celery configuration
├── instance/                   # Database files (SQLite)
│   └── reservepark.sqlite3
├── application/                # Application package
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database initialization
│   ├── models.py              # SQLAlchemy models
│   ├── resources.py           # RESTful API resources
│   ├── routes.py              # Flask routes
│   ├── tasks.py               # Celery background tasks
│   ├── mail.py                # Email functionality
│   ├── utils.py               # Utility functions
│   ├── cache_init.py          # Cache initialization
│   └── celery_init.py         # Celery initialization
├── static/                     # Static files
│   ├── components/            # Vue.js components
│   │   ├── home.js
│   │   ├── login.js
│   │   ├── register.js
│   │   ├── navbar.js
│   │   ├── footer.js
│   │   ├── admin_dashboard.js
│   │   ├── user_dashboard.js
│   │   └── ... (other components)
│   └── script.js              # Main Vue application
└── templates/                  # Jinja2 templates
    ├── index.html             # Main HTML template
    └── mail_details.html      # Email template
```

---

## Installation & Setup

### Prerequisites:
- Python 3.8+
- Redis server
- Node.js & npm (optional, for development)

### Step 1: Clone the Repository
```bash
cd /app
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Install and Start Redis
```bash
# On Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# On macOS
brew install redis
brew services start redis

# Verify Redis is running
redis-cli ping
# Should return: PONG
```

### Step 4: Database Initialization
The database is automatically created when you first run the application:
```bash
python app.py
```

This will:
- Create `reservepark.sqlite3` database
- Initialize all tables
- Create default admin user
- Create default regular user

**Default Credentials:**
- **Admin**: 
  - Email: `user0@admin.com`
  - Password: `12345`
- **User**: 
  - Email: `user1@user.com`
  - Password: `12345`

---

## Running the Application

### Method 1: Using Supervisor (Recommended for Production)

The application uses Supervisor to manage all services:

```bash
# Start all services
sudo supervisorctl start all

# Check status
sudo supervisorctl status

# Restart services
sudo supervisorctl restart all

# Stop all services
sudo supervisorctl stop all
```

### Method 2: Manual Startup (Development)

**Terminal 1 - Flask Backend:**
```bash
python app.py
```

**Terminal 2 - Celery Worker:**
```bash
celery -A app.celery worker --loglevel=info
```

**Terminal 3 - Celery Beat (Scheduler):**
```bash
celery -A app.celery beat --loglevel=info
```

**Terminal 4 - MailHog (Email Testing):**
```bash
mailhog
```

### Access the Application:
- **Frontend**: http://localhost:5000
- **MailHog UI** (View sent emails): http://localhost:8025

---

## API Endpoints

### Authentication:
- `POST /api/login` - User login
- `POST /api/register` - User registration
- `GET /api/home` - Get current user info

### Parking Lots (Admin):
- `GET /api/parking_lots/get` - Get all parking lots
- `POST /api/parking_lots/create` - Create new parking lot
- `PUT /api/parking_lots/update/<lot_id>` - Update parking lot
- `DELETE /api/parking_lots/delete/<lot_id>` - Delete parking lot

### Parking Spots:
- `GET /api/parking_spots/get?lot_id=<id>` - Get spots for a lot

### Reservations:
- `GET /api/reservations/get` - Get reservations (all for admin, own for user)
- `POST /api/reservations/create` - Create new reservation
- `PUT /api/reservations/update/<reservation_id>` - Update reservation status

### User Management (Admin):
- `GET /api/users/get` - Get all users
- `DELETE /api/users/delete/<user_id>` - Delete user

### Analytics:
- `GET /api/parking/summary` - Parking lot statistics (Admin)
- `GET /api/user/parking_summary` - User parking summary

### Background Jobs:
- `GET /api/export?user_id=<id>` - Trigger CSV export
- `GET /api/csv_result/<task_id>` - Download generated CSV

### Search:
- `GET /api/search?query=<text>` - Search users and parking lots

---

## Features in Detail

### 1. Smart Parking Reservation
When a user reserves a parking spot:
1. System automatically finds the first available spot in the selected lot
2. Spot status changes to "reserved"
3. Reservation record created with timestamp
4. User receives confirmation with spot number

### 2. Cost Calculation
Parking cost is calculated automatically:
- Formula: `duration (hours) × hourly_rate`
- Duration calculated from parking_timestamp to leaving_timestamp
- Cost updated when user marks reservation as "completed"

### 3. Spot Status Workflow
```
Available → Reserved (user reserves) → Occupied (user parks vehicle) → Available (user leaves)
```

### 4. Caching Strategy
- All parking lots list cached for 5 minutes
- User list cached for 5 minutes (admin)
- Summary data cached for 5 minutes
- Cache automatically expires and refreshes

### 5. Background Jobs

**Daily Reminder (6:00 PM):**
- Checks all users with active reservations (reserved/occupied)
- Sends email/Google Chat webhook notification
- Reminds users to release spots when leaving

**Monthly Report (1st day of month, 12:00 AM):**
- Generates comprehensive HTML report
- Includes: total reservations, spending, most used lot
- Detailed table of all parking activities
- Sent via email to all users

**CSV Export (User-triggered):**
- Asynchronous Celery task
- Generates CSV with complete parking history
- Includes: lot name, spot number, timestamps, cost
- Returns downloadable file

---

## Testing the Application

### 1. Admin Flow:
1. Login with admin credentials
2. Create a parking lot (e.g., "Central Plaza", 10 spots, ₹50/hour)
3. View dashboard - see all spots as "available"
4. Navigate to "Manage Users" - view registered users
5. Check "Summary" - view parking statistics

### 2. User Flow:
1. Register a new user account
2. Login with user credentials
3. View available parking lots
4. Click "Reserve" on a parking lot
5. System assigns first available spot
6. Click "Mark as Occupied" when parking vehicle
7. Click "Release Spot" when leaving
8. Cost is automatically calculated and displayed
9. View "My Reservations" to see history
10. Export CSV to download complete history

### 3. Testing Background Jobs:

**Test CSV Export:**
```bash
# Make a reservation as user, then
curl -H "authentication-token: <your_token>" "http://localhost:5000/api/export?user_id=2"
# Note the task ID returned, then:
curl -H "authentication-token: <your_token>" "http://localhost:5000/api/csv_result/<task_id>"
```

**Test Daily Reminder:**
```python
# In celery shell or Python
from application.tasks import daily_parking_reminder
daily_parking_reminder.delay()
# Check MailHog at http://localhost:8025
```

**Test Monthly Report:**
```python
from application.tasks import monthly_report
monthly_report.delay()
# Check MailHog at http://localhost:8025
```

---

## Configuration

### Application Config (`application/config.py`):
```python
SQLALCHEMY_DATABASE_URI = "sqlite:///reservepark.sqlite3"
SECRET_KEY = "this-is-secretkey"
SECURITY_PASSWORD_HASH = "bcrypt"
CACHE_TYPE = 'RedisCache'
CACHE_REDIS_HOST = 'localhost'
CACHE_REDIS_PORT = 6379
```

### Celery Config:
- Broker: Redis (redis://localhost:6379/0)
- Result Backend: Redis (redis://localhost:6379/1)
- Timezone: Asia/Kolkata

### Email Config (`application/mail.py`):
- SMTP Host: localhost
- SMTP Port: 1025 (MailHog)
- Sender: reservepark@donotreply.in

---

## Troubleshooting

### Issue: Redis Connection Error
```bash
# Check if Redis is running
redis-cli ping

# Start Redis
sudo systemctl start redis
```

### Issue: Database Not Found
```bash
# Delete old database and recreate
rm instance/reservepark.sqlite3
python app.py
```

### Issue: Port Already in Use
```bash
# Find and kill process using port 5000
lsof -ti:5000 | xargs kill -9

# Or change port in app.py:
app.run(port=5001)
```

### Issue: Celery Tasks Not Running
```bash
# Check Celery worker is running
sudo supervisorctl status celery_worker

# View Celery logs
tail -f /var/log/supervisor/celery_worker.log
```

---

## Project Highlights

**Complete RBAC Implementation**: Admin and User roles with proper access control  
**RESTful API Design**: Clean, well-structured API endpoints  
**Real-time Updates**: Dynamic UI updates without page refresh  
**Responsive Design**: Works on mobile, tablet, and desktop  
**Caching for Performance**: Redis caching for frequently accessed data  
**Background Job Processing**: Celery for async tasks  
**Email Notifications**: Automated reminders and reports  
**Data Export**: CSV generation for user records  
**Validation**: Both frontend (HTML5) and backend validation  
**Error Handling**: Comprehensive error messages and user feedback  
**Clean Code**: Well-documented, modular code structure  

---

## Future Enhancements

- Payment gateway integration for parking fees
- Mobile app (React Native/Flutter)
- Advanced analytics with more charts
- Real-time notifications using WebSockets
- Google Maps integration for lot locations
- QR code generation for parking spots
- Advance booking with date/time selection
- Automated alerts for parking expiry

---

## Credits

**Developed for**: Indian Institute of Technology Madras (IITM)  
**Course**: Modern Application Development  
**Framework**: Flask + Vue.js 2  
**Year**: 2025

---

## License

This project is developed for educational purposes as part of IITM coursework.

---

## Support

For issues or questions, please refer to the course forum or contact the teaching assistants.

---

**Happy Parking!**
