# Policy Management System Documentation

## Overview

The Policy Management System is a comprehensive solution for managing employee monitoring policies in the Employee Monitoring System. It provides policy creation, assignment, enforcement, compliance monitoring, and violation tracking capabilities.

## Features

### 1. Policy Types & Categories

- **Basic Policy**: Minimal monitoring with basic application and website tracking
- **Standard Policy**: Balanced monitoring with standard tracking capabilities
- **Strict Policy**: Comprehensive monitoring with full tracking including keystrokes and screenshots
- **Custom Policy**: User-defined settings for specific requirements

### 2. Policy Templates

- **Default Policy**: Standard monitoring policy with basic application and website tracking
- **Strict Policy**: Comprehensive monitoring policy with full tracking capabilities
- **Relaxed Policy**: Minimal monitoring policy with basic tracking only
- **Custom Policy Template**: Template for creating custom policies

### 3. Policy Management API

#### Policy CRUD Operations
- `GET /api/policies/` - List all policies with filtering options
- `POST /api/policies/` - Create new policy
- `GET /api/policies/{id}` - Get specific policy details
- `PUT /api/policies/{id}` - Update policy
- `DELETE /api/policies/{id}` - Delete policy

#### Policy Templates
- `GET /api/policies/templates/` - Get all policy templates
- `POST /api/policies/templates/` - Create new policy template
- `POST /api/policies/from-template/{template_id}` - Create policy from template

#### Policy Violations
- `GET /api/policies/{policy_id}/violations/` - Get policy violations
- `POST /api/policies/violations/` - Create policy violation
- `PUT /api/policies/violations/{violation_id}` - Update violation status

#### Policy Compliance
- `GET /api/policies/{policy_id}/compliance/` - Get policy compliance data
- `PUT /api/policies/compliance/{compliance_id}` - Update compliance status

#### Policy History
- `GET /api/policies/{policy_id}/history/` - Get policy change history

### 4. Agent-Policy Assignment API

- `POST /api/agents/{agent_id}/assign-policy` - Assign policy to agent
- `GET /api/agents/{agent_id}/policy` - Get agent's current policy
- `PUT /api/agents/{agent_id}/policy` - Update agent's policy
- `DELETE /api/agents/{agent_id}/policy` - Remove policy assignment
- `GET /api/agents/{agent_id}/policy-status` - Get detailed policy compliance status
- `GET /api/policies/{policy_id}/agents` - Get all agents assigned to policy
- `POST /api/agents/{agent_id}/check-compliance` - Manually trigger compliance check

### 5. Policy Enforcement Rules

#### Work Hours Enforcement
- Monitor activity only during specified work hours
- Track violations for after-hours activity
- Configurable work days (Monday-Sunday)

#### Application Blocking
- Block specific applications
- Allow only specific applications
- Track application usage violations

#### Website Blocking
- Block specific websites
- Allow only specific websites
- Track website access violations

#### Data Retention
- Configurable data retention periods
- Automatic cleanup of old monitoring data
- Compliance with data protection regulations

#### Screenshot Frequency
- Configurable screenshot intervals
- Monitor screenshot compliance
- Track frequency violations

#### Keystroke Tracking
- Enable/disable keystroke monitoring
- Detect sensitive data patterns
- Track keystroke violations

### 6. Policy Dashboard

The policy dashboard provides a comprehensive web interface for:

- **Policy Creation**: Form-based policy creation with all settings
- **Policy Assignment**: Assign policies to agents
- **Compliance Monitoring**: Real-time compliance status
- **Violation Alerts**: Policy violation notifications
- **Performance Metrics**: Policy effectiveness metrics

### 7. Database Schema

#### Policies Table
```sql
CREATE TABLE policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    monitoring_level VARCHAR(20) DEFAULT 'standard',
    screenshot_interval INTEGER DEFAULT 300,
    data_retention_days INTEGER DEFAULT 30,
    track_applications BOOLEAN DEFAULT 1,
    track_websites BOOLEAN DEFAULT 1,
    track_keystrokes BOOLEAN DEFAULT 0,
    track_screenshots BOOLEAN DEFAULT 0,
    track_file_access BOOLEAN DEFAULT 0,
    allowed_applications TEXT DEFAULT '[]',
    blocked_applications TEXT DEFAULT '[]',
    allowed_websites TEXT DEFAULT '[]',
    blocked_websites TEXT DEFAULT '[]',
    work_hours_start VARCHAR(5) DEFAULT '09:00',
    work_hours_end VARCHAR(5) DEFAULT '17:00',
    work_days TEXT DEFAULT '[1,2,3,4,5]',
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### Policy Violations Table
```sql
CREATE TABLE policy_violations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    violation_type VARCHAR(50) NOT NULL,
    violation_data TEXT,
    severity VARCHAR(20) DEFAULT 'medium',
    is_resolved BOOLEAN DEFAULT 0,
    resolved_at DATETIME,
    resolved_by INTEGER,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id),
    FOREIGN KEY (policy_id) REFERENCES policies(id)
);
```

#### Policy Compliance Table
```sql
CREATE TABLE policy_compliance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    compliance_score REAL DEFAULT 100.0,
    last_check DATETIME DEFAULT CURRENT_TIMESTAMP,
    violations_count INTEGER DEFAULT 0,
    last_violation DATETIME,
    status VARCHAR(20) DEFAULT 'compliant',
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id),
    FOREIGN KEY (policy_id) REFERENCES policies(id),
    UNIQUE(agent_id, policy_id)
);
```

#### Policy Templates Table
```sql
CREATE TABLE policy_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    template_type VARCHAR(20) NOT NULL,
    settings TEXT NOT NULL,
    is_system_template BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### Policy History Table
```sql
CREATE TABLE policy_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_id INTEGER NOT NULL,
    changed_by INTEGER NOT NULL,
    change_type VARCHAR(20) NOT NULL,
    old_values TEXT,
    new_values TEXT,
    change_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(id),
    FOREIGN KEY (changed_by) REFERENCES users(id)
);
```

### 8. Policy Validation

The system includes comprehensive policy validation:

- **Work Hours Validation**: Ensures work hours start before end time
- **Monitoring Level Consistency**: Validates settings match monitoring level
- **Conflict Detection**: Checks for conflicting policy settings
- **Agent Compatibility**: Ensures policy compatibility with agent capabilities

## Installation & Setup

### 1. Database Setup

```bash
# Run the database initialization script
cd employee-monitoring-system/backend
python database_init.py

# Run the policy tables creation script
sqlite3 monitoring.db < ../database/policy_tables.sql
```

### 2. Initialize Policy Templates

```bash
# Initialize default policy templates
python init_policy_templates.py

# List existing templates
python init_policy_templates.py list
```

### 3. Start the Backend Server

```bash
# Start the FastAPI server
python main.py
```

### 4. Access the Policy Dashboard

Open `http://localhost:8000/frontend/policy-dashboard.html` in your browser.

## Usage Examples

### Creating a Policy

```python
from app.schemas.policy import PolicyCreate
from app.api.policies import create_policy

policy_data = PolicyCreate(
    name="Marketing Team Policy",
    description="Policy for marketing team with social media access",
    monitoring_level="standard",
    track_applications=True,
    track_websites=True,
    track_keystrokes=False,
    track_screenshots=False,
    blocked_applications=["games", "entertainment"],
    blocked_websites=["adult-content"],
    work_hours_start="09:00",
    work_hours_end="17:00",
    work_days=[1, 2, 3, 4, 5]
)

policy = await create_policy(policy_data, db)
```

### Assigning Policy to Agent

```python
from app.schemas.policy import AgentPolicyAssignment

assignment = AgentPolicyAssignment(
    agent_id=1,
    policy_id=policy.id
)

result = await assign_policy_to_agent(1, assignment, db)
```

### Checking Compliance

```python
from app.services.policy_enforcement import PolicyEnforcementService

enforcement_service = PolicyEnforcementService()

# Check application compliance
result = enforcement_service.check_application_compliance(
    agent_id=1,
    app_name="games"
)

if not result["compliant"]:
    print(f"Violation: {result['reason']}")
```

### Creating Policy from Template

```python
# Create policy from strict template
response = await fetch('/api/policies/from-template/2?policy_name=Strict%20Policy')
```

## Testing

### Run Comprehensive Tests

```bash
# Run all policy system tests
python test_policy_system.py
```

### Test Individual Components

```bash
# Test policy enforcement
python policy_enforcement_integration.py check-agent 1

# Test compliance for all agents
python policy_enforcement_integration.py check-all

# Generate compliance report
python policy_enforcement_integration.py report 1
```

## API Documentation

### Policy Creation Request

```json
{
    "name": "Policy Name",
    "description": "Policy description",
    "monitoring_level": "standard",
    "screenshot_interval": 300,
    "data_retention_days": 30,
    "track_applications": true,
    "track_websites": true,
    "track_keystrokes": false,
    "track_screenshots": false,
    "track_file_access": false,
    "allowed_applications": [],
    "blocked_applications": ["games"],
    "allowed_websites": [],
    "blocked_websites": ["facebook.com"],
    "work_hours_start": "09:00",
    "work_hours_end": "17:00",
    "work_days": [1, 2, 3, 4, 5]
}
```

### Policy Response

```json
{
    "id": 1,
    "name": "Policy Name",
    "description": "Policy description",
    "monitoring_level": "standard",
    "screenshot_interval": 300,
    "data_retention_days": 30,
    "track_applications": true,
    "track_websites": true,
    "track_keystrokes": false,
    "track_screenshots": false,
    "track_file_access": false,
    "allowed_applications": [],
    "blocked_applications": ["games"],
    "allowed_websites": [],
    "blocked_websites": ["facebook.com"],
    "work_hours_start": "09:00",
    "work_hours_end": "17:00",
    "work_days": [1, 2, 3, 4, 5],
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
}
```

### Violation Response

```json
{
    "id": 1,
    "agent_id": 1,
    "policy_id": 1,
    "violation_type": "application",
    "violation_data": {
        "app_name": "games",
        "timestamp": "2024-01-01T10:00:00Z",
        "action": "blocked_application_used"
    },
    "severity": "high",
    "is_resolved": false,
    "resolved_at": null,
    "resolved_by": null,
    "notes": null,
    "created_at": "2024-01-01T10:00:00Z"
}
```

### Compliance Response

```json
{
    "id": 1,
    "agent_id": 1,
    "policy_id": 1,
    "compliance_score": 85.0,
    "last_check": "2024-01-01T10:00:00Z",
    "violations_count": 2,
    "last_violation": "2024-01-01T09:30:00Z",
    "status": "warning",
    "notes": null,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T10:00:00Z"
}
```

## Security Considerations

1. **Data Privacy**: All monitoring data is stored securely with configurable retention periods
2. **Access Control**: Policy management requires appropriate user permissions
3. **Audit Trail**: All policy changes are logged in the policy history
4. **Compliance**: System supports GDPR and other data protection regulations

## Troubleshooting

### Common Issues

1. **Policy Not Applied**: Check if agent is assigned to the policy
2. **Violations Not Detected**: Verify policy settings and agent capabilities
3. **Compliance Score Issues**: Check violation resolution status
4. **Template Creation Fails**: Ensure template settings are valid JSON

### Debug Mode

Enable debug logging by setting the log level to DEBUG in the configuration.

## Contributing

1. Follow the existing code structure
2. Add comprehensive tests for new features
3. Update documentation for any API changes
4. Ensure backward compatibility

## License

This policy management system is part of the Employee Monitoring System and follows the same licensing terms.
