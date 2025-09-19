# Detailed Task Breakdown - Sprint 1 Implementation

## Task 1: Database Schema Implementation
**Estimated Time**: 4 hours
**Priority**: High
**Dependencies**: None

### Implementation Steps:

#### Step 1.1: Review Current Schema (30 minutes)
- Examine `database/init.sql` for existing table definitions
- Compare with Sprint 1 requirements
- Identify missing tables or columns

#### Step 1.2: Update Database Schema (2 hours)
```sql
-- Update employees table
ALTER TABLE employees ADD COLUMN password_hash VARCHAR(255);
ALTER TABLE employees ADD COLUMN status VARCHAR(20) DEFAULT 'active';

-- Update agents table
ALTER TABLE agents ADD COLUMN last_seen DATETIME;
ALTER TABLE agents ADD COLUMN status VARCHAR(20) DEFAULT 'offline';

-- Add sessions table for JWT tokens
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    token VARCHAR(500) UNIQUE NOT NULL,
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES employees(id)
);

-- Add indexes for performance
CREATE INDEX idx_agents_status ON agents(status);
CREATE INDEX idx_activities_timestamp ON activities(timestamp);
CREATE INDEX idx_sessions_token ON sessions(token);
```

#### Step 1.3: Create Sample Data (1 hour)
```sql
-- Insert sample employees with hashed passwords
INSERT INTO employees (name, email, department, password_hash) VALUES
('Admin User', 'admin@company.com', 'IT', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i'),
('John Doe', 'john.doe@company.com', 'Sales', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.7K2i');

-- Insert sample agents
INSERT INTO agents (agent_id, computer_name, ip_address, status, last_seen) VALUES
('AGENT001', 'DESKTOP-ABC123', '192.168.1.100', 'online', datetime('now')),
('AGENT002', 'LAPTOP-XYZ789', '192.168.1.101', 'offline', datetime('now', '-2 hours'));
```

#### Step 1.4: Test Database Operations (30 minutes)
- Test table creation
- Verify sample data insertion
- Test basic queries

---

## Task 2: Backend Database Integration
**Estimated Time**: 6 hours
**Priority**: High
**Dependencies**: Task 1

### Implementation Steps:

#### Step 2.1: Update SQLAlchemy Models (2 hours)
Update `backend/app/models/user.py`:
```python
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    department = Column(String(50))
    status = Column(String(20), default='active')
    password_hash = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    sessions = relationship("Session", back_populates="employee")

class Session(Base):
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    token = Column(String(500), unique=True, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    employee = relationship("Employee", back_populates="sessions")
```

#### Step 2.2: Configure Database Connection (1 hour)
Update `backend/app/core/database.py`:
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./database/employee_monitoring.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

#### Step 2.3: Create Database Utilities (1 hour)
Create `backend/app/utils/database.py`:
```python
from sqlalchemy.orm import Session
from app.models.user import Employee, Session as UserSession
from datetime import datetime, timedelta
import secrets

def create_employee(db: Session, name: str, email: str, department: str, password_hash: str):
    db_employee = Employee(
        name=name,
        email=email,
        department=department,
        password_hash=password_hash
    )
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee

def get_employee_by_email(db: Session, email: str):
    return db.query(Employee).filter(Employee.email == email).first()

def create_session(db: Session, user_id: int, token: str, expires_at: datetime):
    db_session = UserSession(
        user_id=user_id,
        token=token,
        expires_at=expires_at
    )
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session
```

#### Step 2.4: Test Database Operations (2 hours)
- Test model creation and relationships
- Test CRUD operations
- Test database queries
- Verify data integrity

---

## Task 3: JWT Authentication Implementation
**Estimated Time**: 8 hours
**Priority**: High
**Dependencies**: Task 2

### Implementation Steps:

#### Step 3.1: Install Dependencies (30 minutes)
Update `backend/requirements.txt`:
```
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
```

#### Step 3.2: Create JWT Utilities (2 hours)
Create `backend/app/utils/jwt.py`:
```python
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None
```

#### Step 3.3: Update Configuration (30 minutes)
Update `backend/app/core/config.py`:
```python
from pydantic_settings import BaseSettings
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
    
    class Config:
        env_file = ".env"

settings = Settings()
```

#### Step 3.4: Implement Authentication Routes (3 hours)
Update `backend/app/api/auth.py`:
```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.user import Employee, Session as UserSession
from app.schemas.user import UserLogin, UserResponse, Token
from app.utils.jwt import verify_password, get_password_hash, create_access_token, verify_token

router = APIRouter()
security = HTTPBearer()

@router.post("/login", response_model=Token)
async def login(user_credentials: UserLogin, db: Session = Depends(get_db)):
    # Verify user credentials
    user = db.query(Employee).filter(Employee.email == user_credentials.email).first()
    
    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id}, 
        expires_delta=access_token_expires
    )
    
    # Store session in database
    expires_at = datetime.utcnow() + access_token_expires
    db_session = UserSession(
        user_id=user.id,
        token=access_token,
        expires_at=expires_at
    )
    db.add(db_session)
    db.commit()
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    # Remove session from database
    db.query(UserSession).filter(UserSession.token == credentials.credentials).delete()
    db.commit()
    
    return {"message": "Successfully logged out"}

@router.get("/me", response_model=UserResponse)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    # Verify token
    payload = verify_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Get user from database
    user = db.query(Employee).filter(Employee.email == payload["sub"]).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user
```

#### Step 3.5: Create Authentication Middleware (1 hour)
Create `backend/app/middleware/auth.py`:
```python
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import Session as UserSession
from app.utils.jwt import verify_token

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    # Check if session exists in database
    db_session = db.query(UserSession).filter(UserSession.token == credentials.credentials).first()
    
    if not db_session or db_session.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify JWT token
    payload = verify_token(credentials.credentials)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return payload
```

#### Step 3.6: Test Authentication (1 hour)
- Test login endpoint
- Test token validation
- Test protected routes
- Test logout functionality

---

## Task 4: Frontend Authentication
**Estimated Time**: 6 hours
**Priority**: High
**Dependencies**: Task 3

### Implementation Steps:

#### Step 4.1: Create API Client (2 hours)
Update `frontend/js/api.js`:
```javascript
class APIClient {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
        this.token = localStorage.getItem('auth_token');
    }

    setToken(token) {
        this.token = token;
        localStorage.setItem('auth_token', token);
    }

    removeToken() {
        this.token = null;
        localStorage.removeItem('auth_token');
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...(this.token && { 'Authorization': `Bearer ${this.token}` })
            },
            ...options
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                if (response.status === 401) {
                    this.removeToken();
                    window.location.href = '/login';
                }
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    async login(email, password) {
        return this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
    }

    async logout() {
        const result = await this.request('/auth/logout', {
            method: 'POST'
        });
        this.removeToken();
        return result;
    }

    async getCurrentUser() {
        return this.request('/auth/me');
    }
}

const apiClient = new APIClient();
```

#### Step 4.2: Implement Login Form (2 hours)
Update `frontend/js/auth.js`:
```javascript
class AuthManager {
    constructor() {
        this.apiClient = apiClient;
        this.currentUser = null;
        this.init();
    }

    init() {
        // Check if user is already logged in
        this.checkAuthStatus();
        
        // Set up login form
        this.setupLoginForm();
        
        // Set up logout button
        this.setupLogoutButton();
    }

    async checkAuthStatus() {
        if (this.apiClient.token) {
            try {
                this.currentUser = await this.apiClient.getCurrentUser();
                this.showDashboard();
            } catch (error) {
                console.error('Auth check failed:', error);
                this.showLogin();
            }
        } else {
            this.showLogin();
        }
    }

    setupLoginForm() {
        const loginForm = document.getElementById('loginForm');
        if (loginForm) {
            loginForm.addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.handleLogin(e);
            });
        }
    }

    async handleLogin(event) {
        const formData = new FormData(event.target);
        const email = formData.get('email');
        const password = formData.get('password');
        
        const errorElement = document.getElementById('loginError');
        
        try {
            const response = await this.apiClient.login(email, password);
            this.apiClient.setToken(response.access_token);
            this.currentUser = await this.apiClient.getCurrentUser();
            this.showDashboard();
        } catch (error) {
            console.error('Login failed:', error);
            if (errorElement) {
                errorElement.textContent = 'Invalid email or password';
                errorElement.classList.add('show');
            }
        }
    }

    setupLogoutButton() {
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', async () => {
                await this.handleLogout();
            });
        }
    }

    async handleLogout() {
        try {
            await this.apiClient.logout();
            this.currentUser = null;
            this.showLogin();
        } catch (error) {
            console.error('Logout failed:', error);
        }
    }

    showLogin() {
        const loginContainer = document.getElementById('login-container');
        const dashboardContainer = document.getElementById('dashboard-container');
        
        if (loginContainer) loginContainer.style.display = 'flex';
        if (dashboardContainer) dashboardContainer.style.display = 'none';
    }

    showDashboard() {
        const loginContainer = document.getElementById('login-container');
        const dashboardContainer = document.getElementById('dashboard-container');
        const userEmail = document.getElementById('userEmail');
        
        if (loginContainer) loginContainer.style.display = 'none';
        if (dashboardContainer) dashboardContainer.style.display = 'block';
        if (userEmail && this.currentUser) {
            userEmail.textContent = this.currentUser.email;
        }
    }
}

// Initialize auth manager when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new AuthManager();
});
```

#### Step 4.3: Update Dashboard Layout (1 hour)
Update `frontend/index.html` to include proper authentication elements:
```html
<!-- Add to dashboard header -->
<div class="user-info">
    <span id="userEmail"></span>
    <button id="logoutBtn" class="btn btn-secondary">Logout</button>
</div>
```

#### Step 4.4: Test Frontend Authentication (1 hour)
- Test login form submission
- Test token storage and retrieval
- Test logout functionality
- Test protected route access

---

## Task 5: Agent Registration System
**Estimated Time**: 8 hours
**Priority**: Medium
**Dependencies**: Task 2

### Implementation Steps:

#### Step 5.1: Create Agent Registration API (3 hours)
Update `backend/app/api/agents.py`:
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.database import get_db
from app.models.agent import Agent
from app.schemas.agent import AgentRegistration, AgentResponse, AgentHeartbeat

router = APIRouter()

@router.post("/register", response_model=AgentResponse)
async def register_agent(agent_data: AgentRegistration, db: Session = Depends(get_db)):
    # Check if agent already exists
    existing_agent = db.query(Agent).filter(Agent.agent_id == agent_data.agent_id).first()
    
    if existing_agent:
        # Update existing agent
        existing_agent.computer_name = agent_data.computer_name
        existing_agent.ip_address = agent_data.ip_address
        existing_agent.status = 'online'
        existing_agent.last_seen = datetime.utcnow()
        db.commit()
        db.refresh(existing_agent)
        return existing_agent
    
    # Create new agent
    db_agent = Agent(
        agent_id=agent_data.agent_id,
        computer_name=agent_data.computer_name,
        ip_address=agent_data.ip_address,
        status='online',
        last_seen=datetime.utcnow()
    )
    
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    
    return db_agent

@router.post("/heartbeat/{agent_id}")
async def agent_heartbeat(agent_id: str, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    agent.last_seen = datetime.utcnow()
    agent.status = 'online'
    db.commit()
    
    return {"status": "success", "message": "Heartbeat received"}

@router.get("/", response_model=list[AgentResponse])
async def list_agents(db: Session = Depends(get_db)):
    agents = db.query(Agent).all()
    return agents

@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    return agent
```

#### Step 5.2: Update Agent Models (1 hour)
Update `backend/app/models/agent.py`:
```python
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Agent(Base):
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(50), unique=True, nullable=False, index=True)
    computer_name = Column(String(100), nullable=False)
    ip_address = Column(String(45))
    status = Column(String(20), default='offline')
    last_seen = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
```

#### Step 5.3: Create Agent Schemas (1 hour)
Create `backend/app/schemas/agent.py`:
```python
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class AgentRegistration(BaseModel):
    agent_id: str
    computer_name: str
    ip_address: Optional[str] = None

class AgentResponse(BaseModel):
    id: int
    agent_id: str
    computer_name: str
    ip_address: Optional[str]
    status: str
    last_seen: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class AgentHeartbeat(BaseModel):
    agent_id: str
    status: str = "online"
```

#### Step 5.4: Implement .NET Agent Client (3 hours)
Update `windows-agent/Program.cs`:
```csharp
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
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
```

Create `windows-agent/src/Services/AgentService.cs`:
```csharp
using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using Microsoft.Extensions.Configuration;
using EmployeeMonitoringAgent.Models;

namespace EmployeeMonitoringAgent.Services
{
    public interface IAgentService
    {
        Task<bool> RegisterAsync();
        Task<bool> SendHeartbeatAsync();
    }

    public class AgentService : IAgentService
    {
        private readonly HttpClient _httpClient;
        private readonly IConfiguration _configuration;
        private readonly string _agentId;
        private readonly string _computerName;
        private readonly string _serverUrl;

        public AgentService(HttpClient httpClient, IConfiguration configuration)
        {
            _httpClient = httpClient;
            _configuration = configuration;
            _agentId = Environment.MachineName + "_" + Environment.UserName;
            _computerName = Environment.MachineName;
            _serverUrl = _configuration["ServerUrl"] ?? "http://localhost:8000";
        }

        public async Task<bool> RegisterAsync()
        {
            try
            {
                var registrationData = new AgentRegistration
                {
                    AgentId = _agentId,
                    ComputerName = _computerName,
                    IpAddress = GetLocalIPAddress()
                };

                var json = JsonSerializer.Serialize(registrationData);
                var content = new StringContent(json, Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync($"{_serverUrl}/agents/register", content);
                return response.IsSuccessStatusCode;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Registration failed: {ex.Message}");
                return false;
            }
        }

        public async Task<bool> SendHeartbeatAsync()
        {
            try
            {
                var response = await _httpClient.PostAsync($"{_serverUrl}/agents/heartbeat/{_agentId}", null);
                return response.IsSuccessStatusCode;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Heartbeat failed: {ex.Message}");
                return false;
            }
        }

        private string GetLocalIPAddress()
        {
            // Implementation to get local IP address
            return "127.0.0.1"; // Simplified for now
        }
    }
}
```

---

## Task 6: Dashboard UI Implementation
**Estimated Time**: 8 hours
**Priority**: Medium
**Dependencies**: Task 4

### Implementation Steps:

#### Step 6.1: Create Dashboard API Endpoints (2 hours)
Create `backend/app/api/dashboard.py`:
```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.agent import Agent
from app.models.user import Employee
from app.models.monitoring_data import Activity
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/overview")
async def get_overview(db: Session = Depends(get_db)):
    # Get total agents
    total_agents = db.query(Agent).count()
    
    # Get active agents (online in last 5 minutes)
    active_agents = db.query(Agent).filter(
        Agent.last_seen >= datetime.utcnow() - timedelta(minutes=5)
    ).count()
    
    # Get total employees
    total_employees = db.query(Employee).count()
    
    # Get activities today
    today = datetime.utcnow().date()
    activities_today = db.query(Activity).filter(
        Activity.timestamp >= today
    ).count()
    
    return {
        "total_agents": total_agents,
        "active_agents": active_agents,
        "total_employees": total_employees,
        "activities_today": activities_today
    }

@router.get("/agents")
async def get_agents(db: Session = Depends(get_db)):
    agents = db.query(Agent).all()
    return agents
```

#### Step 6.2: Update Dashboard JavaScript (3 hours)
Update `frontend/js/dashboard.js`:
```javascript
class DashboardManager {
    constructor() {
        this.apiClient = apiClient;
        this.init();
    }

    init() {
        this.loadOverview();
        this.loadAgents();
        this.setupNavigation();
        this.startRealTimeUpdates();
    }

    async loadOverview() {
        try {
            const overview = await this.apiClient.request('/dashboard/overview');
            
            document.getElementById('totalAgents').textContent = overview.total_agents;
            document.getElementById('activeAgents').textContent = overview.active_agents;
            document.getElementById('totalEmployees').textContent = overview.total_employees;
            document.getElementById('activitiesToday').textContent = overview.activities_today;
        } catch (error) {
            console.error('Failed to load overview:', error);
        }
    }

    async loadAgents() {
        try {
            const agents = await this.apiClient.request('/agents');
            this.renderAgents(agents);
        } catch (error) {
            console.error('Failed to load agents:', error);
        }
    }

    renderAgents(agents) {
        const agentsList = document.getElementById('agentsList');
        if (!agentsList) return;

        agentsList.innerHTML = agents.map(agent => `
            <div class="agent-card">
                <div class="agent-info">
                    <h3>${agent.computer_name}</h3>
                    <p>Agent ID: ${agent.agent_id}</p>
                    <p>IP: ${agent.ip_address || 'Unknown'}</p>
                </div>
                <div class="agent-status">
                    <span class="status-indicator ${agent.status}">${agent.status}</span>
                    <p>Last seen: ${new Date(agent.last_seen).toLocaleString()}</p>
                </div>
            </div>
        `).join('');
    }

    setupNavigation() {
        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                this.showSection(link.getAttribute('href').substring(1));
            });
        });
    }

    showSection(sectionId) {
        // Hide all sections
        const sections = document.querySelectorAll('.dashboard-section');
        sections.forEach(section => {
            section.style.display = 'none';
        });

        // Show selected section
        const targetSection = document.getElementById(sectionId);
        if (targetSection) {
            targetSection.style.display = 'block';
        }

        // Update active nav link
        const navLinks = document.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.classList.remove('active');
        });
        
        const activeLink = document.querySelector(`[href="#${sectionId}"]`);
        if (activeLink) {
            activeLink.classList.add('active');
        }
    }

    startRealTimeUpdates() {
        // Update data every 30 seconds
        setInterval(() => {
            this.loadOverview();
            this.loadAgents();
        }, 30000);
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new DashboardManager();
});
```

#### Step 6.3: Add Dashboard CSS (2 hours)
Update `frontend/css/dashboard.css`:
```css
/* Agent cards */
.agent-card {
    background: white;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.agent-info h3 {
    margin: 0 0 0.5rem 0;
    color: #333;
}

.agent-info p {
    margin: 0.25rem 0;
    color: #666;
    font-size: 0.9rem;
}

.agent-status {
    text-align: right;
}

.status-indicator {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: bold;
    text-transform: uppercase;
}

.status-indicator.online {
    background-color: #d4edda;
    color: #155724;
}

.status-indicator.offline {
    background-color: #f8d7da;
    color: #721c24;
}

/* Dashboard sections */
.dashboard-section {
    display: none;
}

.dashboard-section.active {
    display: block;
}

/* Stats grid */
.stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin: 2rem 0;
}

.stat-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 2rem;
    border-radius: 12px;
    text-align: center;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.stat-card h3 {
    margin: 0 0 1rem 0;
    font-size: 1rem;
    opacity: 0.9;
}

.stat-number {
    font-size: 2.5rem;
    font-weight: bold;
    margin: 0;
}

/* Responsive design */
@media (max-width: 768px) {
    .agent-card {
        flex-direction: column;
        text-align: center;
    }
    
    .agent-status {
        text-align: center;
        margin-top: 1rem;
    }
    
    .stats-grid {
        grid-template-columns: 1fr;
    }
}
```

#### Step 6.4: Test Dashboard Functionality (1 hour)
- Test overview statistics loading
- Test agent list display
- Test navigation between sections
- Test real-time updates
- Test responsive design

---

## Testing Strategy

### Unit Tests
- Test all API endpoints with valid and invalid data
- Test authentication functions
- Test database operations
- Test agent registration and heartbeat

### Integration Tests
- Test complete login flow
- Test agent registration and heartbeat
- Test dashboard functionality
- Test real-time updates

### Manual Testing
- Test responsive design on different screen sizes
- Test cross-browser compatibility
- Test error scenarios
- Test performance with multiple agents

## Deployment Checklist

### Backend Deployment
- [ ] Set up production database
- [ ] Configure environment variables
- [ ] Set up SSL certificates
- [ ] Configure CORS settings
- [ ] Set up logging and monitoring

### Frontend Deployment
- [ ] Build production assets
- [ ] Configure API endpoints
- [ ] Set up web server
- [ ] Configure caching
- [ ] Test all functionality

### Agent Deployment
- [ ] Build agent executable
- [ ] Create installer package
- [ ] Test on target machines
- [ ] Configure auto-start
- [ ] Set up error reporting

---

**Total Estimated Hours**: 40 hours
**Sprint Duration**: 2 weeks
**Team Capacity**: 4 developers × 40 hours = 160 hours
**Sprint Load**: 25% (comfortable with buffer for testing and refinement)
