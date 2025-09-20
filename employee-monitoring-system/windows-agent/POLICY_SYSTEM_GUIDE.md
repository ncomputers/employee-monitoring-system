# Windows Agent Policy System Guide

## Overview

The Windows Agent now supports server-controlled policies that dynamically control monitoring behavior. This makes the agent truly server-controlled and eliminates the need for hardcoded settings.

## Key Features

### 1. **Policy Fetching**
- Agent fetches assigned policy from server on startup
- API endpoint: `GET /api/agents/{agent_id}/policy`
- Policy settings stored in agent memory
- Automatic policy refresh every 5 minutes

### 2. **Dynamic Policy Application**
- Removed hardcoded settings from `appsettings.json`
- All monitoring behavior controlled by server policy
- Real-time application of policy changes
- Work hours and restrictions enforced automatically

### 3. **Policy-Controlled Monitoring**
- **Application Tracking**: Only track allowed applications, block restricted ones
- **Website Tracking**: Filter websites based on policy rules
- **Work Hours**: Only monitor during specified work hours
- **Work Days**: Only monitor on specified work days

## Architecture

### Components

1. **PolicyConfiguration.cs** - Policy data model
2. **PolicyService.cs** - Policy management service
3. **Updated Worker.cs** - Policy-aware monitoring logic
4. **Backend API** - Policy endpoint for agents

### Policy Structure

```json
{
  "id": 1,
  "name": "Standard Monitoring Policy",
  "description": "Standard policy for employee monitoring",
  "isActive": true,
  "trackApplications": true,
  "trackWebsites": true,
  "trackKeystrokes": false,
  "trackScreenshots": false,
  "trackFileAccess": false,
  "allowedApplications": ["chrome.exe", "notepad.exe"],
  "blockedApplications": ["games.exe", "steam.exe"],
  "allowedWebsites": ["google.com", "github.com"],
  "blockedWebsites": ["facebook.com", "twitter.com"],
  "workHoursStart": "09:00",
  "workHoursEnd": "17:00",
  "workDays": [1, 2, 3, 4, 5]
}
```

## Usage

### 1. **Agent Startup**
```csharp
// Agent automatically fetches policy on startup
await _policyService.FetchPolicyAsync();
_logger.LogInformation("Policy status: {PolicyStatus}", _policyService.GetPolicyStatus());
```

### 2. **Policy Refresh**
```csharp
// Policy refreshes automatically every 5 minutes
await _policyService.RefreshPolicyIfNeededAsync();
```

### 3. **Application Filtering**
```csharp
// Only track allowed applications
if (_policyService.IsApplicationAllowed(processName))
{
    // Track this application
}
```

### 4. **Work Time Checking**
```csharp
// Only monitor during work hours
if (_policyService.IsWorkTime())
{
    // Perform monitoring
}
```

## API Endpoints

### Get Agent Policy
```
GET /api/agents/{agent_id}/policy
```

**Response:**
- `200 OK` - Policy found and returned
- `404 Not Found` - Agent not found or no policy assigned

**Example Response:**
```json
{
  "id": 1,
  "name": "Standard Policy",
  "trackApplications": true,
  "trackWebsites": true,
  "allowedApplications": ["chrome.exe"],
  "blockedApplications": ["games.exe"],
  "workHoursStart": "09:00",
  "workHoursEnd": "17:00",
  "workDays": [1, 2, 3, 4, 5]
}
```

## Configuration Changes

### Before (Hardcoded)
```json
{
  "AgentConfiguration": {
    "TrackApplications": true,
    "TrackWebsites": true,
    "AllowedApplications": ["chrome.exe"],
    "BlockedApplications": ["games.exe"],
    "WorkHoursStart": "09:00",
    "WorkHoursEnd": "17:00"
  }
}
```

### After (Policy-Driven)
```json
{
  "AgentConfiguration": {
    "ServerUrl": "http://localhost:8000",
    "AgentName": "DESKTOP-571FLIK",
    "HeartbeatInterval": 30,
    "DataSyncInterval": 60,
    "PolicyRefreshInterval": 300,
    "Note": "All monitoring settings are now controlled by server policy."
  }
}
```

## Policy Logic

### Application Filtering
1. If `trackApplications` is `false` → Don't track any applications
2. If `allowedApplications` has items → Only track applications in this list
3. If `blockedApplications` has items → Block applications in this list
4. If both lists are empty → Track all applications

### Website Filtering
1. If `trackWebsites` is `false` → Don't track any websites
2. If `allowedWebsites` has items → Only track websites containing these URLs
3. If `blockedWebsites` has items → Block websites containing these URLs
4. If both lists are empty → Track all websites

### Work Time Enforcement
1. Check if current day is in `workDays` (1=Monday, 7=Sunday)
2. Check if current time is between `workHoursStart` and `workHoursEnd`
3. Only perform monitoring if both conditions are true

## Testing

### Run Policy System Test
```bash
python test-policy-system.py
```

This test will:
1. Create a test agent
2. Create a test policy
3. Assign policy to agent
4. Test policy fetching
5. Validate policy logic
6. Clean up test data

### Manual Testing
1. Start the backend server
2. Create a policy in the admin interface
3. Assign policy to an agent
4. Deploy the Windows Agent
5. Check agent logs for policy status
6. Verify monitoring behavior matches policy

## Benefits

### 1. **Centralized Control**
- All monitoring settings controlled from server
- No need to reconfigure individual agents
- Consistent policies across all agents

### 2. **Dynamic Updates**
- Policy changes applied without agent restart
- Real-time policy refresh
- Immediate enforcement of new rules

### 3. **Flexible Configuration**
- Per-agent policy assignment
- Granular control over monitoring features
- Time-based restrictions

### 4. **Security**
- Server-controlled policies prevent tampering
- No hardcoded sensitive settings
- Audit trail of policy changes

## Troubleshooting

### Common Issues

1. **No Policy Assigned**
   - Check agent registration
   - Verify policy exists and is active
   - Check agent logs for policy fetch errors

2. **Policy Not Updating**
   - Check network connectivity
   - Verify policy refresh interval
   - Check server logs for API errors

3. **Monitoring Not Working**
   - Verify policy is active
   - Check work hours configuration
   - Verify tracking flags are enabled

### Debug Commands

```csharp
// Check policy status
_logger.LogInformation("Policy status: {PolicyStatus}", _policyService.GetPolicyStatus());

// Check if work time
_logger.LogInformation("Is work time: {IsWorkTime}", _policyService.IsWorkTime());

// Check application filtering
_logger.LogInformation("Chrome allowed: {IsAllowed}", _policyService.IsApplicationAllowed("chrome.exe"));
```

## Migration Guide

### From Hardcoded to Policy-Driven

1. **Update Agent Code**
   - Add PolicyService dependency
   - Replace hardcoded checks with policy service calls
   - Remove hardcoded configuration

2. **Update Configuration**
   - Remove monitoring settings from appsettings.json
   - Keep only connection settings
   - Add policy refresh interval

3. **Create Policies**
   - Create policies in admin interface
   - Assign policies to agents
   - Test policy enforcement

4. **Deploy Updated Agent**
   - Build new agent with policy support
   - Deploy to target machines
   - Verify policy fetching works

## Future Enhancements

1. **Real-time Policy Updates**
   - WebSocket-based policy updates
   - Instant policy change notification

2. **Advanced Filtering**
   - Regex-based application filtering
   - Category-based website blocking
   - Time-based policy switching

3. **Policy Templates**
   - Predefined policy templates
   - Bulk policy assignment
   - Policy inheritance

4. **Compliance Reporting**
   - Policy compliance metrics
   - Violation reporting
   - Audit logs

