# API Documentation

## 1. Introduction

This document describes the API endpoints available through the Enterprise API Gateway.

The Gateway provides a single entry point for accessing the User Service, Product Service, and Order Service.

The API is built using FastAPI and supports JSON requests and responses.

**Base URL:**

```text
http://127.0.0.1:8000
```

**Swagger UI:**

```text
http://127.0.0.1:8000/docs
```

## 2. API Gateway

The API Gateway provides its own health-check endpoint.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check Gateway status |

### Example Response

```json
{
    "Endpoint": "Gateway",
    "status": "Healthy"
}
```

## 3. User Service APIs

The User Service handles user registration, login, authentication, and account operations.

### 3.1 User Health Check

**Endpoint:** `GET /api/users/health`

Checks whether the User Service is responding.

**Authentication:** Not required.

### 3.2 Register User

**Endpoint:** `POST /api/users`

Creates a new user account.

**Authentication:** Not required.

**Request Body:**

```json
{
    "username": "testuser",
    "email": "test@example.com",
    "full_name": "Test User",
    "password": "secure-password"
}
```

**Field Details:**

| Field | Type | Validation |
|---|---|---|
| username | String | Required, 1–20 characters |
| email | String | Required, 1–50 characters |
| full_name | String | Required, maximum 100 characters |
| password | String | Required, minimum 8 characters |

**Success Response:** `201 Created`

The response contains the new user's details, including their user ID and creation date. The password is not returned.

**Possible Errors:**

- `409 Conflict` – Username or email already exists.
- `422 Unprocessable Entity` – Request data does not pass validation.

### 3.3 User Login

**Endpoint:** `POST /api/users/login`

Checks the user's login details and returns a JWT access token.

**Authentication:** Not required.

**Request Body:**

```json
{
    "username": "testuser",
    "password": "secure-password"
}
```

**Success Response:** `200 OK`

```json
{
    "access_token": "your-access-token",
    "token_type": "bearer"
}
```

**Possible Errors:**

- `401 Unauthorized` – Invalid username or password.
- `422 Unprocessable Entity` – Request data does not pass validation.

### 3.4 Get Current User

**Endpoint:** `GET /api/users/me`

Returns the details of the currently authenticated user.

**Authentication:** Required.

**Success Response:** `200 OK`

Returns the authenticated user's details.

**Possible Errors:**

- `401 Unauthorized` – Missing or invalid access token.

### 3.5 Get All Users

**Endpoint:** `GET /api/users`

Returns the list of registered users.

**Authentication:** Required.

**Success Response:** `200 OK`

Returns a list of user records.

### 3.6 Get User by ID

**Endpoint:** `GET /api/users/{user_id}`

Returns the details of a user using their user ID.

**Authentication:** Required.

**Path Parameter:**

| Parameter | Type | Description |
|---|---|---|
| user_id | Integer | ID of the requested user |

**Success Response:** `200 OK`

Returns the requested user details.

**Possible Errors:**

- `401 Unauthorized` – Missing or invalid access token.
- `404 Not Found` – User does not exist.

### 3.7 Update User

**Endpoint:** `PATCH /api/users/{user_id}`

Updates the username or full name of the authenticated user's account.

**Authentication:** Required.

**Path Parameter:**

| Parameter | Type | Description |
|---|---|---|
| user_id | Integer | ID of the user to update |

**Request Body:**

```json
{
    "full_name": "Updated Name"
}
```

Both `username` and `full_name` are optional. Only the supplied fields are updated.

**Success Response:** `200 OK`

Returns the updated user details.

**Possible Errors:**

- `401 Unauthorized` – Missing or invalid access token.
- `403 Forbidden` – Attempt to update another user's account.
- `404 Not Found` – User does not exist.
- `409 Conflict` – Updated username already exists.

### 3.8 Delete User

**Endpoint:** `DELETE /api/users/{user_id}`

Deletes the authenticated user's account.

**Authentication:** Required.

**Path Parameter:**

| Parameter | Type | Description |
|---|---|---|
| user_id | Integer | ID of the user to delete |

**Success Response:** `204 No Content`

No response body is returned.

**Possible Errors:**

- `401 Unauthorized` – Missing or invalid access token.
- `403 Forbidden` – Attempt to delete another user's account.
- `404 Not Found` – User does not exist.

## 4. Product Service APIs

The Product Service handles product creation, retrieval, updating, and deletion.

### 4.1 Product Health Check

**Endpoint:** `GET /api/products/health`

Checks whether the Product Service is responding.

**Authentication:** Not required.

### 4.2 Create Product

**Endpoint:** `POST /api/products`

Creates a new product.

**Authentication:** Not required.

**Request Body:**

```json
{
    "name": "Keyboard",
    "category": "Electronics",
    "price": 50,
    "stock": 10
}
```

**Field Details:**

| Field | Type | Validation |
|---|---|---|
| name | String | Required, 1–100 characters |
| category | String | Required, 1–100 characters |
| price | Integer | Required, greater than 0 |
| stock | Integer | Required, 0 or greater |

**Success Response:** `201 Created`

Returns the created product details, including its product ID and stocked date.

### 4.3 Get All Products

**Endpoint:** `GET /api/products`

Returns all available product records.

**Authentication:** Not required.

**Success Response:** `200 OK`

Returns a list of products.

### 4.4 Get Product by ID

**Endpoint:** `GET /api/products/{product_id}`

Returns a product using its product ID.

**Authentication:** Not required.

**Path Parameter:**

| Parameter | Type | Description |
|---|---|---|
| product_id | Integer | ID of the requested product |

**Success Response:** `200 OK`

Returns the requested product details.

**Possible Errors:**

- `404 Not Found` – Product does not exist.

### 4.5 Update Product

**Endpoint:** `PATCH /api/products/{product_id}`

Updates the details of an existing product.

**Authentication:** Not required.

**Path Parameter:**

| Parameter | Type | Description |
|---|---|---|
| product_id | Integer | ID of the product to update |

**Request Body Example:**

```json
{
    "stock": 8
}
```

All product fields are optional in an update request. Only the supplied fields are updated.

**Success Response:** `200 OK`

Returns the updated product details.

**Possible Errors:**

- `404 Not Found` – Product does not exist.
- `422 Unprocessable Entity` – Request data does not pass validation.

### 4.6 Delete Product

**Endpoint:** `DELETE /api/products/{product_id}`

Deletes an existing product.

**Authentication:** Not required.

**Path Parameter:**

| Parameter | Type | Description |
|---|---|---|
| product_id | Integer | ID of the product to delete |

**Success Response:** `204 No Content`

No response body is returned.

**Possible Errors:**

- `404 Not Found` – Product does not exist.

## 5. Order Service API

The Order Service is currently under development. Only its health-check endpoint is available.

### 5.1 Order Health Check

**Endpoint:** `GET /api/orders/health`

Checks whether the Order Service is responding.

**Authentication:** Not required.

**Success Response:** `200 OK`

```json
{
    "service": "order-service",
    "status": "healthy"
}
```

Order creation, retrieval, updating, and deletion are not implemented yet.

## 6. Authentication Guide

The User Service uses JWT bearer authentication for protected user endpoints.

Follow these steps:

1. Register a user using `POST /api/users`.
2. Log in using `POST /api/users/login`.
3. Copy the returned `access_token`.
4. Open the Swagger UI at `http://127.0.0.1:8000/docs`.
5. Click the **Authorize** option.
6. Enter the access token in the bearer authentication field.
7. Confirm authorization and use the protected User Service endpoints.

The access token is valid for 30 minutes.

## 7. HTTP Status Codes

The following status codes may be returned by the API:

| Status Code | Meaning |
|---|---|
| 200 | Request completed successfully |
| 201 | Resource created successfully |
| 204 | Request completed without a response body |
| 401 | Authentication is required or credentials are invalid |
| 403 | Access to the requested operation is not allowed |
| 404 | Requested resource was not found |
| 409 | Resource already exists or conflicts with existing data |
| 422 | Request data failed validation |
| 503 | Backend service is unavailable |
| 504 | Backend service request timed out |

Some status codes apply only to specific endpoints or error conditions.

## 8. Notes

- All API requests and responses use JSON where a request or response body is required.
- The API Gateway forwards requests to the backend services.
- User authentication is handled by the User Service.
- Product endpoints do not currently require authentication.
- The Order Service is still under development.
- Additional API operations may be added as the project develops.