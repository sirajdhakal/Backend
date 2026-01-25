# WedNest Backend API

A comprehensive Django REST API for a wedding planning platform that connects couples with venues and vendors.

## Features

- **User Management**: Custom user model with client/vendor roles
- **Venue Management**: Complete venue listing, booking, and review system
- **Vendor Management**: Vendor profiles, services, availability, and reviews
- **Booking System**: Full booking lifecycle with payments and messaging
- **Authentication**: JWT-based authentication
- **Admin Panel**: Django admin interface for content management

## Tech Stack

- **Backend**: Django 5.2.8 + Django REST Framework
- **Database**: SQLite (configured for MySQL)
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Image Handling**: Pillow
- **CORS**: django-cors-headers

## Quick Start

### Prerequisites

- Python 3.8+
- pip
- MySQL (optional, SQLite used by default)

### Installation

1. **Clone and navigate to backend directory:**
   ```bash
   cd Backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server:**
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Authentication
- `POST /api/token/` - Obtain JWT token
- `POST /api/token/refresh/` - Refresh JWT token

### Accounts
- `POST /api/accounts/register/` - User registration
- `POST /api/accounts/login/` - User login
- `GET /api/accounts/profile/` - Get user profile
- `PUT /api/accounts/profile/` - Update user profile
- `POST /api/accounts/change-password/` - Change password

### Venues
- `GET /api/venues/` - List venues
- `POST /api/venues/` - Create venue (vendors only)
- `GET /api/venues/{id}/` - Venue details
- `PUT /api/venues/{id}/` - Update venue (owner only)
- `GET /api/venues/search/` - Search venues
- `GET /api/venues/featured/` - Featured venues
- `POST /api/venues/{id}/check-availability/` - Check availability

### Vendors
- `GET /api/vendors/` - List vendors
- `POST /api/vendors/` - Create vendor profile (vendors only)
- `GET /api/vendors/{id}/` - Vendor details
- `PUT /api/vendors/{id}/` - Update vendor (owner only)
- `GET /api/vendors/search/` - Search vendors
- `GET /api/vendors/featured/` - Featured vendors

### Bookings
- `GET /api/bookings/` - List user bookings
- `POST /api/bookings/` - Create booking
- `GET /api/bookings/{id}/` - Booking details
- `PUT /api/bookings/{id}/` - Update booking
- `POST /api/bookings/{id}/update-status/` - Update booking status
- `GET /api/bookings/stats/` - Booking statistics

## Database Configuration

### SQLite (Default)
The project is configured to use SQLite by default for easy setup.

### MySQL Setup
To use MySQL instead of SQLite:

1. **Install MySQL and create database:**
   ```sql
   CREATE DATABASE wednest_db;
   ```

2. **Update settings.py:**
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'wednest_db',
           'USER': 'your_username',
           'PASSWORD': 'your_password',
           'HOST': 'localhost',
           'PORT': '3306',
           'OPTIONS': {
               'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
           }
       }
   }
   ```

3. **Install MySQL client:**
   ```bash
   pip install mysqlclient
   ```

## User Types

### Client
- Can browse venues and vendors
- Can make bookings
- Can leave reviews
- Can send messages

### Vendor
- Can create/manage venue or vendor profiles
- Can manage availability
- Can respond to booking requests
- Can update booking status

## API Authentication

Include the JWT token in the Authorization header:
```
Authorization: Bearer <your_jwt_token>
```

## File Upload

The API supports image uploads for:
- User profile pictures
- Venue main images and additional images
- Vendor portfolio images

Files are stored in the `media/` directory.

## Admin Panel

Access the Django admin at `/admin/` with superuser credentials.

## Testing the API

### Register a new user:
```bash
curl -X POST http://localhost:8000/api/accounts/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "testpass123",
    "user_type": "client",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### Get JWT token:
```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "testpass123"
  }'
```

## Deployment

For production deployment:

1. Set `DEBUG = False`
2. Configure allowed hosts
3. Set up proper database
4. Configure static/media file serving
5. Set up HTTPS
6. Use environment variables for secrets

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests
4. Submit a pull request

## License

This project is licensed under the MIT License.