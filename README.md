# Helpdesk & Ticket Management System

A comprehensive Django-based helpdesk system with REST API and web interface for managing support tickets with automatic escalation.

## Features

### Authentication & User Management
- User registration with role-based access (User, Agent, Admin)
- JWT authentication for API
- Session authentication for web interface
- Profile management and password change

### Ticket Management
- Create, view, update, and delete tickets
- Priority levels: Low, Medium, High
- Status tracking: Open, In Progress, Resolved, Closed, Escalated
- Assign tickets to agents (Admin only)
- Comment system for ticket discussions

### Escalation System
- Automatic ticket escalation via Celery
- Priority-based timeframes:
  - High priority: 1 hour
  - Medium priority: 4 hours
  - Low priority: 24 hours
- Email notifications (console backend for demo)

### Search & Filtering
- Filter tickets by status, priority, assigned agent
- Search tickets by title and description
- User search with computed nameEmail field

### Permissions
- Users: Access only their own tickets
- Agents: Access tickets assigned to them
- Admins: Full access to all tickets and users

### Reporting
- Ticket statistics dashboard
- Reports for last 7, 14, 30, or 90 days
- Status and priority breakdowns

### API Documentation
- Swagger UI at `/swagger/`
- ReDoc at `/redoc/`
- Complete API documentation with examples

## Tech Stack

- **Backend**: Django 4.2.7, Django REST Framework 3.14.0
- **Task Queue**: Celery 5.3.4 with Redis
- **Database**: SQLite (easily switchable to PostgreSQL)
- **Authentication**: JWT (Simple JWT)
- **Documentation**: drf-yasg
- **Frontend**: Bootstrap 5, HTML templates

## Installation

### Prerequisites
- Python 3.8+
- Redis server (for Celery)

### Setup Steps

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd helpdesk-system
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
Create a `.env` file (optional, defaults work for development):
```env
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3
REDIS_URL=redis://localhost:6379/0
```

5. **Run migrations**
```bash
python manage.py makemigrations accounts
python manage.py makemigrations tickets
python manage.py migrate
```

6. **Create superuser**
```bash
python manage.py createsuperuser
```

7. **Start Redis server**
```bash
# On Linux/Mac
redis-server

# On Windows (using WSL or Docker)
docker run -p 6379:6379 redis
```

8. **Start Celery worker** (in new terminal)
```bash
celery -A helpdesk worker -l info
```

9. **Start Celery beat** (in new terminal)
```bash
celery -A helpdesk beat -l info
```

10. **Run development server**
```bash
python manage.py runserver
```

## Usage

### Web Interface
- Access at: `http://localhost:8000/`
- Login with your credentials
- Navigate through the sidebar menu

### API Endpoints

#### Authentication
- `POST /api/accounts/register/` - Register new user
- `POST /api/accounts/login/` - Login (get JWT tokens)
- `POST /api/accounts/token/refresh/` - Refresh access token
- `POST /api/accounts/logout/` - Logout

#### User Management
- `GET /api/accounts/profile/` - Get user profile
- `PUT /api/accounts/profile/` - Update profile
- `DELETE /api/accounts/profile/` - Delete account
- `POST /api/accounts/change-password/` - Change password
- `GET /api/accounts/search/` - Search users
- `GET /api/accounts/users/` - List all users (Admin)
- `GET /api/accounts/agents/` - List agents (Admin)

#### Tickets
- `GET /api/tickets/` - List tickets (filtered by role)
- `POST /api/tickets/` - Create ticket
- `GET /api/tickets/<id>/` - Get ticket details
- `PUT /api/tickets/<id>/` - Update ticket
- `DELETE /api/tickets/<id>/` - Delete ticket (Admin)
- `POST /api/tickets/<id>/assign/` - Assign ticket (Admin)
- `GET /api/tickets/<id>/comments/` - Get comments
- `POST /api/tickets/<id>/comments/` - Add comment
- `GET /api/tickets/reports/` - Get ticket reports

### API Authentication

Include JWT token in headers:
```bash
Authorization: Bearer <access_token>
```

Example using curl:
```bash
# Login
curl -X POST http://localhost:8000/api/accounts/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "pass"}'

# Create ticket
curl -X POST http://localhost:8000/api/tickets/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test", "description": "Test ticket", "priority": "high"}'
```

## Project Structure

```
helpdesk/
├── helpdesk/              # Main project directory
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── wsgi.py
├── accounts/              # User management app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── web_views.py
│   ├── permissions.py
│   ├── urls.py
│   ├── web_urls.py
│   └── admin.py
├── tickets/               # Ticket management app
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── web_views.py
│   ├── permissions.py
│   ├── filters.py
│   ├── tasks.py
│   ├── urls.py
│   ├── web_urls.py
│   └── admin.py
├── templates/             # HTML templates
│   ├── base.html
│   ├── accounts/
│   └── tickets/
├── static/                # Static files (CSS, JS, images)
├── requirements.txt
└── README.md
```

## Testing

### Test User Roles

Create test users with different roles:

```python
# In Django shell: python manage.py shell
from accounts.models import User

# Create regular user
user = User.objects.create_user(
    username='testuser',
    password='testpass123',
    email='user@test.com',
    first_name='Test',
    last_name='User',
    role='user'
)

# Create agent
agent = User.objects.create_user(
    username='testagent',
    password='testpass123',
    email='agent@test.com',
    first_name='Test',
    last_name='Agent',
    role='agent'
)

# Create admin
admin = User.objects.create_user(
    username='testadmin',
    password='testpass123',
    email='admin@test.com',
    first_name='Test',
    last_name='Admin',
    role='admin'
)
```

## Escalation System

The escalation system automatically monitors tickets and escalates them based on priority:

1. Celery Beat runs periodic task every 30 minutes
2. Checks all non-escalated tickets (open/in-progress)
3. Compares time since last update with priority threshold
4. Escalates overdue tickets
5. Sends email notifications to:
   - Ticket creator
   - Assigned agent (if any)
   - All admins

### Manual Escalation Testing

```python
# In Django shell
from tickets.tasks import escalate_ticket

# Escalate specific ticket
escalate_ticket.delay(ticket_id=1)
```

## API Documentation

- **Swagger UI**: `http://localhost:8000/swagger/`
- **ReDoc**: `http://localhost:8000/redoc/`

## Production Deployment

### PostgreSQL Setup

Update `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'helpdesk_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Email Configuration

For production, configure SMTP:
```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
```

### Security Checklist
- [ ] Set `DEBUG = False`
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Use strong `SECRET_KEY`
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up proper logging
- [ ] Use environment variables for sensitive data

## Troubleshooting

### Celery not working
```bash
# Check Redis connection
redis-cli ping

# Restart Celery worker
celery -A helpdesk worker -l info --purge
```

### Migrations issues
```bash
# Reset migrations
python manage.py migrate --fake accounts zero
python manage.py migrate --fake tickets zero
python manage.py migrate
```

### Port already in use
```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9
```

