# Employee Monitoring System - User Manual

## Overview

The Employee Monitoring System is a comprehensive solution for monitoring employee computer activity in real-time. It consists of three main components:

1. **Web Dashboard** - Management interface for administrators
2. **Windows Agent** - Service running on employee computers
3. **Backend API** - Server handling data and communication

## Getting Started

### Accessing the Dashboard

1. Open your web browser
2. Navigate to the dashboard URL (typically `http://localhost:8001` or the provided URL)
3. Log in with your administrator credentials

### Default Login Credentials

- **Username:** admin
- **Password:** admin123

**Important:** Change these credentials immediately after first login.

## Dashboard Overview

### Main Navigation

The dashboard is organized into several main sections:

- **Dashboard** - Overview and real-time monitoring
- **Agents** - Manage employee computers
- **Policies** - Configure monitoring rules
- **Reports** - View activity reports and analytics
- **Settings** - System configuration

### Dashboard Page

The main dashboard provides:

- **Real-time Activity Chart** - Shows active agents over time
- **Recent Activity Feed** - Live updates of employee activity
- **Agent Status Table** - Current status of all monitored computers
- **Quick Stats** - Summary of active agents, policies, and alerts

## Managing Agents

### Adding a New Agent

1. Click the **"Add Agent"** button
2. Fill in the required information:
   - **Agent Name** - Descriptive name for the computer
   - **Computer Name** - Windows computer name
   - **Policy** - Select monitoring policy to apply
3. Click **"Save Agent"**

### Agent Status

Agents can have the following statuses:

- **Online** (Green) - Agent is connected and sending data
- **Offline** (Red) - Agent is not connected
- **Warning** (Yellow) - Agent has connection issues

### Agent Actions

For each agent, you can:

- **View** - See detailed information and activity
- **Edit** - Modify agent settings
- **Delete** - Remove agent from monitoring

## Managing Policies

### Policy Overview

Policies define what activities are monitored and how. Each agent must be assigned to a policy.

### Creating a Policy

1. Navigate to the **Policies** page
2. Click **"Create New Policy"**
3. Configure the following settings:

#### Basic Settings
- **Policy Name** - Descriptive name
- **Description** - Optional description
- **Active** - Enable/disable the policy

#### Monitoring Settings
- **Track Applications** - Monitor running applications
- **Track Websites** - Monitor visited websites
- **Track Keystrokes** - Monitor keyboard input (advanced)
- **Track Screenshots** - Capture screen images (advanced)
- **Track File Access** - Monitor file operations (advanced)

#### Application Rules
- **Allowed Applications** - List of permitted applications
- **Blocked Applications** - List of prohibited applications

#### Website Rules
- **Allowed Websites** - List of permitted websites (supports wildcards)
- **Blocked Websites** - List of prohibited websites (supports wildcards)

#### Time Restrictions
- **Work Hours Start** - Beginning of work day
- **Work Hours End** - End of work day
- **Work Days** - Days of the week when monitoring is active

### Policy Templates

The system includes several pre-configured policy templates:

- **Standard Policy** - Basic monitoring for office workers
- **Strict Policy** - Comprehensive monitoring with all features
- **Minimal Policy** - Light monitoring for trusted employees

## Viewing Reports

### Activity Reports

1. Navigate to the **Reports** page
2. Select the time range and filters
3. Choose the type of report:
   - **Application Usage** - Most used applications
   - **Website Visits** - Most visited websites
   - **Time Analysis** - Activity patterns over time
   - **Compliance Report** - Policy violations

### Exporting Data

Reports can be exported in various formats:
- **CSV** - For spreadsheet analysis
- **PDF** - For printing and sharing
- **JSON** - For data processing

## Real-time Monitoring

### Live Dashboard

The dashboard updates in real-time showing:
- Current active applications
- Recent website visits
- System alerts and notifications
- Agent connection status

### WebSocket Connection

The dashboard uses WebSocket technology for real-time updates. The connection status is shown in the top-right corner:
- **Green** - Connected and receiving updates
- **Red** - Disconnected, some features may be limited

## System Settings

### User Management

1. Navigate to **Settings** > **Users**
2. Add, edit, or remove user accounts
3. Set user roles and permissions

### System Configuration

1. Navigate to **Settings** > **System**
2. Configure:
   - Database settings
   - Backup schedules
   - Data retention policies
   - Notification preferences

### Agent Configuration

1. Navigate to **Settings** > **Agents**
2. Configure:
   - Default policies
   - Heartbeat intervals
   - Data collection settings
   - Update schedules

## Alerts and Notifications

### Alert Types

The system can generate alerts for:

- **Policy Violations** - Blocked applications or websites accessed
- **Agent Disconnections** - Agents going offline
- **Suspicious Activity** - Unusual patterns detected
- **System Issues** - Backend or database problems

### Notification Settings

Configure how you receive alerts:
- **Email Notifications** - Send alerts via email
- **Dashboard Alerts** - Show alerts in the web interface
- **Log Entries** - Record alerts in system logs

## Data Management

### Data Retention

Configure how long monitoring data is kept:
- **Raw Data** - Individual activity records
- **Aggregated Data** - Summary statistics
- **Screenshots** - Captured images
- **Logs** - System and application logs

### Backup and Restore

1. Navigate to **Settings** > **Backup**
2. Configure automatic backups
3. Perform manual backups
4. Restore from backup files

## Security Features

### Access Control

- **User Authentication** - Secure login system
- **Role-based Access** - Different permission levels
- **Session Management** - Automatic logout and session timeouts

### Data Protection

- **Encryption** - Data encrypted in transit and at rest
- **Secure Communication** - HTTPS and WebSocket security
- **Audit Logging** - Track all system access and changes

## Troubleshooting

### Common Issues

1. **Agent Not Appearing**
   - Check agent service is running
   - Verify network connectivity
   - Check agent configuration

2. **No Data Appearing**
   - Verify policy settings
   - Check agent is assigned to policy
   - Review data collection settings

3. **Dashboard Not Loading**
   - Check browser compatibility
   - Clear browser cache
   - Verify backend is running

4. **WebSocket Connection Issues**
   - Check firewall settings
   - Verify proxy configuration
   - Review network connectivity

### Getting Help

1. **Check Documentation** - Review this manual and API docs
2. **System Logs** - Check application and system logs
3. **Contact Support** - Reach out to system administrator
4. **Online Resources** - Check project documentation

## Best Practices

### For Administrators

1. **Regular Monitoring** - Check dashboard regularly for issues
2. **Policy Review** - Periodically review and update policies
3. **User Training** - Ensure users understand monitoring policies
4. **Data Backup** - Maintain regular backups of system data
5. **Security Updates** - Keep all components updated

### For Policy Management

1. **Start Conservative** - Begin with minimal monitoring
2. **Gradual Expansion** - Add monitoring features over time
3. **User Communication** - Inform users about monitoring policies
4. **Regular Review** - Periodically assess policy effectiveness
5. **Compliance** - Ensure policies meet legal requirements

### For Data Analysis

1. **Focus on Patterns** - Look for trends rather than individual events
2. **Respect Privacy** - Use data responsibly and ethically
3. **Regular Cleanup** - Remove old data according to retention policies
4. **Documentation** - Keep records of policy decisions and changes

## Legal Considerations

### Privacy Compliance

- Ensure compliance with local privacy laws
- Inform employees about monitoring
- Obtain necessary consents
- Implement data protection measures

### Data Retention

- Follow legal requirements for data retention
- Implement secure data deletion
- Maintain audit trails
- Regular compliance reviews

### Employee Rights

- Right to know about monitoring
- Right to access personal data
- Right to data correction
- Right to data deletion (where applicable)
