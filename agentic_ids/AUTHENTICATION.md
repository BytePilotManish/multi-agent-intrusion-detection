# SQLite Authentication System

## Overview
The IDS system now uses SQLite database for user authentication. All user credentials are stored securely in the database with hashed passwords.

## Default Credentials
- **Username**: `admin`
- **Password**: `admin`
- **Role**: `admin`

**⚠️ IMPORTANT**: Change the default password in production!

## Database Schema

### Users Table
- `id` (INTEGER PRIMARY KEY)
- `username` (TEXT UNIQUE) - Unique username
- `password_hash` (TEXT) - Salted SHA-256 hash
- `role` (TEXT) - User role (admin, analyst, viewer)
- `email` (TEXT) - Optional email address
- `created_at` (TEXT) - Account creation timestamp
- `last_login` (TEXT) - Last login timestamp
- `is_active` (INTEGER) - Active status (1 = active, 0 = inactive)

## Security Features

### Password Hashing
- Passwords are hashed using SHA-256 with a random salt
- Format: `salt:hash` (salt is 32 hex characters)
- Passwords are never stored in plain text

### Authentication Flow
1. User submits username and password
2. System looks up user by username
3. Password is verified against stored hash
4. If valid, last_login timestamp is updated
5. JWT-like token is generated and returned

## API Endpoints

### POST /api/auth/login
Login with username and password.

**Request:**
```json
{
  "username": "admin",
  "password": "admin"
}
```

**Response:**
```json
{
  "token": "token-1-1234567890",
  "user": {
    "username": "admin",
    "role": "admin",
    "email": null
  }
}
```

### POST /api/users/create
Create a new user account.

**Request:**
```json
{
  "username": "analyst1",
  "password": "securepassword",
  "role": "analyst",
  "email": "analyst1@example.com"
}
```

**Response:**
```json
{
  "message": "User created successfully",
  "user_id": 2,
  "username": "analyst1"
}
```

### GET /api/users
Get all active users (without password hashes).

**Response:**
```json
[
  {
    "id": 1,
    "username": "admin",
    "role": "admin",
    "email": null,
    "created_at": "2025-11-15T10:00:00",
    "last_login": "2025-11-15T16:00:00",
    "is_active": 1
  }
]
```

## User Roles

- **admin**: Full access to all features
- **analyst**: Can view and analyze threats
- **viewer**: Read-only access

## Creating New Users

### Using Python
```python
from database import get_database

db = get_database()
user_id = db.create_user(
    username="analyst1",
    password="securepassword",
    role="analyst",
    email="analyst1@example.com"
)
```

### Using API
```bash
curl -X POST http://localhost:8000/api/users/create \
  -H "Content-Type: application/json" \
  -d '{
    "username": "analyst1",
    "password": "securepassword",
    "role": "analyst",
    "email": "analyst1@example.com"
  }'
```

## Password Management

### Changing Password
Currently, password changes require direct database access or a new user creation. In production, add a password change endpoint.

### Resetting Password
To reset a password, you can:
1. Delete the user and recreate
2. Directly update the database (not recommended)
3. Add a password reset endpoint (recommended for production)

## Security Best Practices

1. **Change Default Password**: Always change the default admin password
2. **Strong Passwords**: Enforce strong password policies
3. **Rate Limiting**: Add rate limiting to login endpoint (not implemented yet)
4. **Session Management**: Implement proper JWT tokens with expiration
5. **HTTPS**: Always use HTTPS in production
6. **Regular Audits**: Review user accounts regularly

## Database Location
- **File**: `ids_database.db`
- **Table**: `users`
- All user data is stored in the same SQLite database as threats and alerts

## Migration Notes

The system automatically creates the default admin user on first run. If you had the old demo login, it will continue to work until you restart the server, then it will use database authentication.

