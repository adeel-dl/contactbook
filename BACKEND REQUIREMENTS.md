# Backend Requirements Document

## Document Information
- **Project**: Contact Book Backend
- **Version**: 1.0
- **Last Updated**: 2024
- **Framework**: Django 5.2.7+
- **API Framework**: Django REST Framework 3.15.0+

---

## Table of Contents
1. [Overview](#overview)
2. [Technical Requirements](#technical-requirements)
3. [API Requirements](#api-requirements)
4. [Dependencies](#dependencies)

---

## Overview

The Contact Book Backend is a Django-based REST API system designed to manage vehicle user information. It provides comprehensive CRUD operations, advanced search capabilities through Elasticsearch, asynchronous task processing via Celery, and a robust admin interface for data management.

### Purpose
- Manage vehicle user records with validated contact information
- Provide RESTful API endpoints for frontend integration
- Enable advanced search capabilities using Elasticsearch
- Support bulk data operations and CSV import/export
- Automate data synchronization between PostgreSQL and Elasticsearch

---

## Functional Requirements

### FR-1: Vehicle User Management

#### FR-1.1: Data Model
- **Requirement**: System must store vehicle user information with the following fields:
  - `id`: Unique identifier (auto-generated)
  - `name`: Full name of the user (max 255 characters, required)
  - `email`: Email address (unique, validated format, required)
  - `mobile_number`: Mobile phone number (7-15 digits, validated format, required)
  - `vehicle_number`: Vehicle registration number (alphanumeric, 4-15 characters, unique, required)
  - `created_at`: Timestamp of record creation (auto-generated)

#### FR-1.2: Data Validation
- **Requirement**: System must validate and normalize data:
  - Email addresses must be valid format and normalized to lowercase
  - Mobile numbers must be 7-15 digits (formatting characters removed)
  - Vehicle numbers must be alphanumeric, 4-15 characters, normalized to uppercase
  - All fields must pass model-level validation before saving

#### FR-1.3: Database Constraints
- **Requirement**: System must enforce:
  - Unique constraint on `email` field
  - Unique constraint on `vehicle_number` field
  - Database indexes on: `email`, `mobile_number`, `vehicle_number`, `name`
  - Default ordering by `created_at` descending

### FR-2: REST API Endpoints

#### FR-2.1: Authentication
- **Requirement**: System must provide JWT-based authentication:
  - Token obtain endpoint: `POST /api/token/`
  - Token refresh endpoint: `POST /api/token/refresh/`
  - Access token lifetime: 1 hour
  - Refresh token lifetime: 24 hours
  - All API endpoints (except token endpoints) require authentication

#### FR-2.2: CRUD Operations
- **Requirement**: System must provide full CRUD operations:
  - **List**: `GET /api/vehicle-users/` - List all vehicle users with pagination
  - **Create**: `POST /api/vehicle-users/` - Create new vehicle user
  - **Retrieve**: `GET /api/vehicle-users/{id}/` - Get specific vehicle user
  - **Update**: `PUT/PATCH /api/vehicle-users/{id}/` - Update vehicle user
  - **Delete**: `DELETE /api/vehicle-users/{id}/` - Delete vehicle user

#### FR-2.3: Search Functionality
- **Requirement**: System must support search operations:
  - **Database Search**: `GET /api/vehicle-users/?search={query}` - Search across name, email, mobile_number, vehicle_number
  - **Elasticsearch Search**: `GET /api/vehicle-users/search-es/?q={query}&size={n}` - Advanced full-text search with fuzzy matching
  - Search must support partial matching
  - Elasticsearch search must support:
    - Exact matches (highest priority)
    - Fuzzy matching (typo tolerance)
    - Prefix matching
    - Wildcard matching
    - Field boosting (name and email: 3x, mobile_number and vehicle_number: 2x)

#### FR-2.4: Pagination
- **Requirement**: System must paginate list results:
  - Default page size: 20 items per page
  - Page number parameter: `?page={n}`
  - Response must include pagination metadata (count, next, previous, results)

#### FR-2.5: Ordering
- **Requirement**: System must support result ordering:
  - Default ordering: `-created_at` (newest first)
  - Ordering fields: `created_at`, `name`
  - Ordering parameter: `?ordering={field}` or `?ordering=-{field}`

### FR-3: Admin Interface

#### FR-3.1: Admin Panel Access
- **Requirement**: System must provide Django admin interface:
  - Accessible at `/admin/`
  - Requires superuser authentication
  - Displays all vehicle user records

#### FR-3.2: Admin Features
- **Requirement**: Admin interface must provide:
  - List view with columns: name, email, mobile_number, vehicle_number, created_at, sync_status
  - Filter by `created_at` date
  - Search across: name, email, mobile_number, vehicle_number
  - Create, update, delete operations
  - Read-only fields: `created_at`, `sync_status`
  - Elasticsearch sync status indicator (Synced/Not Synced/Index Not Created/Unknown)

#### FR-3.3: Admin Actions
- **Requirement**: Admin must support bulk actions:
  - **Export as CSV**: Export selected records to CSV file
  - **Sync to Elasticsearch**: Sync selected records to Elasticsearch (async via Celery)
  - **Sync ALL to Elasticsearch**: Sync all records regardless of selection
  - **Clean Elasticsearch Data**: Delete all documents from index (keeps structure)
  - **Delete Elasticsearch Index**: Delete entire index (destructive operation)

### FR-4: CSV Import/Export (optional)

#### FR-4.1: CSV Export
- **Requirement**: System must export vehicle user data to CSV:
  - Export via admin interface (selected records)
  - CSV format: ID, Name, Email, Mobile Number, Vehicle Number, Created At
  - File download with proper headers

#### FR-4.2: CSV Import
- **Requirement**: System must import vehicle user data from CSV:
  - Management command: `python manage.py import_vehicle_users {file.csv}`
  - Options:
    - `--skip-header`: Skip first row (header)
    - `--update`: Update existing records if found
  - CSV format: ID, Name, Email, Mobile Number, Vehicle Number, Created At (optional)
  - Must validate all records before import
  - Must report: created count, updated count, error count
  - Must handle duplicate email/vehicle_number gracefully

### FR-5: Elasticsearch Integration

#### FR-5.1: Index Management
- **Requirement**: System must manage Elasticsearch index:
  - Index name: `vehicle_users`
  - Auto-create index on first sync
  - Index mapping with proper field types:
    - `id`: integer
    - `name`: text (with keyword field)
    - `email`: text (with keyword field)
    - `mobile_number`: text (with keyword field)
    - `vehicle_number`: text (with keyword field)
    - `created_at`: date

#### FR-5.2: Document Synchronization
- **Requirement**: System must sync data to Elasticsearch:
  - **Automatic Sync**: On create/update/delete via Django signals
  - **Manual Sync** (optional): Via admin actions or Celery tasks
  - **Bulk Sync**: Sync multiple records efficiently (chunk size: 500)
  - **Single Record Sync** (optional): Sync individual records
  - Sync must be asynchronous (non-blocking)

#### FR-5.3: Search Capabilities
- **Requirement**: Elasticsearch search must support:
  - Multi-field search (name, email, mobile_number, vehicle_number)
  - Fuzzy matching (automatic fuzziness)
  - Prefix matching
  - Wildcard matching
  - Relevance scoring with field boosting
  - Configurable result size (default: 20, max: 100)

#### FR-5.4: Index Operations
- **Requirement**: System must support index operations:
  - Create index
  - Delete index (destructive)
  - Delete all documents (preserves index structure)
  - Check document existence
  - Bulk indexing with error handling

### FR-6: Celery Task Processing

#### FR-6.1: Task Queue
- **Requirement**: System must use Celery for async tasks:
  - Broker: RabbitMQ (AMQP)
  - Result backend: RPC (configurable)
  - Task serialization: JSON
  - Timezone: UTC

#### FR-6.2: Task Types
- **Requirement**: System must provide Celery tasks:
  - **sync_vehicle_users_to_elasticsearch**: Sync all or specific records
    - Parameters: `vehicle_user_ids` (optional list)
    - Retry: 3 attempts, 60-second delay
    - Returns: success count, failed count, total count
  - **sync_single_vehicle_user**: Sync single record
    - Parameters: `vehicle_user_id`
    - Retry: 3 attempts, 30-second delay
    - Handles non-existent records (deletes from ES)
  - **delete_vehicle_user_from_elasticsearch**: Delete single record
    - Parameters: `vehicle_user_id`
    - Retry: 3 attempts, 30-second delay

#### FR-6.3: Task Execution
- **Requirement**: Tasks must:
  - Execute asynchronously (non-blocking)
  - Support retry on failure
  - Log execution status
  - Handle errors gracefully
  - Be idempotent (safe for repeated execution)

### FR-7: Logging (optional)

#### FR-7.1: Logging Configuration
- **Requirement**: System must log operations:
  - Log levels: DEBUG (vehicles app), INFO (Django, Celery), INFO (root)
  - Log handlers: Console and File
  - Log file: `logs/django.log`
  - Log format: `{levelname} {asctime} {module} {message}`

#### FR-7.2: Logged Events
- **Requirement**: System must log:
  - Search queries
  - CRUD operations (create, update, delete)
  - Elasticsearch sync operations
  - Celery task execution
  - Errors and exceptions
  - Admin actions

---

## Technical Requirements

### TR-1: Framework and Language
- **Requirement**: System must use:
  - Python 3.11+
  - Django 5.2.7+
  - Django REST Framework 3.15.0+
  - Django CORS Headers 4.3.1+
  - Django REST Framework SimpleJWT 5.3.0+

### TR-2: Database
- **Requirement**: System must use:
  - PostgreSQL 12+ as primary database
  - psycopg2-binary 2.9.9+ for database connectivity
  - Database connection via environment variables

### TR-3: Search Engine
- **Requirement**: System must use:
  - Elasticsearch 8.11.0+
  - elasticsearch Python client 8.11.0+
  - Support for both HTTP and HTTPS connections
  - Configurable SSL verification

### TR-4: Task Queue
- **Requirement**: System must use:
  - Celery 5.3.4+ for async task processing
  - RabbitMQ as message broker (AMQP)
  - Redis 5.0.1+ (optional, for result backend)
  - JSON task serialization

### TR-5: Configuration Management
- **Requirement**: System must use:
  - python-decouple 3.8+ for environment variable management
  - Environment variables for all sensitive configuration
  - `.env` file support (not committed to version control)

### TR-6: Development Tools
- **Requirement**: System must support:
  - Django admin interface
  - Django management commands
  - Django shell for debugging
  - Logging for development and production

---

## API Requirements

### API-1: Authentication Endpoints

#### API-1.1: Obtain Token
- **Endpoint**: `POST /api/token/`
- **Authentication**: None (public)
- **Request Body**:
  ```json
  {
    "username": "string",
    "password": "string"
  }
  ```
- **Response**: `200 OK`
  ```json
  {
    "access": "string",
    "refresh": "string"
  }
  ```

#### API-1.2: Refresh Token
- **Endpoint**: `POST /api/token/refresh/`
- **Authentication**: None (public)
- **Request Body**:
  ```json
  {
    "refresh": "string"
  }
  ```
- **Response**: `200 OK`
  ```json
  {
    "access": "string"
  }
  ```

### API-2: Vehicle User Endpoints

#### API-2.1: List Vehicle Users
- **Endpoint**: `GET /api/vehicle-users/`
- **Authentication**: Required (JWT Bearer token)
- **Query Parameters**:
  - `search`: Search query string (optional)
  - `page`: Page number (optional, default: 1)
  - `ordering`: Ordering field (optional, default: -created_at)
- **Response**: `200 OK`
  ```json
  {
    "count": 100,
    "next": "http://example.com/api/vehicle-users/?page=2",
    "previous": null,
    "results": [
      {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "mobile_number": "1234567890",
        "vehicle_number": "ABC1234",
        "created_at": "2024-01-01T00:00:00Z"
      }
    ]
  }
  ```

#### API-2.2: Create Vehicle User
- **Endpoint**: `POST /api/vehicle-users/`
- **Authentication**: Required (JWT Bearer token)
- **Request Body**:
  ```json
  {
    "name": "John Doe",
    "email": "john@example.com",
    "mobile_number": "1234567890",
    "vehicle_number": "ABC1234"
  }
  ```
- **Response**: `201 Created`
  ```json
  {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "mobile_number": "1234567890",
    "vehicle_number": "ABC1234",
    "created_at": "2024-01-01T00:00:00Z"
  }
  ```
- **Error Response**: `400 Bad Request` (validation errors)

#### API-2.3: Retrieve Vehicle User
- **Endpoint**: `GET /api/vehicle-users/{id}/`
- **Authentication**: Required (JWT Bearer token)
- **Response**: `200 OK` (same as create response)
- **Error Response**: `404 Not Found`

#### API-2.4: Update Vehicle User
- **Endpoint**: `PUT /api/vehicle-users/{id}/` (full update) or `PATCH /api/vehicle-users/{id}/` (partial update)
- **Authentication**: Required (JWT Bearer token)
- **Request Body**: Same as create (PUT requires all fields, PATCH allows partial)
- **Response**: `200 OK` (same as create response)
- **Error Response**: `400 Bad Request` or `404 Not Found`

#### API-2.5: Delete Vehicle User
- **Endpoint**: `DELETE /api/vehicle-users/{id}/`
- **Authentication**: Required (JWT Bearer token)
- **Response**: `204 No Content`
- **Error Response**: `404 Not Found`

#### API-2.6: Elasticsearch Search
- **Endpoint**: `GET /api/vehicle-users/search-es/`
- **Authentication**: Required (JWT Bearer token)
- **Query Parameters**:
  - `q`: Search query string (required)
  - `size`: Number of results (optional, default: 20, max: 100)
- **Response**: `200 OK`
  ```json
  {
    "count": 10,
    "total": 50,
    "query": "john",
    "results": [
      {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "mobile_number": "1234567890",
        "vehicle_number": "ABC1234",
        "created_at": "2024-01-01T00:00:00Z"
      }
    ]
  }
  ```
- **Error Response**: `400 Bad Request` (missing query), `404 Not Found` (index not exists), `500 Internal Server Error`


## Dependencies

### Python Packages
- **Django**: >=5.2.7
- **djangorestframework**: >=3.15.0
- **psycopg2-binary**: >=2.9.9
- **python-decouple**: >=3.8
- **celery**: >=5.3.4
- **redis**: >=5.0.1
- **elasticsearch**: >=8.11.0
- **django-cors-headers**: >=4.3.1
- **djangorestframework-simplejwt**: >=5.3.0

### External Services
- **PostgreSQL**: 12+ (database)
- **RabbitMQ**: Latest (Celery broker)
- **Elasticsearch**: 8.11.0+ (search engine)
- **Redis**: 5.0.1+ (optional, Celery result backend)

### System Requirements
- **Python**: 3.11+
- **Operating System**: Linux, macOS, Windows (with WSL)
- **Memory**: Minimum 2GB RAM (4GB+ recommended)
- **Disk Space**: Minimum 1GB (varies with data)

---

## Environment Variables

### Required Variables
- `SECRET_KEY`: Django secret key
- `DEBUG`: Debug mode (True/False)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts
- `DB_NAME`: PostgreSQL database name
- `DB_USER`: PostgreSQL username
- `DB_PASSWORD`: PostgreSQL password
- `DB_HOST`: PostgreSQL host
- `DB_PORT`: PostgreSQL port
- `ELASTICSEARCH_HOST`: Elasticsearch host
- `ELASTICSEARCH_PORT`: Elasticsearch port
- `ELASTICSEARCH_USE_SSL`: Use SSL for Elasticsearch (True/False)
- `ELASTICSEARCH_VERIFY_CERTS`: Verify SSL certificates (True/False)
- `CELERY_BROKER_URL`: Celery broker URL (AMQP)
- `CELERY_RESULT_BACKEND`: Celery result backend URL
- `CORS_ALLOWED_ORIGINS`: Comma-separated list of CORS allowed origins

---
