#!/usr/bin/env python3
"""
Project Structure Setup Script for Employee Monitoring System
Creates the complete folder structure and initial files for Sprint 1
"""

import os
import json
from pathlib import Path

def create_directory_structure():
    """Create the complete project directory structure"""
    
    # Main project directories
    directories = [
        "employee-monitoring-system",
        "employee-monitoring-system/backend",
        "employee-monitoring-system/backend/app",
        "employee-monitoring-system/backend/app/models",
        "employee-monitoring-system/backend/app/routes",
        "employee-monitoring-system/backend/app/services",
        "employee-monitoring-system/backend/app/utils",
        "employee-monitoring-system/frontend",
        "employee-monitoring-system/frontend/css",
        "employee-monitoring-system/frontend/js",
        "employee-monitoring-system/frontend/assets",
        "employee-monitoring-system/agent",
        "employee-monitoring-system/agent/EmployeeMonitoringAgent",
        "employee-monitoring-system/agent/EmployeeMonitoringAgent/Services",
        "employee-monitoring-system/agent/EmployeeMonitoringAgent/Models",
        "employee-monitoring-system/agent/EmployeeMonitoringAgent/Utils",
        "employee-monitoring-system/agent/EmployeeMonitoringAgent.Installer",
        "employee-monitoring-system/database",
        "employee-monitoring-system/docs",
        "employee-monitoring-system/scripts",
        "employee-monitoring-system/tests",
        "employee-monitoring-system/tests/backend",
        "employee-monitoring-system/tests/frontend",
        "employee-monitoring-system/tests/agent"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

def create_backend_files():
    """Create backend FastAPI files"""
    
    # requirements.txt
    requirements = """fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.12.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
python-dotenv==1.0.0
pydantic==2.5.0
pydantic-settings==2.1.0
"""
    
    with open("employee-monitoring-system/backend/requirements.txt", "w") as f:
        f.write(requirements)
    
    # main.py
    main_py = """from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, agents, dashboard
from app.config import settings

app = FastAPI(
    title="Employee Monitoring System API",
    description="Backend API for employee monitoring and management",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(agents.router, prefix="/agents", tags=["agents"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])

@app.get("/")
async def root():
    return {"message": "Employee Monitoring System API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "employee-monitoring-api"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
"""
    
    with open("employee-monitoring-system/backend/app/main.py", "w") as f:
        f.write(main_py)
    
    # config.py
    config_py = """from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./database/employee_monitoring.db"
    
    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Agent
    AGENT_HEARTBEAT_INTERVAL: int = 30  # seconds
    AGENT_TIMEOUT: int = 120  # seconds
    
    class Config:
        env_file = ".env"

settings = Settings()
"""
    
    with open("employee-monitoring-system/backend/app/config.py", "w") as f:
        f.write(config_py)
    
    # __init__.py files
    init_files = [
        "employee-monitoring-system/backend/app/__init__.py",
        "employee-monitoring-system/backend/app/models/__init__.py",
        "employee-monitoring-system/backend/app/routes/__init__.py",
        "employee-monitoring-system/backend/app/services/__init__.py",
        "employee-monitoring-system/backend/app/utils/__init__.py"
    ]
    
    for init_file in init_files:
        with open(init_file, "w") as f:
            f.write("")

def create_frontend_files():
    """Create frontend HTML/CSS/JS files"""
    
    # index.html
    index_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Employee Monitoring System</title>
    <link rel="stylesheet" href="css/main.css">
    <link rel="stylesheet" href="css/components.css">
</head>
<body>
    <div id="app">
        <div id="login-container" class="login-container">
            <div class="login-form">
                <h1>Employee Monitoring System</h1>
                <form id="loginForm">
                    <div class="form-group">
                        <label for="email">Email</label>
                        <input type="email" id="email" name="email" required>
                    </div>
                    <div class="form-group">
                        <label for="password">Password</label>
                        <input type="password" id="password" name="password" required>
                    </div>
                    <button type="submit" class="btn btn-primary">Login</button>
                </form>
                <div id="loginError" class="error-message"></div>
            </div>
        </div>
        
        <div id="dashboard-container" class="dashboard-container" style="display: none;">
            <header class="dashboard-header">
                <h1>Employee Monitoring Dashboard</h1>
                <div class="user-info">
                    <span id="userEmail"></span>
                    <button id="logoutBtn" class="btn btn-secondary">Logout</button>
                </div>
            </header>
            
            <nav class="dashboard-nav">
                <ul>
                    <li><a href="#overview" class="nav-link active">Overview</a></li>
                    <li><a href="#agents" class="nav-link">Agents</a></li>
                    <li><a href="#employees" class="nav-link">Employees</a></li>
                    <li><a href="#activities" class="nav-link">Activities</a></li>
                    <li><a href="#policies" class="nav-link">Policies</a></li>
                </ul>
            </nav>
            
            <main class="dashboard-main">
                <div id="overview" class="dashboard-section">
                    <h2>System Overview</h2>
                    <div class="stats-grid">
                        <div class="stat-card">
                            <h3>Total Agents</h3>
                            <span id="totalAgents" class="stat-number">0</span>
                        </div>
                        <div class="stat-card">
                            <h3>Active Agents</h3>
                            <span id="activeAgents" class="stat-number">0</span>
                        </div>
                        <div class="stat-card">
                            <h3>Total Employees</h3>
                            <span id="totalEmployees" class="stat-number">0</span>
                        </div>
                        <div class="stat-card">
                            <h3>Activities Today</h3>
                            <span id="activitiesToday" class="stat-number">0</span>
                        </div>
                    </div>
                </div>
                
                <div id="agents" class="dashboard-section" style="display: none;">
                    <h2>Agent Management</h2>
                    <div class="agents-list" id="agentsList">
                        <!-- Agent list will be populated here -->
                    </div>
                </div>
            </main>
        </div>
    </div>
    
    <script src="js/api.js"></script>
    <script src="js/auth.js"></script>
    <script src="js/main.js"></script>
</body>
</html>
"""
    
    with open("employee-monitoring-system/frontend/index.html", "w") as f:
        f.write(index_html)
    
    # main.css
    main_css = """/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f5f5f5;
}

/* Login styles */
.login-container {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 100vh;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-form {
    background: white;
    padding: 2rem;
    border-radius: 10px;
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
    width: 100%;
    max-width: 400px;
}

.login-form h1 {
    text-align: center;
    margin-bottom: 2rem;
    color: #333;
}

.form-group {
    margin-bottom: 1.5rem;
}

.form-group label {
    display: block;
    margin-bottom: 0.5rem;
    font-weight: 500;
    color: #555;
}

.form-group input {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ddd;
    border-radius: 5px;
    font-size: 1rem;
    transition: border-color 0.3s;
}

.form-group input:focus {
    outline: none;
    border-color: #667eea;
}

/* Button styles */
.btn {
    padding: 0.75rem 1.5rem;
    border: none;
    border-radius: 5px;
    font-size: 1rem;
    cursor: pointer;
    transition: all 0.3s;
    text-decoration: none;
    display: inline-block;
    text-align: center;
}

.btn-primary {
    background-color: #667eea;
    color: white;
    width: 100%;
}

.btn-primary:hover {
    background-color: #5a6fd8;
}

.btn-secondary {
    background-color: #6c757d;
    color: white;
}

.btn-secondary:hover {
    background-color: #5a6268;
}

/* Dashboard styles */
.dashboard-container {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}

.dashboard-header {
    background: white;
    padding: 1rem 2rem;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.dashboard-header h1 {
    color: #333;
}

.user-info {
    display: flex;
    align-items: center;
    gap: 1rem;
}

.dashboard-nav {
    background: #2c3e50;
    padding: 0;
}

.dashboard-nav ul {
    list-style: none;
    display: flex;
    margin: 0;
    padding: 0;
}

.dashboard-nav li {
    margin: 0;
}

.nav-link {
    display: block;
    padding: 1rem 2rem;
    color: #ecf0f1;
    text-decoration: none;
    transition: background-color 0.3s;
}

.nav-link:hover,
.nav-link.active {
    background-color: #34495e;
}

.dashboard-main {
    flex: 1;
    padding: 2rem;
}

.dashboard-section {
    background: white;
    padding: 2rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    margin-bottom: 2rem;
}

.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 1.5rem;
    margin-top: 1rem;
}

.stat-card {
    background: #f8f9fa;
    padding: 1.5rem;
    border-radius: 8px;
    text-align: center;
    border-left: 4px solid #667eea;
}

.stat-card h3 {
    color: #666;
    margin-bottom: 0.5rem;
    font-size: 0.9rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.stat-number {
    font-size: 2rem;
    font-weight: bold;
    color: #333;
}

/* Error message */
.error-message {
    color: #e74c3c;
    margin-top: 1rem;
    text-align: center;
    display: none;
}

.error-message.show {
    display: block;
}

/* Responsive design */
@media (max-width: 768px) {
    .dashboard-header {
        flex-direction: column;
        gap: 1rem;
    }
    
    .dashboard-nav ul {
        flex-direction: column;
    }
    
    .stats-grid {
        grid-template-columns: 1fr;
    }
}
"""
    
    with open("employee-monitoring-system/frontend/css/main.css", "w") as f:
        f.write(main_css)

def create_agent_files():
    """Create .NET agent files"""
    
    # EmployeeMonitoringAgent.csproj
    csproj = """<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <OutputType>Exe</OutputType>
    <TargetFramework>net6.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <PublishSingleFile>true</PublishSingleFile>
    <SelfContained>true</SelfContained>
    <RuntimeIdentifier>win-x64</RuntimeIdentifier>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.Extensions.Hosting" Version="7.0.1" />
    <PackageReference Include="Microsoft.Extensions.Configuration" Version="7.0.0" />
    <PackageReference Include="Microsoft.Extensions.Configuration.Json" Version="7.0.0" />
    <PackageReference Include="System.Net.Http" Version="4.3.4" />
    <PackageReference Include="Newtonsoft.Json" Version="13.0.3" />
  </ItemGroup>

</Project>
"""
    
    with open("employee-monitoring-system/agent/EmployeeMonitoringAgent/EmployeeMonitoringAgent.csproj", "w") as f:
        f.write(csproj)
    
    # Program.cs
    program_cs = """using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Configuration;
using EmployeeMonitoringAgent.Services;

namespace EmployeeMonitoringAgent
{
    public class Program
    {
        public static void Main(string[] args)
        {
            CreateHostBuilder(args).Build().Run();
        }

        public static IHostBuilder CreateHostBuilder(string[] args) =>
            Host.CreateDefaultBuilder(args)
                .ConfigureAppConfiguration((context, config) =>
                {
                    config.AddJsonFile("appsettings.json", optional: false, reloadOnChange: true);
                })
                .ConfigureServices((context, services) =>
                {
                    services.AddSingleton<IAgentService, AgentService>();
                    services.AddHostedService<AgentWorker>();
                });
    }
}
"""
    
    with open("employee-monitoring-system/agent/EmployeeMonitoringAgent/Program.cs", "w") as f:
        f.write(program_cs)

def create_database_files():
    """Create database initialization files"""
    
    # database_init.sql
    db_init = """-- Employee Monitoring System Database Schema
-- SQLite Database Initialization Script

-- Employees table
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    department VARCHAR(50),
    status VARCHAR(20) DEFAULT 'active',
    password_hash VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id VARCHAR(50) UNIQUE NOT NULL,
    computer_name VARCHAR(100) NOT NULL,
    ip_address VARCHAR(45),
    status VARCHAR(20) DEFAULT 'offline',
    last_seen DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Activities table
CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id VARCHAR(50) NOT NULL,
    activity_type VARCHAR(50) NOT NULL,
    description TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id)
);

-- Policies table
CREATE TABLE IF NOT EXISTS policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    rules JSON,
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Groups table
CREATE TABLE IF NOT EXISTS groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Employee Groups junction table
CREATE TABLE IF NOT EXISTS employee_groups (
    employee_id INTEGER,
    group_id INTEGER,
    PRIMARY KEY (employee_id, group_id),
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (group_id) REFERENCES groups(id)
);

-- Sessions table
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    token VARCHAR(500) UNIQUE NOT NULL,
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES employees(id)
);

-- Insert sample data
INSERT OR IGNORE INTO employees (name, email, department, password_hash) VALUES
('Admin User', 'admin@company.com', 'IT', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'), -- password: admin123
('John Doe', 'john.doe@company.com', 'Sales', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'),
('Jane Smith', 'jane.smith@company.com', 'Marketing', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i');

INSERT OR IGNORE INTO groups (name, description) VALUES
('IT Department', 'Information Technology team'),
('Sales Team', 'Sales and customer relations'),
('Management', 'Senior management team');

INSERT OR IGNORE INTO policies (name, description, rules) VALUES
('Screen Monitoring', 'Monitor screen activity during work hours', '{"enabled": true, "interval": 30}'),
('Application Tracking', 'Track application usage', '{"enabled": true, "blocked_apps": []}'),
('Internet Monitoring', 'Monitor internet usage', '{"enabled": true, "blocked_sites": []}');

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);
CREATE INDEX IF NOT EXISTS idx_activities_timestamp ON activities(timestamp);
CREATE INDEX IF NOT EXISTS idx_sessions_token ON sessions(token);
CREATE INDEX IF NOT EXISTS idx_sessions_expires ON sessions(expires_at);
"""
    
    with open("employee-monitoring-system/database/init.sql", "w") as f:
        f.write(db_init)

def create_configuration_files():
    """Create configuration and documentation files"""
    
    # .gitignore
    gitignore = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Database
*.db
*.sqlite
*.sqlite3

# Logs
*.log
logs/

# Environment variables
.env
.env.local
.env.production

# Node modules (if using npm)
node_modules/

# .NET
bin/
obj/
*.user
*.suo
*.cache
*.dll
*.exe

# Windows
Thumbs.db
ehthumbs.db
Desktop.ini
"""
    
    with open("employee-monitoring-system/.gitignore", "w") as f:
        f.write(gitignore)
    
    # README.md
    readme = """# Employee Monitoring System

A comprehensive employee monitoring solution with real-time activity tracking, policy enforcement, and administrative dashboard.

## Project Structure

```
employee-monitoring-system/
├── backend/                 # FastAPI backend application
├── frontend/               # HTML/CSS/JS dashboard
├── agent/                  # .NET Windows monitoring agent
├── database/               # SQLite database files
├── docs/                   # Documentation
├── scripts/                # Utility scripts
└── tests/                  # Test files
```

## Quick Start

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install -r requirements.txt
python app/main.py
```

### Frontend Setup
```bash
cd frontend
# Open index.html in a web browser
# Or serve with a local server:
python -m http.server 8000
```

### Agent Setup
```bash
cd agent/EmployeeMonitoringAgent
dotnet restore
dotnet build
dotnet run
```

## Features

- **Real-time Monitoring**: Track employee activities in real-time
- **Policy Enforcement**: Implement and enforce company policies
- **Dashboard**: Comprehensive administrative dashboard
- **Agent Management**: Register and manage monitoring agents
- **Authentication**: Secure JWT-based authentication
- **Responsive Design**: Works on desktop and mobile devices

## API Documentation

The API will be available at `http://localhost:8000` when the backend is running.

### Authentication Endpoints
- `POST /auth/login` - User login
- `POST /auth/logout` - User logout
- `POST /auth/refresh` - Refresh JWT token

### Agent Endpoints
- `POST /agents/register` - Register new agent
- `POST /agents/heartbeat` - Agent heartbeat
- `GET /agents` - List all agents

### Dashboard Endpoints
- `GET /dashboard/overview` - System overview statistics
- `GET /dashboard/activities` - Recent activities

## Development

This project is currently in Sprint 1 - Foundation & Setup phase.

### Sprint 1 Goals
- [x] Project structure setup
- [x] Database design and implementation
- [x] Basic authentication system
- [x] Agent registration system
- [x] Basic dashboard UI

## License

This project is proprietary software. All rights reserved.
"""
    
    with open("employee-monitoring-system/README.md", "w") as f:
        f.write(readme)

def main():
    """Main function to set up the project structure"""
    print("Setting up Employee Monitoring System project structure...")
    
    create_directory_structure()
    create_backend_files()
    create_frontend_files()
    create_agent_files()
    create_database_files()
    create_configuration_files()
    
    print("\nProject structure created successfully!")
    print("\nNext steps:")
    print("1. Navigate to the project directory: cd employee-monitoring-system")
    print("2. Set up the backend: cd backend && pip install -r requirements.txt")
    print("3. Initialize the database: python scripts/init_db.py")
    print("4. Start the backend: python app/main.py")
    print("5. Open frontend/index.html in a web browser")

if __name__ == "__main__":
    main()
