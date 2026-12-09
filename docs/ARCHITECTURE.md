# System Architecture

## 1. Introduction

The Enterprise API Gateway project follows a microservices-based architecture. The application is divided into separate services, with the API Gateway acting as the main entry point for client requests.

Each backend service handles its own operations. The Gateway receives client requests and forwards them to the required service using HTTPX.

The project currently contains three backend services: User Service, Product Service, and Order Service. The Order Service is still under development.

## 2. Architecture Diagram

The following diagram shows the main components of the application and how they communicate.

![Project Architecture](image/Project%20Architectures.jpg)

## 3. Main Components

### 3.1 API Gateway

**Port:** 8000

The API Gateway is the main entry point for client requests.

Responsibilities:

- Receives requests from clients.
- Provides separate API routes for users, products, and orders.
- Forwards requests to the required backend service.
- Passes authorization headers to the User Service when provided.
- Returns backend service responses to the client.
- Handles connection errors and request timeouts.

The Gateway uses HTTPX for communication with backend services.

### 3.2 User Service

**Port:** 8001

The User Service handles user-related operations.

Responsibilities:

- User registration.
- User login.
- Password hashing and verification.
- JWT token creation and verification.
- Retrieving user information.
- Updating and deleting user accounts.

The service uses its own SQLite database named `users.db`.

### 3.3 Product Service

**Port:** 8002

The Product Service handles product-related operations.

Responsibilities:

- Creating products.
- Retrieving all products.
- Retrieving a product by ID.
- Updating product information.
- Deleting products.
- Caching product data to reduce repeated database queries.

The service uses its own SQLite database named `products.db`.

### 3.4 Order Service

**Port:** 8003

The Order Service is currently under development.

At present, it provides a health-check endpoint. Order management operations and database integration have not yet been implemented.

## 4. Request Flow

The application follows this request flow:

1. The client sends an API request to the API Gateway.
2. The Gateway identifies the required route.
3. The Gateway forwards the request to the corresponding backend service using HTTPX.
4. The backend service processes the request.
5. The service sends its response back to the Gateway.
6. The Gateway returns the response to the client.

For example, when a client requests product details, the Gateway forwards the request to the Product Service. The Product Service checks its cache and database as required, then returns the result.

## 5. Database Design

Each implemented backend service manages its own database.

| Service | Database | Purpose |
|---|---|---|
| User Service | `users.db` | Stores user account information |
| Product Service | `products.db` | Stores product information |
| Order Service | Not connected | Database integration is not implemented yet |

The project uses SQLite with SQLAlchemy for database operations.

Asynchronous database access is handled using `aiosqlite` and SQLAlchemy's asynchronous features.

## 6. Authentication and Security

The User Service handles user authentication.

The authentication process works as follows:

1. A user registers with a username, email, full name, and password.
2. The password is hashed before it is stored in the database.
3. The user logs in using their username and password.
4. The service verifies the supplied password.
5. If the credentials are valid, the service creates a JWT access token.
6. The client sends the token in the Authorization header when accessing protected User Service operations.

The project uses:

- `pwdlib` for password hashing and verification.
- `PyJWT` for creating and verifying JWT tokens.
- Bearer token authentication for protected User Service routes.

The access token currently expires after 30 minutes.

## 7. Product Caching

The Product Service uses an in-memory cache to store product data temporarily.

The cache uses `cachetools.TTLCache` with the following settings:

| Setting | Value |
|---|---|
| Maximum cache entries | 1000 |
| Cache expiration time | 30 seconds |
| Cache access protection | Threading Lock |

When product data is requested, the service checks the cache first. If the data is not available in the cache, it retrieves the data from the database and stores it in the cache.

The cache is cleared after product creation, update, or deletion to prevent outdated product data from being returned.

The cache is stored in application memory and is not shared between separate application instances.

## 8. Logging

The project uses a shared logging configuration located in `src/configs/general_logger.py`.

Each application module can create a named logger using the shared `get_logger()` function.

Log files are stored in the project's `logs` directory.

The logs help record application events and errors during execution.

## 9. Current Architecture Status

| Component | Current Status |
|---|---|
| API Gateway | Implemented |
| User Service | Implemented |
| Product Service | Implemented |
| Order Service | Under development |
| Separate User and Product databases | Implemented |
| JWT authentication | Implemented |
| Product caching | Implemented |
| Asynchronous database operations | Implemented |
| Centralized request forwarding | Implemented |

The current architecture provides a working API Gateway with User and Product services. The Order Service is planned for further development.