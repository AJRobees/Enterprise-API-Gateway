# Setup Guide

## 1. Introduction

This guide explains how to set up, configure, and run the **Enterprise API Gateway** project on a local machine.

The project uses FastAPI to provide a central API Gateway that forwards client requests to separate backend services.

The currently implemented services are:

- **API Gateway** – Main entry point for client requests.
- **User Service** – Handles user registration, authentication, and user management.
- **Product Service** – Handles product management and in-memory caching.
- **Order Service** – Currently provides a health-check endpoint and is under development.

## 2. Prerequisites

Make sure the following software is installed:

| Software | Purpose |
|---|---|
| Python 3.12 | Programming language |
| Git | Repository management |
| Code editor | Editing and managing project files |
| Web browser | Accessing Swagger UI and API endpoints |

An internet connection is required to install the project dependencies.

## 3. Clone the Repository

Open a terminal and navigate to the directory where you want to store the project.

Clone the repository using its GitHub URL:

```bash
git clone https://github.com/AJRobees/Enterprise-API-Gateway.git
```

Navigate into the project directory:

```bash
cd Enterprise-API-Gateway
```

*Replace the repository URL and directory name with the actual values used by the GitHub repository.*

## 4. Create a Virtual Environment

Create a Python virtual environment inside the project directory:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```bash
.venv\Scripts\activate
```

After activation, the terminal should display the virtual environment name.

## 5. Install Dependencies

Install the required Python packages using the `requirements.txt` file:

```bash
pip install -r requirements.txt
```

The project uses the following main dependencies:

- FastAPI and Uvicorn for API development and running the services.
- SQLAlchemy and aiosqlite for asynchronous database operations.
- HTTPX for communication between the API Gateway and backend services.
- cachetools for in-memory product caching.
- PyJWT and pwdlib for JWT authentication and password hashing.
- python-dotenv for environment variable configuration.
- pytest for automated testing.

## 6. Configure Environment Variables

The User Service uses environment variables for authentication configuration.

Navigate to:

```text
src/services/user_service/
```

Inside this directory, locate the `.env.example` file.

Create a copy named `.env`:

**Windows Command Prompt:**

```bash
copy .env.example .env
```

**PowerShell:**

```powershell
Copy-Item .env.example .env
```

Open the newly created `.env` file and configure the required values using the instructions and variable names provided in `.env.example`.

**Important:**

- Keep the actual `.env` file private.
- Do not commit the `.env` file to GitHub.
- The `.env.example` file can be committed because it contains placeholder configuration rather than actual secrets.

## 7. Run the Application

The project contains four separate FastAPI applications. Each application runs on its own port.

Open **four separate terminal windows** from the project root directory.

Activate the virtual environment in each terminal before starting the applications.

### Terminal 1 – User Service

```bash
python -m uvicorn src.services.user_service.app:app --reload --port 8001
```

### Terminal 2 – Product Service

```bash
python -m uvicorn src.services.product_service.app:app --reload --port 8002
```

### Terminal 3 – Order Service

```bash
python -m uvicorn src.services.order_service.app:app --reload --port 8003
```

### Terminal 4 – API Gateway

```bash
python -m uvicorn src.app:app --reload --port 8000
```

Start the backend services before starting the API Gateway so that the Gateway can communicate with them.

Keep all four terminals running while using the application.

## 8. Access the Application

Once the applications are running, the following local addresses can be used:

| Application | Address |
|---|---|
| API Gateway | http://127.0.0.1:8000 |
| User Service | http://127.0.0.1:8001 |
| Product Service | http://127.0.0.1:8002 |
| Order Service | http://127.0.0.1:8003 |

### Swagger UI

The main API documentation can be accessed through the API Gateway:

http://127.0.0.1:8000/docs

Swagger UI allows users to view available endpoints, provide request data, and execute API requests.

The backend services also expose their own Swagger UI pages:

- User Service: http://127.0.0.1:8001/docs
- Product Service: http://127.0.0.1:8002/docs
- Order Service: http://127.0.0.1:8003/docs

## 9. Verify the Services

Use the following health-check endpoints to verify that the applications are running:

| Application | Health-check endpoint |
|---|---|
| API Gateway | `GET /health` |
| User Service | `GET /api/users/health` |
| Product Service | `GET /api/products/health` |
| Order Service | `GET /api/orders/health` |

These endpoints help confirm that each application is responding.

A successful health check does not necessarily mean that every feature of that service is working.

## 10. Run Automated Tests

The project includes automated tests for the API Gateway, User Service, and Product Service.

To run the test suite, open a terminal from the project root directory, activate the virtual environment, and execute:

```bash
python -m pytest -v
```

The latest recorded test run completed successfully:

- Total tests: 25
- API Gateway: 17
- User Service: 4
- Product Service: 4
- Result: All 25 tests passed.

The Order Service does not currently have a separate test suite.

## 11. Database Information

The project uses separate SQLite databases for the implemented services.

| Service | Database |
|---|---|
| User Service | `users.db` |
| Product Service | `products.db` |
| Order Service | Database integration not implemented |

Database files are stored in:

```text
src/data/
```

The User Service and Product Service use asynchronous SQLAlchemy operations with aiosqlite.

The Order Service currently has no database integration.

## 12. Troubleshooting

### Virtual Environment Is Not Activated

If Python packages cannot be found, activate the virtual environment again:

```bash
.venv\Scripts\activate
```

### Missing Dependencies

If a required package is missing, run:

```bash
pip install -r requirements.txt
```

### Port Already in Use

If a service cannot start because its port is already in use, check whether another application is using that port and stop the conflicting process.

### Gateway Cannot Reach a Backend Service

Check the following:

- Confirm that the required backend service is running.
- Verify that the service is using the expected port.
- Check the service URLs configured in the Gateway.
- Review the terminal output for connection errors.

### Authentication Configuration Issues

If User Service authentication fails, check the `.env` file and verify that its required configuration values are correctly set.

## 13. Current Implementation Status

| Component | Status |
|---|---|
| API Gateway | Implemented |
| User Service | Implemented |
| Product Service | Implemented |
| Order Service | Under development |
| JWT Authentication | Implemented |
| Product In-Memory Caching | Implemented |
| Automated Tests | Implemented for Gateway, User, and Product services |

**Note:** Order creation, order retrieval, and other order-management features are not currently implemented.

## 14. Additional Documentation

For more information about the project, refer to:

- `README.md` – Project overview, features, technologies, and usage.
- `docs/ARCHITECTURE.md` – System architecture and component responsibilities.
- `docs/API_DOCUMENTATION.md` – Available API endpoints and request/response details.

---

**Project:** Enterprise API Gateway  
**Developer:** Antony John Robees A  
**Programming Language:** Python 3.12