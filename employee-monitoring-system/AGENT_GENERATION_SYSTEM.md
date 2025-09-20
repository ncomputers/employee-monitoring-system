# Agent Generation System

## Overview

The Employee Monitoring System now includes a comprehensive backend agent generation system that creates Windows agent executables via code, regardless of the server operating system. This system generates fully functional .NET agents with embedded configuration and installer scripts.

## Features

### 🚀 Core Generation Features
- **Dynamic Agent Generation**: Generate agent executables via API calls
- **Template System**: Flexible template-based agent source code generation
- **Configuration Embedding**: Automatic configuration embedding in generated agents
- **Multi-format Output**: Generate executables, configs, and installer scripts
- **Version Management**: Track agent versions and metadata

### 🔧 Backend API Endpoints

#### Agent Generation
- `POST /api/agents/generate` - Generate a new agent
- `GET /api/agents/download/{agent_id}/{file_type}` - Download agent files
- `GET /api/agents/templates` - Get available templates

#### Agent Management
- `GET /api/agents/management/statistics` - Get generation statistics
- `GET /api/agents/management/metadata` - Get all agent metadata
- `GET /api/agents/management/{agent_id}/metadata` - Get specific agent metadata
- `GET /api/agents/management/{agent_id}/health` - Check agent health status
- `GET /api/agents/management/{agent_id}/versions` - Get version history
- `POST /api/agents/management/{agent_id}/record-download` - Record download
- `DELETE /api/agents/management/{agent_id}` - Delete agent files
- `POST /api/agents/management/cleanup` - Clean up old agents
- `PUT /api/agents/management/{agent_id}/capabilities` - Update capabilities

### 🎨 Frontend Integration
- **Generate Agent Button**: Easy access from dashboard
- **Generation Form**: Comprehensive configuration form
- **Download Interface**: Direct download links for generated files
- **Progress Tracking**: Real-time generation progress
- **Agent Management**: View and manage generated agents

## Architecture

### Backend Components

#### 1. Agent Generation Service (`agent_generation_service.py`)
- Manages agent template system
- Handles .NET compilation via code
- Generates configuration files
- Creates installer scripts
- Manages file output and organization

#### 2. Agent Management Service (`agent_management_service.py`)
- Tracks agent metadata and versions
- Records download statistics
- Manages agent lifecycle
- Provides health monitoring
- Handles cleanup operations

#### 3. API Endpoints (`agents.py`)
- RESTful API for agent operations
- Authentication and authorization
- File download handling
- Management operations

### Frontend Components

#### 1. Dashboard Integration
- Generate Agent button in main dashboard
- Modal form for agent configuration
- Download interface with progress tracking
- Agent management interface

#### 2. JavaScript API Client
- `generateAgent()` method for API calls
- Download handling and progress tracking
- Error handling and user feedback

## Usage

### 1. Generate an Agent

#### Via API
```python
import requests

# Login first
login_data = {"username": "admin", "password": "admin123"}
response = requests.post("http://localhost:8000/api/auth/login", data=login_data)
token = response.json()["access_token"]

# Generate agent
headers = {"Authorization": f"Bearer {token}"}
generation_data = {
    "server_url": "http://localhost:8000",
    "agent_name": "MyAgent",
    "computer_name": "Workstation01",
    "version": "1.0.0",
    "capabilities": {
        "track_applications": True,
        "track_websites": True,
        "track_keystrokes": False,
        "track_screenshots": False,
        "track_file_access": False
    },
    "include_installer": True,
    "include_config": True
}

response = requests.post(
    "http://localhost:8000/api/agents/generate",
    json=generation_data,
    headers=headers
)

result = response.json()
print(f"Generated agent: {result['agent_id']}")
```

#### Via Frontend
1. Open the dashboard
2. Click "Generate Agent" button
3. Fill in the configuration form
4. Click "Generate Agent"
5. Download the generated files

### 2. Download Agent Files

```python
# Download executable
response = requests.get(
    f"http://localhost:8000/api/agents/download/{agent_id}/executable",
    headers=headers
)

# Download configuration
response = requests.get(
    f"http://localhost:8000/api/agents/download/{agent_id}/config",
    headers=headers
)

# Download installer
response = requests.get(
    f"http://localhost:8000/api/agents/download/{agent_id}/installer.bat",
    headers=headers
)
```

### 3. Manage Agents

```python
# Get statistics
response = requests.get(
    "http://localhost:8000/api/agents/management/statistics",
    headers=headers
)

# Get agent metadata
response = requests.get(
    f"http://localhost:8000/api/agents/management/{agent_id}/metadata",
    headers=headers
)

# Check agent health
response = requests.get(
    f"http://localhost:8000/api/agents/management/{agent_id}/health",
    headers=headers
)
```

## Generated Files

### 1. Agent Executable (`EmployeeMonitoringAgent.exe`)
- Self-contained .NET 6.0 Windows service
- Embedded configuration
- Automatic server registration
- Heartbeat monitoring
- Data synchronization

### 2. Configuration File (`appsettings.json`)
- Server connection settings
- Monitoring capabilities
- Policy configurations
- Time restrictions
- Application/website filters

### 3. Installer Scripts
- **Batch Installer** (`install-agent.bat`): Windows batch script for installation
- **PowerShell Installer** (`install-agent.ps1`): PowerShell script with advanced features

## Configuration Options

### Agent Generation Request
```json
{
    "server_url": "http://localhost:8000",
    "agent_name": "CustomAgent",
    "computer_name": "Workstation01",
    "version": "1.0.0",
    "capabilities": {
        "track_applications": true,
        "track_websites": true,
        "track_keystrokes": false,
        "track_screenshots": false,
        "track_file_access": false
    },
    "policy_id": 1,
    "group_id": 1,
    "include_installer": true,
    "include_config": true
}
```

### Generated Agent Configuration
```json
{
    "AgentConfiguration": {
        "AgentId": "generated-uuid",
        "ServerUrl": "http://localhost:8000",
        "AgentName": "CustomAgent",
        "HeartbeatInterval": 30,
        "DataSyncInterval": 60,
        "TrackApplications": true,
        "TrackWebsites": true,
        "TrackKeystrokes": false,
        "TrackScreenshots": false,
        "TrackFileAccess": false,
        "AllowedApplications": [],
        "BlockedApplications": [],
        "AllowedWebsites": [],
        "BlockedWebsites": [],
        "WorkHoursStart": "09:00",
        "WorkHoursEnd": "17:00",
        "WorkDays": [1, 2, 3, 4, 5]
    }
}
```

## Installation Process

### 1. Generate Agent
- Use the API or frontend to generate an agent
- Download all generated files

### 2. Deploy to Target Computer
- Copy all files to the target Windows computer
- Run the installer script (batch or PowerShell)
- The agent will automatically:
  - Install as a Windows service
  - Register with the server
  - Start monitoring according to configuration

### 3. Monitor Agent
- View agent status in the dashboard
- Monitor heartbeat and data synchronization
- Manage agent capabilities and policies

## Testing

### Run Complete Test Suite
```bash
python test_complete_agent_workflow.py
```

### Run Basic Generation Test
```bash
python test_agent_generation.py
```

### Test Results
The test suite will verify:
- ✅ Authentication and API access
- ✅ Agent template system
- ✅ .NET compilation (if SDK available)
- ✅ Agent generation process
- ✅ File generation and validation
- ✅ Download functionality
- ✅ Management features
- ✅ Cleanup operations

## Requirements

### Backend Requirements
- Python 3.8+
- FastAPI
- SQLAlchemy
- .NET 6.0 SDK (for compilation)
- Windows (for .NET compilation)

### Frontend Requirements
- Modern web browser
- JavaScript enabled
- Bootstrap 5.3.0
- Font Awesome 6.0.0

### Agent Requirements
- Windows 10/11
- .NET 6.0 Runtime
- Administrator privileges (for service installation)

## Security Considerations

### Authentication
- All API endpoints require authentication
- JWT token-based authentication
- Role-based access control

### File Security
- Generated files are stored securely
- Download tracking and logging
- Automatic cleanup of old files

### Agent Security
- Encrypted communication with server
- Secure configuration embedding
- Service-level security on Windows

## Troubleshooting

### Common Issues

#### 1. .NET Compilation Fails
- Ensure .NET 6.0 SDK is installed
- Check PATH environment variable
- Verify dotnet command is accessible

#### 2. Agent Generation Fails
- Check server logs for errors
- Verify template files exist
- Ensure sufficient disk space

#### 3. Download Issues
- Verify agent ID exists
- Check file permissions
- Ensure files were generated successfully

#### 4. Agent Installation Fails
- Run installer as Administrator
- Check Windows service permissions
- Verify .NET Runtime is installed

### Debug Mode
Enable debug logging by setting environment variable:
```bash
export DEBUG=1
```

## Future Enhancements

### Planned Features
- **Multi-platform Support**: Linux and macOS agents
- **Agent Updates**: Automatic agent updates
- **Custom Templates**: User-defined agent templates
- **Bulk Generation**: Generate multiple agents at once
- **Agent Signing**: Code signing for generated agents
- **Advanced Monitoring**: Enhanced monitoring capabilities

### API Extensions
- WebSocket support for real-time updates
- GraphQL API for complex queries
- REST API versioning
- Rate limiting and throttling

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the test results
3. Check server logs
4. Create an issue with detailed information

## License

This agent generation system is part of the Employee Monitoring System and follows the same licensing terms.
