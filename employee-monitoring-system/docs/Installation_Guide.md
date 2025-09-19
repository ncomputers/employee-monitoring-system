# Employee Monitoring System - Installation Guide

## Prerequisites

Before installing the Employee Monitoring System, ensure you have the following software installed:

### Backend Requirements
- Python 3.8 or higher
- pip (Python package manager)

### Frontend Requirements
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Web server (optional, for production)

### Windows Agent Requirements
- .NET 6.0 Runtime
- Windows 10/11 or Windows Server 2019/2022
- Administrator privileges (for service installation)

### Database
- SQLite (included with Python)

## Installation Steps

### 1. Backend Installation

1. **Navigate to the backend directory:**
   ```bash
   cd employee-monitoring-system/backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   
   **Windows:**
   ```bash
   venv\Scripts\activate
   ```
   
   **Linux/macOS:**
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Initialize the database:**
   ```bash
   python -c "from app.core.database import engine, Base; Base.metadata.create_all(bind=engine)"
   ```

6. **Run the server:**
   ```bash
   python main.py
   ```

   The API will be available at `http://localhost:8000`

### 2. Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd employee-monitoring-system/frontend
   ```

2. **Open the dashboard:**
   - Open `index.html` in a web browser
   - Or serve it with a local web server:
     ```bash
     # Using Python
     python -m http.server 8001
     
     # Using Node.js
     npx serve .
     ```

3. **Access the dashboard:**
   - Direct file: `file:///path/to/index.html`
   - Local server: `http://localhost:8001`

### 3. Windows Agent Installation

1. **Navigate to the windows-agent directory:**
   ```bash
   cd employee-monitoring-system/windows-agent
   ```

2. **Restore NuGet packages:**
   ```bash
   dotnet restore
   ```

3. **Build the project:**
   ```bash
   dotnet build --configuration Release
   ```

4. **Publish the application:**
   ```bash
   dotnet publish --configuration Release --output ./publish
   ```

5. **Install as Windows Service:**
   
   **Using sc command:**
   ```cmd
   sc create "EmployeeMonitoringAgent" binPath="C:\path\to\publish\EmployeeMonitoringAgent.exe" start=auto
   sc start EmployeeMonitoringAgent
   ```
   
   **Using PowerShell:**
   ```powershell
   New-Service -Name "EmployeeMonitoringAgent" -BinaryPathName "C:\path\to\publish\EmployeeMonitoringAgent.exe" -StartupType Automatic
   Start-Service -Name "EmployeeMonitoringAgent"
   ```

6. **Configure the agent:**
   - Edit `appsettings.json` in the publish directory
   - Update the `ServerUrl` to point to your backend server
   - Restart the service after configuration changes

### 4. Database Setup

The SQLite database will be created automatically on first run. To manually initialize:

1. **Navigate to the database directory:**
   ```bash
   cd employee-monitoring-system/database
   ```

2. **Initialize the database:**
   ```bash
   sqlite3 monitoring.db < init.sql
   ```

3. **Load sample data (optional):**
   ```bash
   sqlite3 monitoring.db < seeds/default_data.sql
   ```

## Configuration

### Backend Configuration

Edit `backend/app/core/config.py`:

```python
class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./monitoring.db"
    
    # JWT
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # API
    api_v1_str: str = "/api/v1"
    project_name: str = "Employee Monitoring System"
```

### Agent Configuration

Edit `windows-agent/appsettings.json`:

```json
{
  "AgentConfiguration": {
    "ServerUrl": "http://localhost:8000",
    "AgentName": "Agent-001",
    "HeartbeatInterval": 30,
    "DataSyncInterval": 60,
    "TrackApplications": true,
    "TrackWebsites": true,
    "TrackKeystrokes": false,
    "TrackScreenshots": false,
    "TrackFileAccess": false
  }
}
```

### Policy Configuration

Policies are configured in the `config/policies/` directory. Each policy file defines:
- Monitoring settings
- Allowed/blocked applications and websites
- Work hours and days
- Data collection preferences

## Verification

### 1. Backend Verification

1. **Check API health:**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Test authentication:**
   ```bash
   curl -X POST http://localhost:8000/api/auth/login \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=admin&password=admin123"
   ```

### 2. Frontend Verification

1. Open the dashboard in a web browser
2. Check that the WebSocket connection indicator shows "Connected"
3. Verify that the dashboard loads without errors

### 3. Agent Verification

1. **Check service status:**
   ```cmd
   sc query EmployeeMonitoringAgent
   ```

2. **View service logs:**
   ```cmd
   eventvwr.msc
   ```
   Look for logs from "EmployeeMonitoringAgent" source

3. **Check agent registration:**
   - Open the dashboard
   - Navigate to the Agents page
   - Verify the agent appears in the list

## Troubleshooting

### Common Issues

1. **Backend won't start:**
   - Check if port 8000 is available
   - Verify Python dependencies are installed
   - Check database file permissions

2. **Frontend can't connect:**
   - Verify backend is running
   - Check CORS settings
   - Ensure WebSocket connection is allowed

3. **Agent won't start:**
   - Check .NET 6.0 is installed
   - Verify service installation
   - Check configuration file
   - Review Windows Event Logs

4. **Database errors:**
   - Check file permissions
   - Verify SQLite installation
   - Check database file integrity

### Logs

- **Backend logs:** Console output
- **Agent logs:** Windows Event Log (Application)
- **Database logs:** SQLite error messages

### Support

For additional support:
1. Check the documentation in the `docs/` directory
2. Review the API documentation
3. Check the troubleshooting section
4. Contact system administrator

## Security Considerations

1. **Change default passwords** before production use
2. **Use HTTPS** in production environments
3. **Configure firewall rules** appropriately
4. **Regular security updates** for all components
5. **Monitor access logs** for suspicious activity
6. **Encrypt sensitive data** in transit and at rest

## Performance Tuning

1. **Database optimization:**
   - Regular VACUUM operations
   - Appropriate indexing
   - Data retention policies

2. **Agent performance:**
   - Adjust monitoring intervals
   - Optimize data collection
   - Monitor resource usage

3. **Backend performance:**
   - Connection pooling
   - Caching strategies
   - Load balancing (for multiple instances)
