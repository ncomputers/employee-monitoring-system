# Employee Monitoring System - Database Schema

## Overview

The Employee Monitoring System uses SQLite as its database engine with a relational schema designed to support:
- One agent = one policy relationship
- Agent grouping with policy assignment
- Real-time monitoring data storage
- Admin user authentication
- Configurable data retention (30 days default)

## Database Tables

### 1. Users Table
Stores administrator and user account information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique user identifier |
| username | VARCHAR(50) | UNIQUE, NOT NULL | Login username |
| email | VARCHAR(100) | UNIQUE, NOT NULL | User email address |
| hashed_password | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| full_name | VARCHAR(100) | | User's full name |
| is_active | BOOLEAN | DEFAULT 1 | Account active status |
| is_admin | BOOLEAN | DEFAULT 0 | Administrator privilege |
| last_login | DATETIME | | Last login timestamp |
| login_attempts | INTEGER | DEFAULT 0 | Failed login attempts |
| locked_until | DATETIME | | Account lockout until |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Record creation time |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Last update time |

### 2. Policies Table
Defines monitoring policies with configurable settings.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique policy identifier |
| name | VARCHAR(100) | NOT NULL | Policy name |
| description | TEXT | | Policy description |
| monitoring_level | VARCHAR(20) | DEFAULT 'standard' | basic, standard, strict |
| screenshot_interval | INTEGER | DEFAULT 300 | Seconds between screenshots |
| data_retention_days | INTEGER | DEFAULT 30 | Days to keep monitoring data |
| settings | TEXT | DEFAULT '{}' | JSON settings storage |
| is_active | BOOLEAN | DEFAULT 1 | Policy active status |
| track_applications | BOOLEAN | DEFAULT 1 | Track application usage |
| track_websites | BOOLEAN | DEFAULT 1 | Track website visits |
| track_keystrokes | BOOLEAN | DEFAULT 0 | Track keyboard input |
| track_screenshots | BOOLEAN | DEFAULT 0 | Capture screenshots |
| track_file_access | BOOLEAN | DEFAULT 0 | Track file operations |
| allowed_applications | TEXT | DEFAULT '[]' | JSON array of allowed apps |
| blocked_applications | TEXT | DEFAULT '[]' | JSON array of blocked apps |
| allowed_websites | TEXT | DEFAULT '[]' | JSON array of allowed websites |
| blocked_websites | TEXT | DEFAULT '[]' | JSON array of blocked websites |
| work_hours_start | VARCHAR(5) | DEFAULT '09:00' | Work day start time |
| work_hours_end | VARCHAR(5) | DEFAULT '17:00' | Work day end time |
| work_days | TEXT | DEFAULT '[1,2,3,4,5]' | JSON array of work days |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Record creation time |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Last update time |

### 3. Agent Groups Table
Organizes agents into groups with policy assignments.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique group identifier |
| name | VARCHAR(100) | NOT NULL | Group name |
| description | TEXT | | Group description |
| policy_id | INTEGER | FOREIGN KEY | Reference to policies table |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Record creation time |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Last update time |

### 4. Agents Table
Stores information about monitored computers/agents.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique agent identifier |
| agent_id | VARCHAR(100) | UNIQUE, NOT NULL | Agent unique identifier |
| name | VARCHAR(100) | NOT NULL | Agent display name |
| computer_name | VARCHAR(100) | NOT NULL | Windows computer name |
| ip_address | VARCHAR(45) | | Agent IP address |
| mac_address | VARCHAR(17) | | Agent MAC address |
| os_version | VARCHAR(100) | | Operating system version |
| is_active | BOOLEAN | DEFAULT 1 | Agent active status |
| last_heartbeat | DATETIME | | Last heartbeat timestamp |
| policy_id | INTEGER | FOREIGN KEY | Reference to policies table |
| group_id | INTEGER | FOREIGN KEY | Reference to agent_groups table |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Record creation time |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | Last update time |

### 5. Monitoring Data Table
Stores real-time monitoring data from agents.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Unique record identifier |
| agent_id | INTEGER | FOREIGN KEY, NOT NULL | Reference to agents table |
| timestamp | DATETIME | DEFAULT CURRENT_TIMESTAMP | Data collection time |
| app_name | VARCHAR(100) | | Application name |
| window_title | VARCHAR(255) | | Window title |
| category | VARCHAR(50) | | Application category |
| time_spent | REAL | DEFAULT 0.0 | Time spent in seconds |
| keystrokes | INTEGER | DEFAULT 0 | Number of keystrokes |
| mouse_clicks | INTEGER | DEFAULT 0 | Number of mouse clicks |
| screenshot_path | VARCHAR(255) | | Path to screenshot file |
| data_type | VARCHAR(50) | NOT NULL | Type of data (application, website, etc.) |
| data | TEXT | | Additional JSON data |

## Relationships

### One-to-Many Relationships
- **Policy → Agents**: One policy can have many agents
- **Policy → Agent Groups**: One policy can have many agent groups
- **Agent Group → Agents**: One agent group can have many agents
- **Agent → Monitoring Data**: One agent can have many monitoring records

### Foreign Key Constraints
- `agent_groups.policy_id` → `policies.id`
- `agents.policy_id` → `policies.id`
- `agents.group_id` → `agent_groups.id`
- `monitoring_data.agent_id` → `agents.id`

## Indexes

### Performance Indexes
- `idx_users_username` on `users.username`
- `idx_users_email` on `users.email`
- `idx_users_is_active` on `users.is_active`
- `idx_policies_name` on `policies.name`
- `idx_policies_is_active` on `policies.is_active`
- `idx_policies_monitoring_level` on `policies.monitoring_level`
- `idx_agent_groups_name` on `agent_groups.name`
- `idx_agent_groups_policy_id` on `agent_groups.policy_id`
- `idx_agents_agent_id` on `agents.agent_id`
- `idx_agents_computer_name` on `agents.computer_name`
- `idx_agents_policy_id` on `agents.policy_id`
- `idx_agents_group_id` on `agents.group_id`
- `idx_agents_is_active` on `agents.is_active`
- `idx_agents_last_heartbeat` on `agents.last_heartbeat`
- `idx_monitoring_data_agent_id` on `monitoring_data.agent_id`
- `idx_monitoring_data_timestamp` on `monitoring_data.timestamp`
- `idx_monitoring_data_data_type` on `monitoring_data.data_type`
- `idx_monitoring_data_app_name` on `monitoring_data.app_name`
- `idx_monitoring_data_category` on `monitoring_data.category`

## Triggers

### Automatic Timestamp Updates
- `update_users_updated_at`: Updates `updated_at` when users table is modified
- `update_policies_updated_at`: Updates `updated_at` when policies table is modified
- `update_agent_groups_updated_at`: Updates `updated_at` when agent_groups table is modified
- `update_agents_updated_at`: Updates `updated_at` when agents table is modified

## Data Retention

### Configurable Retention
- Each policy defines `data_retention_days` (default: 30 days)
- Monitoring data is automatically cleaned up based on policy settings
- Cleanup script: `cleanup_old_data.sql`

### Retention Levels
- **Basic**: 7 days retention
- **Standard**: 30 days retention
- **Strict**: 90 days retention

## Sample Data

### Default Users
- **admin**: System administrator (password: admin123)
- **manager**: IT manager (password: admin123)
- **supervisor**: Team supervisor (password: admin123)

### Default Policies
1. **Standard Policy**: Office workers (30 days retention)
2. **Strict Policy**: High-security monitoring (90 days retention)
3. **Minimal Policy**: Trusted employees (7 days retention)
4. **Development Policy**: Development team (14 days retention)

### Default Agent Groups
1. **Office Workers**: General office workers
2. **Management**: Management team
3. **Development Team**: Software development team
4. **Strict Monitoring**: High-security monitoring group

## Database Utilities

### Python Script: `database_utils.py`
```bash
# Initialize database
python database_utils.py init

# Seed with sample data
python database_utils.py seed

# Clean up old data
python database_utils.py cleanup

# Show statistics
python database_utils.py stats

# Reset database
python database_utils.py reset
```

### SQL Scripts
- `init.sql`: Complete database initialization
- `seeds/default_data.sql`: Sample data for testing
- `cleanup_old_data.sql`: Data retention cleanup

## Security Considerations

### Password Security
- Passwords are hashed using bcrypt
- Default password should be changed immediately
- Account lockout after failed attempts

### Data Privacy
- Monitoring data is stored locally
- No external data transmission
- Configurable data retention periods
- Secure deletion of old data

### Access Control
- Role-based access (admin vs regular user)
- JWT token authentication
- Session management

## Performance Optimization

### Query Optimization
- Proper indexing on frequently queried columns
- Foreign key constraints for data integrity
- Efficient data types and column sizes

### Data Management
- Regular cleanup of old data
- Database statistics updates
- Proper transaction handling

## Backup and Recovery

### Backup Strategy
- Regular SQLite database file backups
- Export of critical configuration data
- Version control for schema changes

### Recovery Procedures
- Database file restoration
- Schema recreation from migrations
- Data re-import from backups

## Monitoring and Maintenance

### Health Checks
- Database connectivity tests
- Table integrity verification
- Index performance monitoring

### Maintenance Tasks
- Regular data cleanup
- Statistics updates
- Log file management
- Performance monitoring
