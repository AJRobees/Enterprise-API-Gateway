# Enterprise API Gateway
![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Framework-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-red)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![HTTPX](https://img.shields.io/badge/HTTPX-Async%20HTTP-555555)
![JWT](https://img.shields.io/badge/JWT-Authentication-black?logo=jsonwebtokens&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-Microservices-orange)

An asynchronous API Gateway project built with **FastAPI** and a microservices-based architecture. It provides a single entry point for client requests and forwards them to independent backend services.

The project currently includes a User Service for user registration and authentication, and a Product Service for product management with in-memory caching. An Order Service has been introduced with a health-check endpoint and is currently under development.

Each implemented service manages its own SQLite database using asynchronous SQLAlchemy operations. The API Gateway communicates with backend services using HTTPX.

## Table of Contents

1. [Project Objectives](#project-objectives)
2. [Key Features](#key-features)
3. [Architecture Overview](#architecture-overview)
4. [Technology Stack](#technology-stack)
5. [Project Structure](#project-structure)
6. [Installation and Setup](#installation-and-setup)
7. [Running the Application](#running-the-application)
8. [API Documentation](#api-documentation)
9. [Testing](#testing)
10. [Current Implementation Status](#current-implementation-status)
11. [Limitations and Future Improvements](#limitations-and-future-improvements)
12. [Developer](#developer)

## Project Objectives

- Build a central API Gateway to handle client requests.
- Divide the application into separate services for users, products, and orders.
- Allow the Gateway to communicate with backend services using HTTP requests.
- Use separate SQLite databases for each service.
- Implement user registration and login with password hashing and JWT authentication.
- Provide product management operations such as creating, viewing, updating, and deleting products.
- Use in-memory caching to reduce repeated database queries for product data.
- Use asynchronous operations for API requests and database access.

## Key Features

- **API Gateway:** Provides a single entry point for client requests and forwards them to the required service.
- **User Management:** Supports user registration, login, profile viewing, updating, and deletion.
- **JWT Authentication:** Uses JWT tokens to authenticate users.
- **Password Security:** Stores hashed passwords instead of plain-text passwords.
- **Product Management:** Supports creating, viewing, updating, and deleting products.
- **In-Memory Caching:** Stores frequently requested product data temporarily to reduce repeated database queries.
- **Separate Databases:** Uses individual SQLite databases for the User Service and Product Service.
- **Health Checks:** Provides health-check endpoints to check whether the Gateway and services are responding.
- **Logging:** Records application events in separate log files.

## Architecture Overview

The project follows a microservices-based structure with an API Gateway as the main entry point.

Clients send requests to the API Gateway. The Gateway forwards each request to the required backend service using HTTPX.

The project contains three backend services:

1. **User Service (Port 8001):** Handles user registration, login, authentication, and user-related operations. It uses its own SQLite database.
2. **Product Service (Port 8002):** Handles product operations and uses in-memory caching. It has its own SQLite database.
3. **Order Service (Port 8003):** Currently under development. It provides a health-check endpoint.

The API Gateway runs on port 8000.

Each service runs separately and manages its own operations. The Gateway handles communication between clients and these services.

## Architecture diagram

![Project Architecture](docs/image/Project%20Architectures.jpg)

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Building the API Gateway and backend services |
| Uvicorn | Running the FastAPI applications |
| SQLAlchemy | Database operations and ORM |
| SQLite | Storing application data |
| aiosqlite | Asynchronous SQLite database access |
| HTTPX | Communication between the Gateway and services |
| Pydantic | Request and response data validation |
| PyJWT | Creating and verifying JWT tokens |
| pwdlib | Password hashing and verification |
| Cachetools | In-memory caching |
| Python-dotenv | Loading environment variables |
| Pytest | Running automated tests |
| Git | Version control |

## Project Structure

```text
Enterprise API Gateway/
│
├── docs/
│   └── image/
│       ├── api_gateway.png
│       ├── product_service.png
│       ├── pytest_result.png
│       ├── user_service.png
│       ├── order_service.png
│       └── Project Architectures.jpg
│
├── logs/
│
├── src/
│   ├── configs/
│   │   └── general_logger.py
│   │
│   ├── data/
│   │
│   ├── gateway/
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── service_client.py
│   │   ├── routes/
│   │   │   ├── orders.py
│   │   │   ├── products.py
│   │   │   └── users.py
│   │   └── schemas/
│   │       ├── products_schema.py
│   │       └── users_schemas.py
│   │
│   ├── services/
│   │   ├── order_service/
│   │   │   └── app.py
│   │   ├── product_service/
│   │   │   ├── app.py
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   └── schemas.py
│   │   ├── user_service/
│   │   │   ├── app.py
│   │   │   ├── database.py
│   │   │   ├── models.py
│   │   │   ├── schemas.py
│   │   │   ├── .env.example
│   │   │   └── security.py
│   │   └── service_config.py
│   │
│   ├── app.py
│   └── cache.py
│
├── tests/
│   ├── test_gateway.py
│   ├── test_product_service.py
│   └── test_user_service.py
│
├── .gitignore
└── requirements.txt
```

The `src` directory contains the application code. The `gateway` directory contains the API Gateway routes, shared communication logic, and schemas. The `services` directory contains the individual backend services.

The `tests` directory contains automated tests for the Gateway, Product Service, and User Service. The `docs` directory stores project documentation and images. The `logs` directory stores application log files.

## Installation and Setup

Follow these steps to set up the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/AJRobees/Enterprise-API-Gateway.git
cd "Enterprise API Gateway"
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

The User Service requires a secret key for JWT authentication.

Create a `.env` file inside:

```text
src/services/user_service/
```

Use the `.env.example` file as a reference and provide your own secret key.

Do not share or commit the actual `.env` file.

## Running the Application

The API Gateway and each backend service run separately. Open four terminal windows, activate the virtual environment in each one, and start the applications using the following commands.

**Terminal 1 – API Gateway (Port 8000)**

```bash
python -m uvicorn src.app:app --reload --port 8000
```

**Terminal 2 – User Service (Port 8001)**

```bash
python -m uvicorn src.services.user_service.app:app --reload --port 8001
```

**Terminal 3 – Product Service (Port 8002)**

```bash
python -m uvicorn src.services.product_service.app:app --reload --port 8002
```

**Terminal 4 – Order Service (Port 8003)**

```bash
python -m uvicorn src.services.order_service.app:app --reload --port 8003
```

Once the applications are running, access the API Gateway's Swagger UI:

http://127.0.0.1:8000/docs

The Gateway and backend services also provide health-check endpoints to check their status.

## API Documentation

The project uses FastAPI's Swagger UI to provide interactive API documentation.

After starting the API Gateway, open:

http://127.0.0.1:8000/docs

The Gateway provides the following API routes:

### User Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/users/health` | Check User Service status |
| POST | `/api/users` | Register a user |
| POST | `/api/users/login` | Log in and receive an access token |
| GET | `/api/users/me` | Get the current user's details |
| GET | `/api/users` | Get the user list |
| GET | `/api/users/{user_id}` | Get a user by ID |
| PATCH | `/api/users/{user_id}` | Update user details |
| DELETE | `/api/users/{user_id}` | Delete a user |

### Product Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products/health` | Check Product Service status |
| GET | `/api/products` | Get all products |
| POST | `/api/products` | Create a product |
| GET | `/api/products/{product_id}` | Get a product by ID |
| PATCH | `/api/products/{product_id}` | Update product details |
| DELETE | `/api/products/{product_id}` | Delete a product |

### Order Routes

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/orders/health` | Check Order Service status |

The Order Service currently supports only its health-check endpoint. Order management features are under development.

### Gateway Health Check

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API Gateway status |

Protected User Service operations require a valid bearer token. Use the **Authorize** option in Swagger UI to provide the access token after logging in.

## Testing

The project includes automated tests for the API Gateway, User Service, and Product Service.

The tests use Python's `unittest` framework and FastAPI's `TestClient`. The service tests use separate in-memory SQLite databases to avoid changing the project's actual database files. Gateway tests use mocked service responses to test request forwarding without depending on running backend services.

### Test Files

| Test File | Description |
|---|---|
| `test_gateway.py` | Tests Gateway health checks, request forwarding, authorization header forwarding, and upstream error handling |
| `test_user_service.py` | Tests User Service health checks, user registration, duplicate username handling, and login |
| `test_product_service.py` | Tests Product Service health checks, product creation, cache clearing, product retrieval, and missing product handling |

### Running Tests

Run the following command from the project root directory:

```bash
python -m pytest -v
```

### Test Results

All 25 tests passed in the latest reported test run.

## Current Implementation Status

| Component | Status | Details |
|---|---|---|
| API Gateway | Completed | Handles client requests and forwards them to backend services |
| User Service | Completed | Supports registration, login, JWT authentication, and user operations |
| Product Service | Completed | Supports product CRUD operations and in-memory caching |
| Order Service | Under development | Currently provides only a health-check endpoint |
| Separate Databases | Partially completed | User and Product Services use separate SQLite databases |
| Logging | Implemented | Records application events in log files |
| Automated Testing | Completed | 25 tests passed in the latest reported test run |

The API Gateway, User Service, and Product Service have been implemented and tested. The Order Service is still under development and does not yet include order management operations or database integration.

## Limitations and Future Improvements

The project currently has the following limitations:

- **Order Service:** Order creation, viewing, updating, and deletion are not implemented yet.
- **Database Support:** Only the User Service and Product Service currently use their own SQLite databases.
- **Authentication and Access Control:** User authentication is implemented, but role-based access and administrator permissions are not available.
- **Caching:** The product cache is stored in application memory and is not shared between multiple running instances.
- **Testing:** The current tests cover important Gateway, User Service, and Product Service operations, but do not cover every possible case.

### Future Improvements

- Complete the Order Service with database support and order management operations.
- Add role-based access control for different types of users.
- Improve test coverage for error cases and authentication.
- Consider shared caching if the application needs to run across multiple instances.
- Add more monitoring and logging features.
- Consider using a database such as PostgreSQL when moving beyond the current local SQLite setup.

## Developer

**Antony John Robees A**

Python Developer | Backend Developer | Computer Science Graduate

**GitHub:** [AJRobees](https://github.com/AJRobees)

---

**Project:** Enterprise API Gateway  
**Specialization:** API Gateway and Microservices Architecture  
**Programming Language:** Python 3.12