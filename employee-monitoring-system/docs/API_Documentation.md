# Employee Monitoring System API Documentation

## Overview

The Employee Monitoring System provides a RESTful API for managing agents, policies, and monitoring data. The API is built with FastAPI and uses JWT authentication.

## Base URL

```
http://localhost:8000
```

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your-jwt-token>
```

## Endpoints

### Authentication

#### POST /api/auth/login
Login to get an access token.

**Request Body:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

#### POST /api/auth/register
Register a new user.

**Request Body:**
```json
{
  "username": "string",
  "email": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "id": 1,
  "username": "string",
  "email": "string",
  "is_active": true,
  "is_admin": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Agents

#### GET /api/agents
Get all agents.

**Query Parameters:**
- `skip` (int, optional): Number of records to skip (default: 0)
- `limit` (int, optional): Maximum number of records to return (default: 100)

**Response:**
```json
[
  {
    "id": 1,
    "agent_id": "string",
    "name": "string",
    "computer_name": "string",
    "ip_address": "string",
    "mac_address": "string",
    "os_version": "string",
    "is_active": true,
    "last_heartbeat": "2024-01-01T00:00:00Z",
    "policy_id": 1,
    "group_id": 1,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

#### GET /api/agents/{agent_id}
Get a specific agent by ID.

**Response:**
```json
{
  "id": 1,
  "agent_id": "string",
  "name": "string",
  "computer_name": "string",
  "ip_address": "string",
  "mac_address": "string",
  "os_version": "string",
  "is_active": true,
  "last_heartbeat": "2024-01-01T00:00:00Z",
  "policy_id": 1,
  "group_id": 1,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### POST /api/agents
Create a new agent.

**Request Body:**
```json
{
  "agent_id": "string",
  "name": "string",
  "computer_name": "string",
  "ip_address": "string",
  "mac_address": "string",
  "os_version": "string",
  "policy_id": 1,
  "group_id": 1
}
```

#### PUT /api/agents/{agent_id}
Update an existing agent.

**Request Body:**
```json
{
  "name": "string",
  "policy_id": 1,
  "group_id": 1,
  "is_active": true
}
```

#### DELETE /api/agents/{agent_id}
Delete an agent.

### Policies

#### GET /api/policies
Get all policies.

**Response:**
```json
[
  {
    "id": 1,
    "name": "string",
    "description": "string",
    "is_active": true,
    "track_applications": true,
    "track_websites": true,
    "track_keystrokes": false,
    "track_screenshots": false,
    "track_file_access": false,
    "allowed_applications": ["string"],
    "blocked_applications": ["string"],
    "allowed_websites": ["string"],
    "blocked_websites": ["string"],
    "work_hours_start": "09:00",
    "work_hours_end": "17:00",
    "work_days": [1, 2, 3, 4, 5],
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

#### POST /api/policies
Create a new policy.

#### PUT /api/policies/{policy_id}
Update an existing policy.

#### DELETE /api/policies/{policy_id}
Delete a policy.

### Monitoring Data

#### GET /api/monitoring/data/{agent_id}
Get monitoring data for a specific agent.

**Query Parameters:**
- `hours` (int, optional): Number of hours to look back (default: 24)
- `data_type` (string, optional): Filter by data type

**Response:**
```json
[
  {
    "id": 1,
    "agent_id": 1,
    "data_type": "application",
    "data": {
      "name": "chrome",
      "title": "Google Chrome",
      "start_time": "2024-01-01 09:00:00",
      "memory_usage": 1048576
    },
    "timestamp": "2024-01-01T00:00:00Z"
  }
]
```

#### GET /api/monitoring/stats/{agent_id}
Get statistics for a specific agent.

**Response:**
```json
{
  "agent_id": 1,
  "period": "24_hours",
  "stats": {
    "application": 150,
    "website": 75,
    "keystroke": 0,
    "screenshot": 0
  },
  "last_heartbeat": "2024-01-01T00:00:00Z"
}
```

#### POST /api/monitoring/data
Create new monitoring data.

**Request Body:**
```json
{
  "agent_id": 1,
  "data_type": "application",
  "data": {
    "name": "chrome",
    "title": "Google Chrome",
    "start_time": "2024-01-01 09:00:00",
    "memory_usage": 1048576
  }
}
```

## WebSocket

### Connection
Connect to the WebSocket endpoint for real-time updates:

```
ws://localhost:8000/ws
```

### Message Types

#### Agent Heartbeat
```json
{
  "type": "agent_heartbeat",
  "agent_id": "string",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

#### Monitoring Data
```json
{
  "type": "monitoring_data",
  "agent_id": "string",
  "data": [
    {
      "data_type": "application",
      "data": {
        "name": "chrome",
        "title": "Google Chrome"
      },
      "timestamp": "2024-01-01T00:00:00Z"
    }
  ]
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "detail": "Validation error message"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting

The API implements rate limiting to prevent abuse. Current limits:
- 100 requests per minute per IP
- 1000 requests per hour per user

## Data Types

### Application Data
```json
{
  "name": "string",
  "title": "string",
  "start_time": "string",
  "memory_usage": "number"
}
```

### Website Data
```json
{
  "browser": "string",
  "title": "string",
  "url": "string"
}
```

### Keystroke Data
```json
{
  "keys": "string",
  "application": "string",
  "timestamp": "string"
}
```

### Screenshot Data
```json
{
  "image_data": "base64_string",
  "timestamp": "string"
}
```
