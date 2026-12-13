# Quick Setup Guide

## Prerequisites

Ensure you have the following installed:
- Python 3.11+
- PostgreSQL
- RabbitMQ
- Elasticsearch

## Step-by-Step Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `env.example` to `.env` and update with your settings:

```bash
cp env.example .env
# Edit .env with your database credentials and other settings
```

### 3. Create Database

```bash
createdb contact_book_db
# Or using psql:
# psql -U postgres
# CREATE DATABASE contact_book_db;
```

### 4. Run Migrations

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 5. Start Services

**Terminal 1 - RabbitMQ:**
```bash
# Using Docker
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management

# Or using system service
brew services start rabbitmq  # macOS
sudo systemctl start rabbitmq-server  # Linux
```

**Terminal 2 - Elasticsearch:**
```bash
# Using Docker
docker run -d --name elasticsearch -p 9200:9200 -p 9300:9300 \
  -e "discovery.type=single-node" \
  -e "xpack.security.enabled=false" \
  elasticsearch:8.11.0
```

**Terminal 3 - Celery Worker:**
```bash
celery -A contact_book worker --loglevel=info
```

**Terminal 4 - Django Server:**
```bash
python manage.py runserver
```

### 6. Verify Setup

1. Access admin: http://localhost:8000/admin/
2. Create a test VehicleUser record
3. Check Celery logs - should see sync task
4. Test API: http://localhost:8000/api/vehicle-users/

## Testing the System

### Test Search API

```bash
# Get JWT token first
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'

# Use token to search
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:8000/api/vehicle-users/?search=test"
```

### Test CSV Import

```bash
python manage.py import_vehicle_users sample.csv --skip-header
```

### Test Elasticsearch Sync

1. Go to admin panel
2. Select records
3. Choose "Sync selected records to Elasticsearch"
4. Check Celery worker logs

## Troubleshooting

- **Database connection error**: Check PostgreSQL is running and credentials in `.env`
- **Celery not working**: Ensure RabbitMQ is running and `CELERY_BROKER_URL` is correct
- **Elasticsearch error**: Verify Elasticsearch is running on port 9200
- **Import errors**: Check CSV format matches expected structure

For detailed information, see README.md

