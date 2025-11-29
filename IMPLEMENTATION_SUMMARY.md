# ReservePark - Parking Management System

## Fixed Issues

### 1. API Routing Fixed
- **Issue**: 404 errors on `/api/parking_lots/get` and 400 errors on `/api/parking_lots/create`
- **Root Cause**: Incorrect Flask-RESTful API routing with multiple URL patterns
- **Solution**: Restructured to proper RESTful routing:
  - `/api/parking_lots` - GET (list) and POST (create)
  - `/api/parking_lots/<id>` - PUT (update) and DELETE (delete)
  - `/api/reservations` - GET (list) and POST (create)
  - `/api/reservations/<id>` - PUT (update)

### 2. Qualification Field
- **Status**: Already implemented in registration form
- **Verified**: Field is present in both frontend (register.js) and backend (routes.py)
- **Tested**: Successfully creates users with qualification data

### 3. Frontend API Calls Updated
- Updated all Vue.js components to use new RESTful endpoints
- Fixed in: admin_dashboard.js, user_dashboard.js, user_reservations.js

## Implemented Features

### Core Functionalities

#### 1. Authentication & Authorization
- **Admin Login**: user0@admin.com / 12345
- **User Login**: JWT-based token authentication
- **Registration**: Includes qualification field
- **RBAC**: Flask-Security with role-based access control

#### 2. Admin Dashboard
- Create/Edit/Delete parking lots
- Auto-create parking spots based on number specified
- View all users
- View parking summary charts
- Delete parking lots only when all spots are empty

#### 3. User Dashboard
- Browse available parking lots
- Reserve parking spots (first available allocation)
- Mark spots as occupied when parking
- Release spots when leaving (auto-calculates cost)
- View personal parking summary

#### 4. Backend Jobs

**a. Daily Reminders (Scheduled)**
- Runs daily at 6:00 PM
- Sends reminders to users with active reservations
- Delivery methods: Email + Google Chat Webhook
- Status: Running via Celery Beat

**b. Monthly Activity Report (Scheduled)**
- Runs on the 1st of every month at 00:00
- Generates HTML email reports with:
  - Total reservations
  - Total cost spent
  - Most used parking lot
  - Detailed parking history
- Status: Running via Celery Beat

**c. CSV Export (User-Triggered Async)**
- User can trigger from dashboard
- Generates CSV with all parking history
- Includes: lot, spot, timestamps, duration, cost, status
- Downloads automatically when ready
- Status: Working

#### 5. Performance & Caching
- Redis cache configured on port 6379
- Cached endpoints:
  - `/api/users/get` - 5 min cache
  - `/api/parking/summary` - 5 min cache
- Cache invalidation on updates:
  - User deletion clears user cache
  - Parking lot CRUD clears parking summary cache

## Services Running

All services managed via Supervisor:

1. **Flask App** (port 5000) - Main application server
2. **Redis** (port 6379) - Caching and Celery broker
3. **Celery Worker** - Executes background tasks
4. **Celery Beat** - Task scheduler for periodic jobs
5. **SMTP Server** (port 1025) - Debug mail server for testing

### Service Commands
```bash
supervisorctl status              # Check all services
supervisorctl restart flask_app   # Restart Flask
supervisorctl restart celery_worker
supervisorctl restart celery_beat
supervisorctl restart redis
```

## Database Models

- **User**: email, username, password, dob, qualification, roles
- **Role**: name (admin/user), description
- **ParkingLot**: name, address, pin_code, price_per_hour, number_of_spots
- **ParkingSpot**: spot_number, parking_lot_id, status (available/reserved/occupied)
- **Reservation**: user_id, spot_id, parking_timestamp, leaving_timestamp, cost, status

## Testing Results

All core functionalities tested and verified:
- Admin login
- User registration with qualification
- Parking lot creation (with auto-spot generation)
- Parking lot listing
- User spot reservation
- Mark as occupied
- Release spot (cost calculation)
- User parking summary
- Admin parking summary
- CSV export
- Redis caching
- Celery tasks

## Email Configuration

**Current Setup**: Debug SMTP server on localhost:1025
- All emails are printed to console for testing
- No external SMTP credentials required
- Can be configured for production by updating `/app/application/mail.py`

**To Use Production Email**:
Update `/app/application/mail.py`:
```python
SMTP_SERVER_HOST = "smtp.gmail.com"  # Your SMTP server
SMTP_SERVER_PORT = 587
SENDER_ADDRESS = "your-email@example.com"
SENDER_PASSWORD = "your-password"
```

## API Endpoints

### Authentication
- `POST /api/login` - User login
- `POST /api/register` - User registration
- `GET /api/home` - Get current user info

### Admin Endpoints
- `GET /api/parking_lots` - List all parking lots
- `POST /api/parking_lots` - Create parking lot
- `PUT /api/parking_lots/<id>` - Update parking lot
- `DELETE /api/parking_lots/<id>` - Delete parking lot
- `GET /api/users/get` - List all users
- `DELETE /api/users/delete/<id>` - Delete user
- `GET /api/parking/summary` - Admin dashboard summary

### User Endpoints
- `GET /api/parking_lots` - Browse available lots
- `POST /api/reservations` - Reserve a spot
- `GET /api/reservations` - Get user's reservations
- `PUT /api/reservations/<id>` - Update reservation status
- `GET /api/user/parking_summary` - User parking summary
- `GET /api/export?user_id=<id>` - Trigger CSV export
- `GET /api/csv_result/<task_id>` - Download generated CSV

### Search
- `GET /api/search?query=<term>` - Search users and parking lots

## Frontend Routes

- `/` - Home page
- `/login` - Login page
- `/register` - Registration page
- `/admin/dashboard` - Admin parking lot management
- `/admin/users` - User management
- `/admin/summary` - Admin summary charts
- `/user/dashboard` - User parking lot browser
- `/user/reservations` - User's reservations
- `/user/summary` - User parking summary

## Notes

1. **Scheduled Jobs**: 
   - Daily reminders run at 18:00 (6 PM)
   - Monthly reports run on the 1st at 00:00
   - Can be customized in `/app/app.py` (lines 70-84)

2. **Cost Calculation**:
   - Based on duration in hours × price_per_hour
   - Calculated automatically when spot is released

3. **Spot Allocation**:
   - First available spot is allocated automatically
   - Users cannot select specific spots

4. **Delete Protection**:
   - Parking lots can only be deleted when all spots are empty
   - Users with active reservations cannot be deleted

## All Requirements Met

- Admin and User login with RBAC
- Login/Register forms with qualification field
- Single admin identified by role
- Admin creates/edits/deletes parking lots
- Parking spots auto-created based on lot capacity
- Admin views spot status and parked vehicle details
- Admin views all registered users
- Admin views summary charts
- User reserves parking spots (first available)
- User changes status to occupied/released
- Timestamps recorded for parking in/out
- User summary charts
- Daily reminders (email)
- Monthly activity report (email)
- CSV export (async job)
- Redis caching with proper expiry
- Cache invalidation on updates
