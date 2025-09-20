# Real Windows Agent API-Only Test Suite

## Overview

This test suite tests the real Windows Agent using **ONLY API calls** and automatic agent discovery. No hardcoded agent names, no local file access, only HTTP/WebSocket requests.

## Features Tested

### 1. Auto-Discovery of Online Agents
- Uses `GET /api/agents/` to find all online agents
- Automatically identifies the real agent running on local system
- Gets agent details, status, and configuration via API
- NO hardcoded agent names - discovers dynamically

### 2. Real Agent Core Functionality Testing
- Agent heartbeat via `POST /api/agents/{agent_id}/heartbeat`
- Agent status via `GET /api/agents/{agent_id}/status`
- Agent configuration via `GET /api/agents/{agent_id}/config`
- Agent data collection via `GET /api/monitoring/data?agent_id={agent_id}`
- Agent policy assignment via `GET /api/agents/{agent_id}/policy`

### 3. Real-World Monitoring Features Testing
- Screenshot capture: `GET /api/monitoring/screenshots?agent_id={agent_id}`
- Application monitoring: `GET /api/monitoring/applications?agent_id={agent_id}`
- Website monitoring: `GET /api/monitoring/websites?agent_id={agent_id}`
- File activity: `GET /api/monitoring/files?agent_id={agent_id}`
- Keystroke monitoring: `GET /api/monitoring/keystrokes?agent_id={agent_id}`
- Mouse activity: `GET /api/monitoring/mouse?agent_id={agent_id}`

### 4. Policy System Testing
- Create test policy via `POST /api/policies/`
- Assign policy to agent via `POST /api/agents/{agent_id}/assign-policy`
- Test policy enforcement via `GET /api/agents/{agent_id}/policy-status`
- Test policy compliance via `GET /api/monitoring/compliance?agent_id={agent_id}`

### 5. Real-Time Data Flow Testing
- WebSocket connection via `ws://localhost:8000/ws`
- Real-time data updates via `GET /api/monitoring/realtime?agent_id={agent_id}`
- Data streaming via `GET /api/monitoring/stream?agent_id={agent_id}`
- Live activity feed via `GET /api/monitoring/activity?agent_id={agent_id}`

### 6. Dashboard Integration Testing
- Dashboard data via `GET /api/dashboard/overview`
- Agent list via `GET /api/dashboard/agents`
- Monitoring summary via `GET /api/dashboard/monitoring`
- Policy summary via `GET /api/dashboard/policies`
- Real-time updates via `GET /api/dashboard/realtime`

### 7. Comprehensive API Testing
- All endpoints return proper data
- Error handling and validation
- Authentication and authorization
- Data integrity and consistency
- Performance and response times
- Concurrent requests and load testing

## Prerequisites

1. **Backend Server Running**: The backend server must be running on `localhost:8000`
2. **Real Windows Agent Deployed**: A real Windows Agent must be deployed and running
3. **WebSocket Server Available**: WebSocket server must be available at `ws://localhost:8000/ws`
4. **Python Environment**: Python 3.6+ with required packages

## Required Python Packages

```bash
pip install requests websocket-client
```

## Running the Test

### Option 1: Batch File (Windows)
```cmd
run_api_only_test.bat
```

### Option 2: PowerShell Script (Windows)
```powershell
.\run_api_only_test.ps1
```

### Option 3: Direct Python Execution
```bash
python api_only_real_agent_test.py
```

## Test Phases

The test suite runs in 8 phases:

1. **Auto-Discover Online Agents** - Find and identify real agents
2. **Test Real Agent Core Functionality** - Test basic agent operations
3. **Test Real-World Monitoring Features** - Test monitoring capabilities
4. **Test Policy System** - Test policy creation and enforcement
5. **Test Real-Time Data Flow** - Test WebSocket and real-time features
6. **Test Dashboard Integration** - Test dashboard API endpoints
7. **Test Comprehensive API** - Test error handling, performance, etc.
8. **Generate Final Report** - Create comprehensive test report

## Output

The test suite generates:

1. **Console Output**: Real-time progress and results
2. **JSON Report**: Detailed test results saved as `real_agent_api_test_report_YYYYMMDD_HHMMSS.json`

## Report Contents

The generated report includes:

- **Discovered Agents**: List of all agents found
- **Real Agent ID**: ID of the identified real agent
- **Test Results**: Detailed results for each test
- **Summary**: Success rate, total tests, production readiness
- **Recommendations**: Suggestions for improvements
- **Issues**: Any problems identified

## Success Criteria

The test suite considers the system **production-ready** if:

- Success rate ≥ 80%
- Real agent discovered and functional
- WebSocket connection working
- Core monitoring features operational
- Policy system functional

## Troubleshooting

### Common Issues

1. **No Agents Discovered**
   - Check if backend server is running
   - Verify agent is deployed and running
   - Check agent registration in database

2. **WebSocket Connection Failed**
   - Verify WebSocket server is running
   - Check firewall settings
   - Ensure port 8000 is accessible

3. **API Endpoints Not Responding**
   - Check backend server status
   - Verify API routes are properly configured
   - Check for authentication requirements

4. **Performance Issues**
   - Check system resources
   - Verify database performance
   - Check network connectivity

## API Endpoints Tested

### Agent Management
- `GET /api/agents/` - List all agents
- `GET /api/agents/{id}/status` - Get agent status
- `GET /api/agents/{id}/config` - Get agent configuration
- `POST /api/agents/{id}/heartbeat` - Send heartbeat
- `GET /api/agents/{id}/policy` - Get agent policy
- `POST /api/agents/{id}/assign-policy` - Assign policy
- `GET /api/agents/{id}/policy-status` - Get policy status

### Monitoring Data
- `GET /api/monitoring/data?agent_id={id}` - Get monitoring data
- `GET /api/monitoring/screenshots?agent_id={id}` - Get screenshots
- `GET /api/monitoring/applications?agent_id={id}` - Get application data
- `GET /api/monitoring/websites?agent_id={id}` - Get website data
- `GET /api/monitoring/files?agent_id={id}` - Get file activity
- `GET /api/monitoring/keystrokes?agent_id={id}` - Get keystroke data
- `GET /api/monitoring/mouse?agent_id={id}` - Get mouse data
- `GET /api/monitoring/realtime?agent_id={id}` - Get real-time data
- `GET /api/monitoring/stream?agent_id={id}` - Get data stream
- `GET /api/monitoring/activity?agent_id={id}` - Get activity feed
- `GET /api/monitoring/compliance?agent_id={id}` - Get compliance data

### Policy Management
- `POST /api/policies/` - Create policy
- `GET /api/policies/` - List policies

### Dashboard
- `GET /api/dashboard/overview` - Dashboard overview
- `GET /api/dashboard/agents` - Agent list
- `GET /api/dashboard/monitoring` - Monitoring summary
- `GET /api/dashboard/policies` - Policy summary
- `GET /api/dashboard/realtime` - Real-time updates

### WebSocket
- `ws://localhost:8000/ws` - WebSocket connection

## Important Notes

- **API-Only Testing**: This test suite uses ONLY HTTP/WebSocket requests
- **No Local File Access**: No direct file system access or local scripts
- **Auto-Discovery**: No hardcoded agent names - discovers agents dynamically
- **Real Functionality**: Tests actual agent functionality, not mock data
- **Production Readiness**: Verifies system is ready for production use

## Support

For issues or questions about this test suite, please check:

1. Backend server logs
2. Agent logs
3. Generated test report
4. Console output for error messages

The test suite provides detailed logging and error reporting to help identify and resolve issues.
