# 🚀 Docker Fullstack Boilerplate

![Python](https://img.shields.io/badge/python-3.13-blue.svg)
![Django](https://img.shields.io/badge/django-5.2-green.svg)
![PostgreSQL](https://img.shields.io/badge/postgresql-17-blue.svg)
![Docker](https://img.shields.io/badge/docker-required-2496ED?logo=docker&logoColor=white)

Ready-to-use development environment for modern Django and Vue applications.

The goal of this project is to provide a clean, reusable and scalable foundation for future applications, following modern development practices and software architecture principles.

<p align="center" style="margin: 40px 0 40px 0;">
  <img
    src="assets/images/home.png"
    width="600"
    alt="Docker Fullstack Boilerplate"
    style="border:1px solid #30363d;border-radius:6px;"
  >
</p>

## 📖 Overview

Docker Fullstack Boilerplate is developed incrementally with a focus on:

- Containerized development workflows
- Clean backend architecture
- Modern frontend integration
- Automated code quality checks
- Production-oriented configuration

The project provides a complete foundation including backend, frontend and infrastructure services.

### Architecture

```mermaid
flowchart LR

    Browser --> Nginx

    Nginx --> Frontend
    Nginx --> Gunicorn

    Gunicorn --> Django

    Django --> PostgreSQL
    Django --> Redis

    Redis --> Worker
    Beat --> Redis

    Worker --> Email
```

## 📂 Project Overall Structure

```text
.
├── backend/
├── frontend/
├── nginx/
├── compose.dev.yml
├── compose.prod.yml
├── .env.ci
├── .env.example
├── compose.prod.yml
├── makefile
└── README.md
```

## ⚙️ Requirements

Before getting started, make sure you have the following installed:

- Docker Engine
- Docker Compose v2
- Git

## 🚀 Getting Started

Clone the repository:

```bash
git clone https://github.com/felmarlop/docker-fullstack.git
cd docker-fullstack

cp .env.example .env
```

Review the `.env` file and adjust the configuration to match your local environment:

```bash
# Set GitHub client ID for OAuth2 authentication
# https://github.com/settings/applications/new
VITE_GITHUB_CLIENT_ID=change-me

# Set Google client ID for OAuth2 authentication
# https://console.cloud.google.com/apis/credentials
VITE_GOOGLE_CLIENT_ID=change-me

# Set Stripe publishable key for payment processing
# https://dashboard.stripe.com/test/apikeys
VITE_STRIPE_PUBLISHABLE_KEY=change-me

# Run `make generate-django-secret-key` to generate a new secret key.
SECRET_KEY=change-me

# Set GitHub secret key for OAuth2 authentication
# https://github.com/settings/applications/new
GITHUB_SECRET_KEY=change-me

# Set Stripe secret key for payment processing if needed
# https://dashboard.stripe.com/test/apikeys
STRIPE_SECRET_KEY=change-me
STRIPE_WEBHOOK_SECRET=change-me

# Example subscriptions defined in backend/src/app/subscription/views/subscription.py
STRIPE_PRO_LIFETIME_PRICE_ID=change-me
STRIPE_PLUS_LIFETIME_PRICE_ID=change-me

# Set Gemini API key for AI integration
# https://aistudio.google.com/api-keys
GEMINI_API_KEY=change-me
```

Build the development environment and create a Django superuser:

```bash
make build

make create-superuser
```

## 💻 Local Development Environment

The application runs entirely through Docker, so a local Python installation
or virtual environment is not required to run the backend.

A local Python environment is recommended for development tooling. It allows the editor
to resolve backend dependencies correctly and provide type checking, import resolution,
navigation and autocompletion.

### Python with pyenv

The backend currently uses Python 3.13.15.

Install the required Python version using `pyenv`:

```bash
pyenv install 3.13.15
pyenv virtualenv 3.13.15 docker-fullstack
pyenv activate docker-fullstack

# Verify the active environment
python --version
pyenv version
pyenv which python

# Install backend dependencies
pip install -r backend/requirements.txt
```

### VS Code

Select the project virtual environment as the Python interpreter:

1. Open the Command Palette (`Cmd + Shift + P`).
2. Select `Python: Select Interpreter`.
3. Select `docker-fullstack (3.13.15)`.

The interpreter should resolve to:

```text
~/.pyenv/versions/docker-fullstack/bin/python
```

## ✨ Features

### Infrastructure
- Docker Compose development environment
- Development and production Docker configurations
- Environment-based configuration
- Makefile development commands
- Automated linting and type checking
- Nginx reverse proxy
- Gunicorn application server

### Backend
- Django REST Framework backend
- PostgreSQL database
- Redis message broker
- Celery background workers
- Persistent database storage
- PostgreSQL health checks
- Console email backend for local development
- Production-ready SMTP configuration
- Stripe integration for subscriptions
- AI integration using Google Gen AI SDK

### Frontend
- Vue frontend integration
- Static and media file serving through Nginx

## 🧰 Commands

The project provides a set of Makefile shortcuts to manage the development environment.

| Command                           | Description                                 |
| --------------------------------- | ------------------------------------------- |
| `make start`                      | Start the containers                        |
| `make stop`                       | Stop the containers                         |
| `make restart`                    | Restart the containers                      |
| `make build`                      | Rebuild the images and start the containers |
| `make backend-shell`              | Open a shell in the backend container       |
| `make frontend-shell`             | Open a shell in the frontend container      |
| `make celery-beat-shell`          | Open a shell in the Celery Beat container   |
| `make celery-worker-shell`        | Open a shell in the Celery Worker container |
| `make reload-nginx`               | Check and reload the Nginx configuration    |
| `make create-superuser`           | Create Django superuser                     |
| `make generate-django-secret-key` | Generate a new Django secret key            |
| `make logs`                       | Show general logs                           |
| `make backend-logs`               | Show backend logs                           |
| `make frontend-logs`              | Show frontend logs                          |
| `make nginx-logs`                 | Show Nginx logs                             |
| `make celery-worker-logs`         | Show Celery Worker logs                     |
| `make celery-beat-logs`           | Show Celery Beat logs                       |
| `make postgres-logs`              | Show PostgreSQL logs                        |
| `make redis-logs`                 | Show Redis logs                             |
| `make backend-lint`               | Check code formatting and linting with Ruff |
| `make backend-lint-fix`           | Apply Ruff formatting and lint fixes        |
| `make backend-test`               | Run the test suite                          |
| `make backend-type-check`         | Run Pyright static type checking            |

## Environment Variables

The project configuration is managed through the root .env file.
The `.env.example` file contains every available configuration option with sensible development defaults.

All sensitive configuration (database credentials, email settings, JWT, CORS, etc.) is managed through environment variables using **django-environ**.

### Production

Additional commands are available for production deployments:

- `make build-prod`
- `make start-prod`
- `make stop-prod`
- `make restart-prod`
- `make shell-prod`
- `make logs-prod`

## 🌐 Reverse Proxy

The project uses **Nginx** as the front-facing web server.

Nginx sits between the client and the application, acting as a reverse proxy.

Its responsibilities include:

- Forwarding requests to the Django application.
- Serving static files efficiently.
- Serving user uploaded media files.
- Preparing the project for HTTPS and production deployments.

During development, Nginx is already used as the main entry point, while Django's development server remains accessible for debugging purposes.

## ⚡ Background Tasks

The project includes Celery, Redis and Celery Beat configured out of the box.

- **Celery Worker** executes asynchronous background tasks.
- **Celery Beat** schedules periodic tasks and sends them to the worker.
- **Redis** acts as the message broker between Django, Beat and the Worker.
- **django-celery-beat** allows periodic tasks to be managed through the Django admin without modifying application code.

Password reset emails are processed asynchronously through Celery, while recurring jobs can be managed from the Django admin using `django-celery-beat`.

## 💳 Payments and Subscriptions

The project includes a complete Stripe integration to handle payments and subscriptions.

The current implementation provides two lifetime plans, **Pro** and **Plus**, primarily intended to test the payment infrastructure.

The payment flow includes:

- Stripe Customer, PaymentIntent and Payment Element integration.
- Pro and Plus lifetime subscription plans.
- Webhook-based synchronization of payments and subscriptions.
- Automatic subscription activation, cancellation and activation emails.
- Frontend synchronization and automated tests for payment flows.

<p align="center" style="margin: 40px 0 40px 0;">
  <img
    src="assets/images/subscriptions.png"
    width="600"
    alt="Docker Fullstack Subscriptions"
    style="border:1px solid #30363d;border-radius:6px;"
  >
</p>

### Configuration

The following environment variables are required:

```env
# Frontend
VITE_STRIPE_PUBLISHABLE_KEY=change-me

# Backend
STRIPE_SECRET_KEY=change-me
STRIPE_WEBHOOK_SECRET=change-me
STRIPE_PRO_LIFETIME_PRICE_ID=change-me
STRIPE_PLUS_LIFETIME_PRICE_ID=change-me
```

The publishable and secret keys are available from the Stripe Dashboard.

`STRIPE_PRO_LIFETIME_PRICE_ID` and `STRIPE_PLUS_LIFETIME_PRICE_ID` correspond to the Stripe Price IDs configured for the example Pro and Plus lifetime plans.

### Stripe CLI
For local webhook development, the Stripe CLI can forward Stripe events to the backend:

```bash
stripe listen \
  --events payment_intent.succeeded,payment_intent.processing,payment_intent.payment_failed,payment_intent.canceled \
  --forward-to http://localhost:8088/api/subscriptions/stripe/webhook/
```

## 🤖 AI Agent Integration

Intelligent chat assistant powered by `gemini-3.1-flash-lite` via the official `google-genai` SDK.

The agent uses **tool calling (function calling)** to dynamically query, inspect, and answer questions directly from the application database.

It includes:

- **Tool Calling Architecture:** The agent executes server-side Python methods to safely query database models based on user prompts.
- **Tool Registry:** Tool definitions and their corresponding Python handlers are separated into a registry and handler mapping, keeping the agent's available tools organized and extensible.
- **Efficient Database Queries:** User subscription filters use Django's `Exists` and `OuterRef` expressions to check related subscriptions through correlated subqueries, avoiding duplicate user rows and the need for `distinct()`.
- **Persistent Conversation:** Every conversation turn (user inputs and agent replies) is saved to the PostgreSQL `Message` table.
- **Configurable System Instructions:** Agent name, system prompt rules, and temperature parameters are applied dynamically across chat sessions.

### Configuration

Add your Gemini API key to your `.env` file:

```env
GEMINI_API_KEY=your-gemini-api-key
```

<p align="center" style="margin: 40px 0 40px 0;">
  <img
    src="assets/images/agent.png"
    width="600"
    alt="Docker Fullstack AI agent"
    style="border:1px solid #30363d;border-radius:6px;"
  >
</p>

## 🚦 Continuous Integration

Every push and pull request automatically runs the backend quality checks using GitHub Actions.

The CI pipeline executes:

- **make backend-lint**: Ruff (linting, formatting and import sorting)
- **make backend-type-check**: Pyright (static type checking)
- **make backend-test**: Pytest (test suite)

The workflow uses the same Docker environment as local development, ensuring consistent behavior across local machines and CI.

## 📌 Supported Versions

| Component      | Version |
| -------------- | ------- |
| Docker Engine  | 29.3    |
| Docker Compose | v2      |
| Python         | 3.13    |
| Django         | 5.2     |
| PostgreSQL     | 17      |
| Ruff           | 0.15.20 |

## 📄 License

License has not been defined yet.
