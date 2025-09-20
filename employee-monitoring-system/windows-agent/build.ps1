# Employee Monitoring Agent Build Script
param(
    [string]$Configuration = "Release",
    [string]$OutputPath = ".\dist"
)

Write-Host "Building Employee Monitoring Agent..." -ForegroundColor Green

# Clean previous build
if (Test-Path $OutputPath) {
    Remove-Item -Path $OutputPath -Recurse -Force
}

# Restore packages
Write-Host "Restoring packages..." -ForegroundColor Yellow
dotnet restore

# Build project
Write-Host "Building project..." -ForegroundColor Yellow
dotnet build --configuration $Configuration

# Publish application
Write-Host "Publishing application..." -ForegroundColor Yellow
$publishPath = Join-Path $OutputPath "publish"
dotnet publish --configuration $Configuration --output $publishPath --self-contained false --runtime win-x64

# Create distribution package
Write-Host "Creating distribution package..." -ForegroundColor Yellow
$distPath = Join-Path $OutputPath "EmployeeMonitoringAgent"
New-Item -ItemType Directory -Path $distPath -Force | Out-Null

# Copy files
Copy-Item -Path "$publishPath\*" -Destination $distPath -Recurse -Force
Copy-Item -Path "install-agent.ps1" -Destination $distPath -Force
Copy-Item -Path "install-agent.bat" -Destination $distPath -Force
Copy-Item -Path "appsettings.json" -Destination $distPath -Force

Write-Host "Build completed! Distribution package: $distPath" -ForegroundColor Green
