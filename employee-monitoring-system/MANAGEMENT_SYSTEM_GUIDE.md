# Employee Monitoring System - Management System Guide

## Overview

The Employee Monitoring System Management System (`manage.py`) is a unified command-line interface that provides comprehensive control over all aspects of the Employee Monitoring System. It handles service management, agent generation, system monitoring, and deployment operations.

## Features

### 🚀 Service Management
- Start/stop/restart individual services or all services
- Real-time service health monitoring
- Automatic port conflict resolution
- Process management and PID tracking

### 🤖 Agent Management
- Generate agent configurations
- Build agent executables
- Manage agent deployments
- Template-based agent creation

### 📊 System Monitoring
- Real-time system resource monitoring
- Service status tracking
- Health endpoint monitoring
- WebSocket connection monitoring

### 🚀 Deployment Management
- System installation and configuration
- Windows service registration
- Auto-start configuration
- Update management

## Installation

### Prerequisites

1. **Python 3.8+** installed on the system
2. **Required Python packages**:
   ```bash
   pip install -r requirements-management.txt
   ```

3. **System Dependencies**:
   - Windows 10/11 (for Windows service support)
   - .NET Framework 6.0+ (for agent building)
   - PowerShell 5.1+ (for build scripts)

### Quick Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd employee-monitoring-system
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements-management.txt
   pip install -r backend/requirements.txt
   ```

3. **Make the script executable** (Linux/Mac):
   ```bash
   chmod +x manage.py
   ```

## Usage

### Basic Commands

#### Service Management

```bash
# Start all services
python manage.py --start

# Stop all services
python manage.py --stop

# Restart all services
python manage.py --restart

# Check service status
python manage.py --status

# Start specific service
python manage.py --start --service backend

# Stop specific service
python manage.py --stop --service frontend
```

#### Agent Management

```bash
# Build all agents
python manage.py --build

# Generate specific agent
python manage.py --agent agent_001

# Generate agent with custom config
python manage.py --agent agent_002 --agent-config custom_config.json
```

#### System Monitoring

```bash
# Start monitoring dashboard
python manage.py --monitor

# View system logs
python manage.py --logs

# Run system tests
python manage.py --test
```

#### Deployment

```bash
# Deploy system
python manage.py --deploy

# Install as Windows service
python manage.py --deploy --service
```

### Advanced Usage

#### Verbose Output

```bash
# Enable verbose logging
python manage.py --status --verbose

# Run with debug output
python manage.py --start --verbose
```

#### Daemon Mode

```bash
# Run as background daemon
python manage.py --monitor --daemon
```

#### Service-Specific Operations

```bash
# Start only backend service
python manage.py --start --service backend

# Check specific service status
python manage.py --status --service websocket
```

## Service Architecture

### Backend Service
- **Port**: 8000
- **Health URL**: `http://localhost:8000/health`
- **Purpose**: Main API server and database management
- **Dependencies**: SQLite database, FastAPI

### Frontend Service
- **Port**: 3000
- **Health URL**: `http://localhost:3000`
- **Purpose**: Web interface and static file serving
- **Dependencies**: HTTP server

### WebSocket Service
- **Port**: 8001
- **Health URL**: `ws://localhost:8001/ws`
- **Purpose**: Real-time communication with agents
- **Dependencies**: WebSocket server

## Agent Management

### Agent Generation

The management system can generate monitoring agents with custom configurations:

```python
# Example agent configuration
{
    "agent_id": "agent_001",
    "server_url": "ws://localhost:8001/ws",
    "api_url": "http://localhost:8000/api",
    "monitoring_interval": 30,
    "heartbeat_interval": 60,
    "enabled_features": [
        "screenshots",
        "applications", 
        "websites",
        "keystrokes"
    ],
    "screenshot_interval": 300,
    "keystroke_logging": true,
    "application_monitoring": true,
    "website_monitoring": true
}
```

### Agent Building

The system supports building agents using:
- **PowerShell build scripts** (Windows)
- **dotnet build** (Cross-platform)
- **Custom build configurations**

## System Monitoring

### Health Checks

The management system continuously monitors:

1. **Service Health**: HTTP/WebSocket endpoint availability
2. **Process Status**: PID validation and process health
3. **Resource Usage**: CPU, memory, and disk usage
4. **Database Connectivity**: SQLite database health
5. **Network Connectivity**: Port availability and binding

### Monitoring Dashboard

The monitoring dashboard provides:
- Real-time service status
- System resource usage
- Agent connection status
- Error logging and alerts
- Performance metrics

## Configuration

### Service Configuration

Services are configured in the `ServiceManager` class:

```python
self.services = {
    "backend": {
        "name": "Backend API Server",
        "port": 8000,
        "command": ["python", "simple_server.py"],
        "cwd": str(self.backend_dir),
        "health_url": "http://localhost:8000/health",
        "pid": None
    },
    # ... other services
}
```

### Agent Configuration

Agent configurations are stored in JSON files:
- **Location**: `agents/` directory
- **Format**: `{agent_id}_config.json`
- **Schema**: Defined in `AgentManager.generate_agent()`

### Logging Configuration

Logs are stored in the `logs/` directory:
- **Management logs**: `logs/management.log`
- **Service logs**: `logs/{service_name}.log`
- **Agent logs**: `logs/agent_{agent_id}.log`

## Error Handling

### Common Issues

1. **Port Already in Use**:
   - The system automatically detects and resolves port conflicts
   - Processes using required ports are terminated

2. **Service Startup Failures**:
   - Detailed error logging in service-specific log files
   - Automatic retry mechanisms for transient failures

3. **Agent Generation Failures**:
   - Configuration validation before generation
   - Rollback mechanisms for failed builds

4. **Database Connection Issues**:
   - Automatic database initialization
   - Connection retry logic

### Troubleshooting

#### Check Service Status
```bash
python manage.py --status --verbose
```

#### View Logs
```bash
python manage.py --logs
```

#### Test System
```bash
python manage.py --test
```

#### Reset Services
```bash
python manage.py --stop
python manage.py --start
```

## Security Considerations

### Service Isolation
- Each service runs in its own process
- Limited file system access
- Network port isolation

### Authentication
- Agent authentication via WebSocket
- API authentication via JWT tokens
- Service-to-service communication security

### Data Protection
- Encrypted agent communications
- Secure configuration storage
- Audit logging for all operations

## Performance Optimization

### Resource Management
- Automatic memory cleanup
- Process lifecycle management
- Connection pooling

### Monitoring Optimization
- Configurable monitoring intervals
- Efficient health check algorithms
- Minimal resource overhead

### Scaling Considerations
- Horizontal scaling support
- Load balancing capabilities
- Distributed monitoring

## Development

### Adding New Services

1. **Define service configuration**:
   ```python
   "new_service": {
       "name": "New Service",
       "port": 8002,
       "command": ["python", "new_service.py"],
       "cwd": str(self.new_service_dir),
       "health_url": "http://localhost:8002/health",
       "pid": None
   }
   ```

2. **Implement health check**:
   ```python
   def check_new_service_health(self, service_name: str) -> bool:
       # Custom health check logic
       pass
   ```

3. **Add to service order**:
   ```python
   service_order = ["backend", "websocket", "frontend", "new_service"]
   ```

### Adding New Commands

1. **Add argument parser**:
   ```python
   parser.add_argument("--new-command", action="store_true", help="New command")
   ```

2. **Implement command logic**:
   ```python
   elif args.new_command:
       success = execute_new_command()
       sys.exit(0 if success else 1)
   ```

3. **Add help documentation**:
   ```python
   # Update docstring and help text
   ```

## API Reference

### ServiceManager Class

#### Methods
- `start_service(service_name: str) -> bool`
- `stop_service(service_name: str) -> bool`
- `restart_service(service_name: str) -> bool`
- `check_service_health(service_name: str) -> bool`
- `get_service_status() -> Dict[str, Dict]`

### AgentManager Class

#### Methods
- `generate_agent(agent_id: str, config: Dict = None) -> bool`
- `build_agent(agent_id: str, config_file: Path = None) -> bool`
- `build_all_agents() -> bool`

### SystemMonitor Class

#### Methods
- `start_monitoring()`
- `stop_monitoring()`
- `check_system_health()`
- `get_detailed_status() -> Dict`

### DeploymentManager Class

#### Methods
- `install_system() -> bool`
- `uninstall_system() -> bool`
- `copy_system_files()`
- `register_service() -> bool`

## Examples

### Complete System Setup

```bash
# 1. Start all services
python manage.py --start

# 2. Check status
python manage.py --status

# 3. Generate and build agents
python manage.py --build

# 4. Start monitoring
python manage.py --monitor
```

### Agent Deployment Workflow

```bash
# 1. Generate agent configuration
python manage.py --agent production_agent_001

# 2. Build agent executable
python manage.py --build

# 3. Deploy to target system
python manage.py --deploy
```

### System Maintenance

```bash
# 1. Check system health
python manage.py --status --verbose

# 2. View logs
python manage.py --logs

# 3. Run tests
python manage.py --test

# 4. Restart if needed
python manage.py --restart
```

## Support

### Getting Help

1. **Command Help**:
   ```bash
   python manage.py --help
   ```

2. **Verbose Output**:
   ```bash
   python manage.py --status --verbose
   ```

3. **System Tests**:
   ```bash
   python manage.py --test
   ```

### Reporting Issues

When reporting issues, please include:
- Command executed
- Error messages
- System logs (`logs/management.log`)
- Service logs (`logs/{service}.log`)
- System information (OS, Python version)

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Changelog

### Version 1.0.0
- Initial release
- Service management
- Agent generation
- System monitoring
- Deployment management
- Comprehensive testing suite
