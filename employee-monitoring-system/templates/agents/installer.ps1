# Employee Monitoring Agent PowerShell Installer
param(
    [string]$ServerUrl = "{{SERVER_URL}}",
    [string]$AgentName = "{{AGENT_NAME}}"
)

Write-Host "Installing Employee Monitoring Agent..." -ForegroundColor Green

# Create service directory
$serviceDir = "C:\Program Files\EmployeeMonitoringAgent"
if (!(Test-Path $serviceDir)) {
    New-Item -ItemType Directory -Path $serviceDir -Force | Out-Null
}

# Copy agent files
Write-Host "Copying agent files..." -ForegroundColor Yellow
Copy-Item "EmployeeMonitoringAgent.exe" -Destination "$serviceDir\" -Force
Copy-Item "appsettings.json" -Destination "$serviceDir\" -Force

# Create configuration
Write-Host "Creating configuration..." -ForegroundColor Yellow
$config = @{
    AgentConfiguration = @{
        AgentId = "{{AGENT_ID}}"
        ServerUrl = $ServerUrl
        AgentName = $AgentName
        HeartbeatInterval = {{HEARTBEAT_INTERVAL}}
        DataSyncInterval = {{DATA_SYNC_INTERVAL}}
        TrackApplications = {{TRACK_APPLICATIONS}}
        TrackWebsites = {{TRACK_WEBSITES}}
        TrackKeystrokes = {{TRACK_KEYSTROKES}}
        TrackScreenshots = {{TRACK_SCREENSHOTS}}
        TrackFileAccess = {{TRACK_FILE_ACCESS}}
        AllowedApplications = @({{ALLOWED_APPLICATIONS}})
        BlockedApplications = @({{BLOCKED_APPLICATIONS}})
        AllowedWebsites = @({{ALLOWED_WEBSITES}})
        BlockedWebsites = @({{BLOCKED_WEBSITES}})
        WorkHoursStart = "{{WORK_HOURS_START}}"
        WorkHoursEnd = "{{WORK_HOURS_END}}"
        WorkDays = @({{WORK_DAYS}})
    }
} | ConvertTo-Json -Depth 10

$config | Out-File -FilePath "$serviceDir\appsettings.json" -Encoding UTF8

# Install Windows Service
$serviceName = "EmployeeMonitoringAgent"
$serviceDisplayName = "Employee Monitoring Agent"
$serviceDescription = "Monitors employee computer activity"

# Check if service already exists
if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {
    Write-Host "Stopping existing service..." -ForegroundColor Yellow
    Stop-Service -Name $serviceName -Force -ErrorAction SilentlyContinue
    sc.exe delete $serviceName
}

# Create service
Write-Host "Creating Windows Service..." -ForegroundColor Yellow
New-Service -Name $serviceName -BinaryPathName "$serviceDir\EmployeeMonitoringAgent.exe" -DisplayName $serviceDisplayName -Description $serviceDescription -StartupType Automatic

# Start service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName

Write-Host "Employee Monitoring Agent installed successfully!" -ForegroundColor Green
Write-Host "Service Name: $serviceName" -ForegroundColor Cyan
Write-Host "Service Directory: $serviceDir" -ForegroundColor Cyan
Write-Host "Server URL: $ServerUrl" -ForegroundColor Cyan