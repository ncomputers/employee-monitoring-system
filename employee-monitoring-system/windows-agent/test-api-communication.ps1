# Test API Communication Script
# This script tests the agent's communication with the server

param(
    [string]$ServerUrl = "http://localhost:8000"
)

Write-Host "Testing API Communication with Server: $ServerUrl" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Green

# Test 1: Check if server is running
Write-Host "`n1. Testing server connectivity..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$ServerUrl/" -Method GET -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Server is running" -ForegroundColor Green
        Write-Host "Response: $($response.Content)" -ForegroundColor Gray
    }
} catch {
    Write-Host "❌ Server is not running or not accessible" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Test 2: Test agent registration endpoint
Write-Host "`n2. Testing agent registration endpoint..." -ForegroundColor Yellow
$agentId = "TEST_AGENT_$(Get-Date -Format 'yyyyMMddHHmmss')"
$registrationData = @{
    agent_id = $agentId
    name = $env:COMPUTERNAME
    computer_name = $env:COMPUTERNAME
    ip_address = "127.0.0.1"
    os_version = (Get-WmiObject -Class Win32_OperatingSystem).Caption
    version = "1.0.0"
    capabilities = @{
        track_applications = $true
        track_websites = $true
        track_keystrokes = $false
        track_screenshots = $false
        track_file_access = $false
    }
} | ConvertTo-Json -Depth 3

try {
    $response = Invoke-WebRequest -Uri "$ServerUrl/api/agents/register" -Method POST -Body $registrationData -ContentType "application/json" -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Agent registration successful" -ForegroundColor Green
        Write-Host "Response: $($response.Content)" -ForegroundColor Gray
    }
} catch {
    Write-Host "❌ Agent registration failed" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "Response Body: $responseBody" -ForegroundColor Red
    }
}

# Test 3: Test heartbeat endpoint
Write-Host "`n3. Testing heartbeat endpoint..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$ServerUrl/api/agents/$agentId/heartbeat" -Method POST -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Heartbeat successful" -ForegroundColor Green
        Write-Host "Response: $($response.Content)" -ForegroundColor Gray
    }
} catch {
    Write-Host "❌ Heartbeat failed" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 4: Test data submission endpoint
Write-Host "`n4. Testing data submission endpoint..." -ForegroundColor Yellow
$testData = @(
    @{
        data_type = "system_info"
        data = @{
            machineName = $env:COMPUTERNAME
            userName = $env:USERNAME
            timestamp = (Get-Date).ToString("o")
            runningApplications = @()
        }
        timestamp = (Get-Date).ToString("o")
    }
) | ConvertTo-Json -Depth 3

$timestamp = (Get-Date).ToString("o")
$dataUrl = "$ServerUrl/api/monitoring/data/bulk?agent_id=$agentId&timestamp=$timestamp"

try {
    $response = Invoke-WebRequest -Uri $dataUrl -Method POST -Body $testData -ContentType "application/json" -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Data submission successful" -ForegroundColor Green
        Write-Host "Response: $($response.Content)" -ForegroundColor Gray
    }
} catch {
    Write-Host "❌ Data submission failed" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "Response Body: $responseBody" -ForegroundColor Red
    }
}

# Test 5: Check if agent appears in agents list
Write-Host "`n5. Checking if agent appears in agents list..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$ServerUrl/api/agents/" -Method GET -TimeoutSec 10
    if ($response.StatusCode -eq 200) {
        $agents = $response.Content | ConvertFrom-Json
        $ourAgent = $agents | Where-Object { $_.agent_id -eq $agentId }
        if ($ourAgent) {
            Write-Host "✅ Agent found in agents list" -ForegroundColor Green
            Write-Host "Agent Details:" -ForegroundColor Gray
            Write-Host "  ID: $($ourAgent.id)" -ForegroundColor Gray
            Write-Host "  Name: $($ourAgent.name)" -ForegroundColor Gray
            Write-Host "  Computer: $($ourAgent.computer_name)" -ForegroundColor Gray
            Write-Host "  Active: $($ourAgent.is_active)" -ForegroundColor Gray
            Write-Host "  Last Heartbeat: $($ourAgent.last_heartbeat)" -ForegroundColor Gray
        } else {
            Write-Host "❌ Agent not found in agents list" -ForegroundColor Red
        }
    }
} catch {
    Write-Host "❌ Failed to get agents list" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n===============================================" -ForegroundColor Green
Write-Host "API Communication Test Complete!" -ForegroundColor Green
Write-Host "Test Agent ID: $agentId" -ForegroundColor Cyan
Write-Host "`nIf all tests passed, the agent should now appear on the dashboard." -ForegroundColor Yellow
