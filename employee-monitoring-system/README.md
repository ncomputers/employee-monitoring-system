# Employee Monitoring System

A comprehensive employee monitoring solution with real-time tracking, policy management, and Windows agent integration.

## Project Structure

```
employee-monitoring-system/
├── backend/                 # FastAPI backend server
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   └── main.py
├── frontend/               # Web dashboard
│   ├── css/               # Stylesheets
│   ├── js/                # JavaScript files
│   ├── assets/            # Static assets
│   ├── pages/             # HTML pages
│   └── index.html
├── windows-agent/         # .NET Windows service
│   ├── src/
│   │   ├── Services/      # Agent services
│   │   ├── Models/        # Data models
│   │   ├── Utils/         # Utility classes
│   │   └── Configuration/ # Configuration files
│   └── EmployeeMonitoringAgent.csproj
├── database/              # Database files
│   ├── migrations/        # Database migrations
│   ├── seeds/            # Seed data
│   └── monitoring.db     # SQLite database
├── config/               # Configuration files
│   ├── policies/         # Policy definitions
│   └── categories/       # App categories
└── docs/                 # Documentation
```

## Features

- **Real-time Monitoring**: Live dashboard with WebSocket communication
- **Policy Management**: One agent per policy system
- **Agent Grouping**: Organize agents into groups
- **Windows Service**: .NET agent running as Windows service
- **JWT Authentication**: Secure API access
- **SQLite Database**: Lightweight database solution
- **WebSocket Communication**: Real-time data updates

## Setup Instructions

### Prerequisites

- Python 3.8+
- .NET 6.0+
- Node.js (for frontend development)

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the server:
   ```bash
   python main.py
   ```

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Open `index.html` in a web browser or serve with a local server

### Windows Agent Setup

1. Navigate to the windows-agent directory:
   ```bash
   cd windows-agent
   ```

2. Restore packages:
   ```bash
   dotnet restore
   ```

3. Build the project:
   ```bash
   dotnet build
   ```

4. Install as Windows service:
   ```bash
   sc create "EmployeeMonitoringAgent" binPath="path\to\EmployeeMonitoringAgent.exe"
   ```

### Database Setup

The SQLite database will be created automatically on first run. Initial data can be seeded using the scripts in the `database/seeds/` directory.

## Configuration

- Backend configuration: `backend/app/core/config.py`
- Agent configuration: `windows-agent/src/Configuration/appsettings.json`
- Policy definitions: `config/policies/`
- App categories: `config/categories/`

## API Endpoints

- `POST /api/auth/login` - User authentication
- `GET /api/agents` - List all agents
- `POST /api/agents` - Register new agent
- `GET /api/policies` - List policies
- `POST /api/policies` - Create policy
- `WebSocket /ws` - Real-time monitoring data

## Security

- JWT token-based authentication
- Encrypted communication between agent and server
- Policy-based access control
- Secure WebSocket connections

## License

This project is licensed under the MIT License.
