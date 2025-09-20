# Employee Monitoring Agent Installation Script
# Requires Administrator privileges

param(
    [switch]$Force
)

# Check for admin privileges
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Error "This script requires administrator privileges. Please run as administrator."
    exit 1
}

Write-Host "Installing Employee Monitoring Agent..." -ForegroundColor Green

# Define installation directory
$InstallDir = "C:\Program Files\EmployeeMonitoringAgent"
$SourceDir = "bin\Release\net6.0-windows\win-x64\publish"

# Create installation directory
if (-not (Test-Path $InstallDir)) {
    New-Item -ItemType Directory -Path $InstallDir -Force
    Write-Host "Created installation directory: $InstallDir" -ForegroundColor Yellow
}

# Copy files
Write-Host "Copying files..." -ForegroundColor Yellow
Copy-Item "$SourceDir\EmployeeMonitoringAgent.exe" "$InstallDir\" -Force
Copy-Item "$SourceDir\appsettings.json" "$InstallDir\" -Force

# Install Windows Service
Write-Host "Installing Windows Service..." -ForegroundColor Yellow
$ServiceName = "EmployeeMonitoringAgent"
$ServicePath = "$InstallDir\EmployeeMonitoringAgent.exe"

# Check if service already exists
if (Get-Service -Name $ServiceName -ErrorAction SilentlyContinue) {
    if ($Force) {
        Write-Host "Service already exists. Stopping and removing..." -ForegroundColor Yellow
        Stop-Service -Name $ServiceName -Force -ErrorAction SilentlyContinue
        sc.exe delete $ServiceName
        Start-Sleep -Seconds 2
    } else {
        Write-Error "Service already exists. Use -Force to overwrite."
        exit 1
    }
}

# Create the service
sc.exe create $ServiceName binPath="$ServicePath" start=auto DisplayName="Employee Monitoring Agent"

if ($LASTEXITCODE -eq 0) {
    Write-Host "Service installed successfully!" -ForegroundColor Green
    
    # Start the service
    Write-Host "Starting service..." -ForegroundColor Yellow
    Start-Service -Name $ServiceName
    
    if (Get-Service -Name $ServiceName | Where-Object {$_.Status -eq "Running"}) {
        Write-Host "Service started successfully!" -ForegroundColor Green
        Write-Host "Installation complete!" -ForegroundColor Green
    } else {
        Write-Warning "Service installed but failed to start. Check Event Viewer for details."
    }
} else {
    Write-Error "Failed to install service."
    exit 1
}

Write-Host "`nService Management Commands:" -ForegroundColor Cyan
Write-Host "  Start:   Start-Service -Name $ServiceName" -ForegroundColor White
Write-Host "  Stop:    Stop-Service -Name $ServiceName" -ForegroundColor White
Write-Host "  Status:  Get-Service -Name $ServiceName" -ForegroundColor White
Write-Host "  Logs:    Get-EventLog -LogName Application -Source $ServiceName" -ForegroundColor White