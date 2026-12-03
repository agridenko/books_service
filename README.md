# 📚 Library Service API

A comprehensive RESTful API for managing a library system, built with Django REST Framework. This system optimizes library administration by tracking books, managing user borrowings, handling inventory, and sending automated Telegram notifications.

![CI/CD](https://github.com/agridenko/books_service/actions/workflows/ci.yml/badge.svg)

## 🛠 Tech Stack

- **Backend:** Python 3.12, Django 6.1, Django REST Framework
- **Authentication:** JWT via SimpleJWT using the default `Authorization: Bearer <token>` header
- **Database:** PostgreSQL
- **Caching & Broker:** Redis
- **Task Queue:** Django-Q2 (for scheduled tasks and background workers)
- **Notifications:** Telegram Bot API
- **Testing:** pytest, pytest-django, pytest-cov
- **DevOps:** Docker, Docker Compose, GitHub Actions, pre-commit hooks

## ✨ Key Features

- **Books Management:** Full CRUD operations. Only admins can add/update/delete books; anyone can view the inventory.
- **User Authentication:** Custom user model (email-based), JWT token generation/refresh, and profile management.
- **Borrowing System:**
  - Track book loans with expected and actual return dates.
  - Automatic inventory adjustment (-1 on borrow, +1 on return).
  - Advanced filtering (active borrowings, user-specific filtering for admins).
  - Prevention of double returns.
- **Telegram Notifications:** Automated alerts to library admins when a new borrowing is created.
- **Scheduled Tasks:** Daily automated check for overdue books via Django-Q, with detailed Telegram alerts.
- **API Documentation:** Fully documented endpoints via Swagger UI.

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose (Recommended)
- OR Python 3.12+ and PostgreSQL/Redis installed locally

### Option 1: Running with Docker (Recommended)

1. Clone the repository:
   ```bash
   git clone https://github.com/agridenko/books_service.git
   cd books_service
   ```

2. Create a .env file based on the sample:
    ```bash
   cp .env.sample .env
   ```
   Fill in your Telegram Bot Token, Chat ID, and PostgreSQL credentials in .env.

3. Build and start the containers:
   ```bash
   docker-compose up --build
   ```
   This will start the Django server, Django-Q worker, PostgreSQL, and Redis.

4. Apply migrations and create a superuser:
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python manage.py createsuperuser
   ```

### Option 2: Running Locally (venv)
1. Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```
2. Install dependencies:
    ```bash
    pip install -r requirements.txt -r requirements-dev.txt
    ```

3. Set up your .env file (ensure POSTGRES_HOST=localhost and REDIS_URL=redis://localhost:6379/0).

4. Run migrations, create superuser, and start services:
    ```bash
    python manage.py migrate
    python manage.py createsuperuser

    # Terminal 1: Django Server
    python manage.py runserver

    # Terminal 2: Django-Q Worker
    python manage.py qcluster
    ```

# 📖  API Documentation
## Interactive API documentation is available via Swagger UI. Once the server is running, visit:
👉 http://127.0.0.1:8000/api/docs/

# 🧪 Testing & Code Quality
### The project uses pytest for testing and pre-commit hooks for code quality.
- Run all tests with terminal coverage report:
    ```bash
    pytest --cov=books --cov=users --cov=borrowings --cov-report=term-missing
    ```
- Run pre-commit hooks manually:
    ```bash
    pre-commit run --all-files
    ```

# 📁 Project Structure
    ```text
    books_service/
    ├── books/              # Books CRUD service
    ├── users/              # User authentication & profiles
    ├── borrowings/         # Borrowing logic, tasks, and filters
    ├── library_service/    # Core settings, Telegram helper, URLs
    ├── tests/              # Pytest test suites
    ├── docker-compose.yml  # Docker orchestration
    └── requirements.txt    # Python dependencies
    ```

# 📋 Task Management

### This project was developed using Agile methodology. You can view the task board and progress here:
👉 https://trello.com/invite/b/6b09d3530d32031c67df142e/ATTI42efd0da911876f1d99c1e16d69c2e6aA36B1B6E/books-service-projects

# 👤 Author
## Oleksiy Hridenko

- 📧 agridenko@gmail.com
- 💼 LinkedIn: https://www.linkedin.com/in/alexey-hridenko-243682165/
- 💻 GitHub: https://github.com/agridenko/
- ✈️ Telegram: @agridenko
