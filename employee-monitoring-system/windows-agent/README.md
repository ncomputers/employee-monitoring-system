# Employee Monitoring Agent - Windows .NET 6

A Windows service built with .NET 6 that monitors employee activity and sends data to a central server.

## Features

- **System Monitoring**: Tracks running applications, system information, and user activity
- **Windows Service**: Runs as a background service with auto-start capability
- **Admin Rights**: Requires administrator privileges for enhanced monitoring
- **Self-Contained**: Single executable with all dependencies included
- **REST API Integration**: Sends data to a central monitoring server

## Requirements

- Windows 10/11 (x64)
- .NET 6 SDK (for building)
- Administrator privileges (for installation and operation)

## Quick Start

### 1. Build the Agent

```bash
# Run the build script
build-agent.bat
```

This will:
- Clean the project
- Build with .NET 6
- Create a self-contained executable
- Output: `bin\Release\net6.0-windows\win-x64\publish\EmployeeMonitoringAgent.exe`

### 2. Install the Agent

**Option A: Batch Script (Run as Administrator)**
```bash
install-agent.bat
```

**Option B: PowerShell Script (Run as Administrator)**
```powershell
.\install-agent.ps1
```

**Option C: Manual Installation**
```bash
# Copy files to Program Files
copy "bin\Release\net6.0-windows\win-x64\publish\*" "C:\Program Files\EmployeeMonitoringAgent\"

# Install as Windows Service
sc create "EmployeeMonitoringAgent" binPath="C:\Program Files\EmployeeMonitoringAgent\EmployeeMonitoringAgent.exe" start=auto DisplayName="Employee Monitoring Agent"

# Start the service
sc start "EmployeeMonitoringAgent"
```

### 3. Uninstall the Agent

```bash
# Run as Administrator
uninstall-agent.bat
```

## Configuration

The agent uses `appsettings.json` for configuration:

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft": "Warning",
      "Microsoft.Hosting.Lifetime": "Information"
    }
  },
  "ServerUrl": "http://localhost:8000",
  "HeartbeatInterval": 30,
  "DataSyncInterval": 60
}
```

## Service Management

### PowerShell Commands

```powershell
# Check service status
Get-Service -Name "EmployeeMonitoringAgent"

# Start service
Start-Service -Name "EmployeeMonitoringAgent"

# Stop service
Stop-Service -Name "EmployeeMonitoringAgent"

# View service logs
Get-EventLog -LogName Application -Source "EmployeeMonitoringAgent"
```

### Command Line

```bash
# Check service status
sc query "EmployeeMonitoringAgent"

# Start service
sc start "EmployeeMonitoringAgent"

# Stop service
sc stop "EmployeeMonitoringAgent"

# Delete service
sc delete "EmployeeMonitoringAgent"
```

## Monitoring Data

The agent collects and sends the following data:

- **System Information**: Machine name, OS version, processor count, memory usage
- **Running Applications**: Process names, window titles, process IDs, memory usage
- **User Activity**: Current user, system uptime
- **Network Information**: Local IP address

## API Endpoints

The agent communicates with the server using these endpoints:

- `POST /api/agents/` - Register agent with server
- `POST /api/monitoring/data` - Send monitoring data

## Troubleshooting

### Common Issues

1. **"This application requires administrator privileges"**
   - Solution: Run the executable as Administrator

2. **Service fails to start**
   - Check Event Viewer for error details
   - Ensure the executable path is correct
   - Verify .NET 6 runtime is installed

3. **Build fails with .NET 6 errors**
   - Install .NET 6 SDK: `winget install Microsoft.DotNet.SDK.6`
   - Verify installation: `dotnet --list-sdks`

4. **Agent cannot connect to server**
   - Check server URL in configuration
   - Verify network connectivity
   - Check firewall settings

### Logs

- **Event Viewer**: Windows Logs > Application
- **Source**: EmployeeMonitoringAgent
- **Log Level**: Information, Warning, Error

## Development

### Project Structure

```
windows-agent/
├── Program.cs              # Main entry point with admin check
├── Worker.cs               # Background service implementation
├── EmployeeMonitoringAgent.csproj  # Project file (.NET 6)
├── appsettings.json        # Configuration
├── build-agent.bat         # Build script
├── install-agent.bat       # Installation script
├── install-agent.ps1       # PowerShell installation
└── uninstall-agent.bat     # Uninstallation script
```

### Building from Source

```bash
# Restore packages
dotnet restore

# Build project
dotnet build -c Release

# Publish executable
dotnet publish -c Release -r win-x64 --self-contained true
```

## Security Considerations

- The agent requires administrator privileges for enhanced monitoring
- Data is sent over HTTP (consider HTTPS for production)
- No encryption of sensitive data (implement for production use)
- Service runs with SYSTEM account privileges

## License

This project is part of the Employee Monitoring System.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review Event Viewer logs
3. Verify .NET 6 installation
4. Check server connectivity