@echo off
echo Installing Employee Monitoring Agent...

REM Set server URL
set SERVER_URL={{SERVER_URL}}
set AGENT_NAME={{AGENT_NAME}}

REM Create service directory
set SERVICE_DIR=C:\Program Files\EmployeeMonitoringAgent
if not exist "%SERVICE_DIR%" mkdir "%SERVICE_DIR%"

REM Copy agent files
echo Copying agent files...
copy "EmployeeMonitoringAgent.exe" "%SERVICE_DIR%\"
copy "appsettings.json" "%SERVICE_DIR%\"

REM Create configuration
echo Creating configuration...
echo {{
echo   "AgentConfiguration": {{
echo     "AgentId": "{{AGENT_ID}}",
echo     "ServerUrl": "%SERVER_URL%",
echo     "AgentName": "%AGENT_NAME%",
echo     "HeartbeatInterval": {{HEARTBEAT_INTERVAL}},
echo     "DataSyncInterval": {{DATA_SYNC_INTERVAL}},
echo     "TrackApplications": {{TRACK_APPLICATIONS}},
echo     "TrackWebsites": {{TRACK_WEBSITES}},
echo     "TrackKeystrokes": {{TRACK_KEYSTROKES}},
echo     "TrackScreenshots": {{TRACK_SCREENSHOTS}},
echo     "TrackFileAccess": {{TRACK_FILE_ACCESS}},
echo     "AllowedApplications": {{ALLOWED_APPLICATIONS}},
echo     "BlockedApplications": {{BLOCKED_APPLICATIONS}},
echo     "AllowedWebsites": {{ALLOWED_WEBSITES}},
echo     "BlockedWebsites": {{BLOCKED_WEBSITES}},
echo     "WorkHoursStart": "{{WORK_HOURS_START}}",
echo     "WorkHoursEnd": "{{WORK_HOURS_END}}",
echo     "WorkDays": [{{WORK_DAYS}}]
echo   }}
echo }} > "%SERVICE_DIR%\appsettings.json"

REM Install Windows Service
echo Installing Windows Service...
sc create "EmployeeMonitoringAgent" binPath= "%SERVICE_DIR%\EmployeeMonitoringAgent.exe" start= auto DisplayName= "Employee Monitoring Agent"

REM Start service
echo Starting service...
sc start "EmployeeMonitoringAgent"

echo Installation completed!
echo Service Name: EmployeeMonitoringAgent
echo Service Directory: %SERVICE_DIR%
echo Server URL: %SERVER_URL%
pause