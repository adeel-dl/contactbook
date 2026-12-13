# Django Vehicle User Management System

A production-ready Django backend system for managing vehicle user information with PostgreSQL, Django REST Framework, Elasticsearch, and Celery integration.

## Features

- **VehicleUser Model**: Stores user information with validated email, mobile number, and vehicle number
- **REST API**: DRF-based API with search functionality and pagination
- **Admin Panel**: Full CRUD operations with CSV import/export
- **Elasticsearch Integration**: Search indexing and synchronization
- **Celery Tasks**: Async background jobs for Elasticsearch sync
- **Security**: JWT authentication, environment variables, proper validation

## Requirements

- Python 3.11+
- PostgreSQL 12+
- RabbitMQ (for Celery broker)
- Elasticsearch 8.x
- Redis (optional, for Celery result backend)

## Installation

### 1. Clone and Setup Virtual Environment

```bash
cd contact_book
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DB_NAME=contact_book_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Elasticsearch Configuration
ELASTICSEARCH_HOST=localhost
ELASTICSEARCH_PORT=9200
ELASTICSEARCH_USE_SSL=False
ELASTICSEARCH_VERIFY_CERTS=False

# Celery Configuration
CELERY_BROKER_URL=amqp://guest:guest@localhost:5672//
CELERY_RESULT_BACKEND=rpc://
```

### 4. Database Setup

Create PostgreSQL database:

```bash
createdb contact_book_db
# Or using psql:
# psql -U postgres
# CREATE DATABASE contact_book_db;
```

Run migrations:

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Start Services

#### Start RabbitMQ

```bash
# Using Docker
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management

# Or using Homebrew (macOS)
brew services start rabbitmq

# Or using systemd (Linux)
sudo systemctl start rabbitmq-server
```

#### Start Elasticsearch

```bash
# Using Docker
docker run -d --name elasticsearch -p 9200:9200 -p 9300:9300 \
  -e "discovery.type=single-node" \
  -e "xpack.security.enabled=false" \
  elasticsearch:8.11.0

# Or download and run locally
# https://www.elastic.co/downloads/elasticsearch
```

#### Start Celery Worker

```bash
celery -A contact_book worker --loglevel=info
```

#### Start Django Development Server

```bash
python manage.py runserver
```

## Usage

### Admin Panel

1. Access admin at: `http://localhost:8000/admin/`
2. Login with superuser credentials
3. Navigate to "Vehicle Users"

#### CSV Export

1. Select records using checkboxes
2. Choose "Export selected records as CSV" from Actions dropdown
3. Click "Go"

#### CSV Import

Use the management command:

```bash
python manage.py import_vehicle_users path/to/file.csv --skip-header
```

Or use `--update` flag to update existing records:

```bash
python manage.py import_vehicle_users path/to/file.csv --skip-header --update
```

CSV Format:
```csv
ID,Name,Email,Mobile Number,Vehicle Number,Created At
1,John Doe,john@example.com,1234567890,ABC1234,2024-01-01 00:00:00
```

#### Sync to Elasticsearch

1. Select records (or select all)
2. Choose "Sync selected records to Elasticsearch" from Actions dropdown
3. Click "Go"
4. Check Celery worker logs for progress

### REST API

#### Authentication

Get JWT token:

```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

Use access token in requests:

```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/vehicle-users/
```

#### Search API

Search with query parameter:

```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  "http://localhost:8000/api/vehicle-users/?search=john"
```

Search supports partial matching across:
- name
- email
- mobile_number
- vehicle_number

#### Pagination

Results are paginated (20 per page by default):

```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  "http://localhost:8000/api/vehicle-users/?page=2"
```

#### CRUD Operations

**List all:**
```bash
GET /api/vehicle-users/
```

**Create:**
```bash
POST /api/vehicle-users/
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "mobile_number": "1234567890",
  "vehicle_number": "ABC1234"
}
```

**Retrieve:**
```bash
GET /api/vehicle-users/{id}/
```

**Update:**
```bash
PUT /api/vehicle-users/{id}/
PATCH /api/vehicle-users/{id}/
```

**Delete:**
```bash
DELETE /api/vehicle-users/{id}/
```

### Celery Tasks

#### Manual Sync Trigger

From Django shell:

```python
from vehicles.tasks import sync_vehicle_users_to_elasticsearch

# Sync all records
task = sync_vehicle_users_to_elasticsearch.delay()

# Sync specific records
task = sync_vehicle_users_to_elasticsearch.delay(vehicle_user_ids=[1, 2, 3])
```

#### Check Task Status

```python
from celery.result import AsyncResult

result = AsyncResult('task-id-here')
print(result.state)  # PENDING, SUCCESS, FAILURE, etc.
print(result.result)  # Task return value
```

### Elasticsearch Operations

#### Create Index

The index is automatically created when syncing, but you can create it manually:

```python
from vehicles.search import get_elasticsearch_client

es_client = get_elasticsearch_client()
es_client.create_index()
```

#### Search in Elasticsearch

```python
from vehicles.search import get_elasticsearch_client

es_client = get_elasticsearch_client()
results = es_client.search("john", size=10)
```

## Project Structure

```
contact_book/
├── contact_book/          # Django project settings
│   ├── settings.py        # Main settings with all configurations
│   ├── urls.py            # URL routing
│   ├── celery.py          # Celery configuration
│   └── __init__.py        # Celery app initialization
├── vehicles/              # Main app
│   ├── models.py          # VehicleUser model
│   ├── serializers.py     # DRF serializers
│   ├── views.py           # API views
│   ├── urls.py            # App URLs
│   ├── admin.py           # Admin configuration
│   ├── tasks.py           # Celery tasks
│   ├── search.py          # Elasticsearch utilities
│   ├── signals.py         # Django signals for auto-sync
│   └── management/
│       └── commands/
│           └── import_vehicle_users.py  # CSV import command
├── manage.py
├── requirements.txt
└── README.md
```

## Testing

### Test Search API

```bash
# Create a test user first via admin or API
# Then search:
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:8000/api/vehicle-users/?search=test"
```

### Test Elasticsearch Sync

1. Create a vehicle user via admin
2. Check Celery worker logs - should see sync task
3. Verify in Elasticsearch:

```bash
curl http://localhost:9200/vehicle_users/_search?q=*
```

## Troubleshooting

### Celery Worker Not Running

Error: "Error triggering sync task: ..."

Solution: Start Celery worker:
```bash
celery -A contact_book worker --loglevel=info
```

### Elasticsearch Connection Error

Error: "Failed to connect to Elasticsearch"

Solution:
1. Check if Elasticsearch is running: `curl http://localhost:9200`
2. Verify ELASTICSEARCH_HOST and ELASTICSEARCH_PORT in `.env`
3. Check firewall settings

### PostgreSQL Connection Error

Error: "could not connect to server"

Solution:
1. Verify PostgreSQL is running
2. Check database credentials in `.env`
3. Ensure database exists: `createdb contact_book_db`

### RabbitMQ Connection Error

Error: "Error connecting to broker"

Solution:
1. Check if RabbitMQ is running: `rabbitmqctl status`
2. Verify CELERY_BROKER_URL in `.env`
3. Check RabbitMQ logs

## Security Notes

- Never commit `.env` file to version control
- Use strong SECRET_KEY in production
- Set DEBUG=False in production
- Configure proper ALLOWED_HOSTS
- Use HTTPS in production
- Keep dependencies updated

## Production Deployment

1. Set `DEBUG=False` in `.env`
2. Configure proper `ALLOWED_HOSTS`
3. Use environment-specific database credentials
4. Set up proper logging (file rotation, etc.)
5. Use process manager (supervisor/systemd) for Celery workers
6. Configure reverse proxy (nginx) for Django
7. Set up SSL/TLS certificates
8. Configure backup strategy for PostgreSQL and Elasticsearch

## License

This project is provided as-is for demonstration purposes.

