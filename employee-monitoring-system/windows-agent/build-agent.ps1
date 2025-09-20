# Build script for Employee Monitoring Agent
param(
    [string]$Configuration = "Release",
    [string]$OutputPath = ".\dist",
    [string]$ServerUrl = "http://localhost:8000"
)

Write-Host "Building Employee Monitoring Agent..." -ForegroundColor Green

# Clean previous builds
if (Test-Path $OutputPath) {
    Remove-Item -Recurse -Force $OutputPath
}
New-Item -ItemType Directory -Path $OutputPath | Out-Null

# Build the agent
Write-Host "Building agent application..." -ForegroundColor Yellow
dotnet publish -c $Configuration -r win-x64 --self-contained true -p:PublishSingleFile=true -o "$OutputPath\agent"

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1
}

# Create agent configuration
Write-Host "Creating agent configuration..." -ForegroundColor Yellow
$config = @{
    AgentConfiguration = @{
        ServerUrl = $ServerUrl
        AgentName = ""
        HeartbeatInterval = 30
        DataSyncInterval = 60
        TrackApplications = $true
        TrackWebsites = $true
        TrackKeystrokes = $false
        TrackScreenshots = $false
        TrackFileAccess = $false
        AllowedApplications = @()
        BlockedApplications = @()
        AllowedWebsites = @()
        BlockedWebsites = @()
        WorkHoursStart = "09:00"
        WorkHoursEnd = "17:00"
        WorkDays = @(1, 2, 3, 4, 5)
    }
} | ConvertTo-Json -Depth 10

$config | Out-File -FilePath "$OutputPath\agent\appsettings.json" -Encoding UTF8

# Create installation script
Write-Host "Creating installation script..." -ForegroundColor Yellow
$installScript = @"
# Employee Monitoring Agent Installer
# Run as Administrator

param(
    [string]`$ServerUrl = "$ServerUrl",
    [string]`$AgentName = `$env:COMPUTERNAME
)

Write-Host "Installing Employee Monitoring Agent..." -ForegroundColor Green

# Create service directory
`$serviceDir = "C:\Program Files\EmployeeMonitoringAgent"
if (!(Test-Path `$serviceDir)) {
    New-Item -ItemType Directory -Path `$serviceDir -Force | Out-Null
}

# Copy agent files
Copy-Item -Path ".\*" -Destination `$serviceDir -Recurse -Force

# Update configuration
`$configPath = "`$serviceDir\appsettings.json"
`$config = Get-Content `$configPath | ConvertFrom-Json
`$config.AgentConfiguration.ServerUrl = `$ServerUrl
`$config.AgentConfiguration.AgentName = `$AgentName
`$config | ConvertTo-Json -Depth 10 | Set-Content `$configPath

# Install Windows Service
`$serviceName = "EmployeeMonitoringAgent"
`$serviceDisplayName = "Employee Monitoring Agent"
`$serviceDescription = "Monitors employee computer activity"

# Check if service already exists
if (Get-Service -Name `$serviceName -ErrorAction SilentlyContinue) {
    Write-Host "Stopping existing service..." -ForegroundColor Yellow
    Stop-Service -Name `$serviceName -Force -ErrorAction SilentlyContinue
    sc.exe delete `$serviceName
}

# Create service
Write-Host "Creating Windows Service..." -ForegroundColor Yellow
New-Service -Name `$serviceName -BinaryPathName "`$serviceDir\EmployeeMonitoringAgent.exe" -DisplayName `$serviceDisplayName -Description `$serviceDescription -StartupType Automatic

# Start service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name `$serviceName

Write-Host "Employee Monitoring Agent installed successfully!" -ForegroundColor Green
Write-Host "Service Name: `$serviceName" -ForegroundColor Cyan
Write-Host "Service Directory: `$serviceDir" -ForegroundColor Cyan
Write-Host "Server URL: `$ServerUrl" -ForegroundColor Cyan
"@

$installScript | Out-File -FilePath "$OutputPath\install-agent.ps1" -Encoding UTF8

# Create uninstall script
Write-Host "Creating uninstall script..." -ForegroundColor Yellow
$uninstallScript = @"
# Employee Monitoring Agent Uninstaller
# Run as Administrator

Write-Host "Uninstalling Employee Monitoring Agent..." -ForegroundColor Green

`$serviceName = "EmployeeMonitoringAgent"
`$serviceDir = "C:\Program Files\EmployeeMonitoringAgent"

# Stop and remove service
if (Get-Service -Name `$serviceName -ErrorAction SilentlyContinue) {
    Write-Host "Stopping service..." -ForegroundColor Yellow
    Stop-Service -Name `$serviceName -Force -ErrorAction SilentlyContinue
    sc.exe delete `$serviceName
}

# Remove service directory
if (Test-Path `$serviceDir) {
    Write-Host "Removing service files..." -ForegroundColor Yellow
    Remove-Item -Path `$serviceDir -Recurse -Force
}

Write-Host "Employee Monitoring Agent uninstalled successfully!" -ForegroundColor Green
"@

$uninstallScript | Out-File -FilePath "$OutputPath\uninstall-agent.ps1" -Encoding UTF8

# Create README
Write-Host "Creating README..." -ForegroundColor Yellow
$readme = @"
# Employee Monitoring Agent

## Installation

1. Run `install-agent.ps1` as Administrator
2. The agent will be installed as a Windows Service
3. The agent will automatically start and connect to the server

## Configuration

The agent configuration is stored in `appsettings.json` in the service directory.

## Uninstallation

Run `uninstall-agent.ps1` as Administrator to remove the agent.

## Service Management

- Service Name: EmployeeMonitoringAgent
- Service Directory: C:\Program Files\EmployeeMonitoringAgent
- Server URL: $ServerUrl

## Logs

Check Windows Event Log under "Application" for agent logs.

## Troubleshooting

1. Ensure the server is running and accessible
2. Check Windows Firewall settings
3. Verify the agent has necessary permissions
4. Check Event Log for error messages
"@

$readme | Out-File -FilePath "$OutputPath\README.txt" -Encoding UTF8

# Create batch file for easy installation
$batchFile = @"
@echo off
echo Installing Employee Monitoring Agent...
powershell -ExecutionPolicy Bypass -File "%~dp0install-agent.ps1" -ServerUrl "$ServerUrl"
pause
"@

$batchFile | Out-File -FilePath "$OutputPath\install.bat" -Encoding ASCII

Write-Host "Build completed successfully!" -ForegroundColor Green
Write-Host "Output directory: $OutputPath" -ForegroundColor Cyan
Write-Host "Files created:" -ForegroundColor Cyan
Get-ChildItem -Path $OutputPath -Recurse | ForEach-Object { Write-Host "  $($_.FullName)" -ForegroundColor Gray }
