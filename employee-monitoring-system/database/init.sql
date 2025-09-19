-- Employee Monitoring System Database Schema
-- SQLite Database Initialization

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT 1,
    is_admin BOOLEAN DEFAULT 0,
    last_login DATETIME,
    login_attempts INTEGER DEFAULT 0,
    locked_until DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Policies table
CREATE TABLE IF NOT EXISTS policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    monitoring_level VARCHAR(20) DEFAULT 'standard',
    screenshot_interval INTEGER DEFAULT 300,
    data_retention_days INTEGER DEFAULT 30,
    settings TEXT DEFAULT '{}',
    is_active BOOLEAN DEFAULT 1,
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
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Agent Groups table
CREATE TABLE IF NOT EXISTS agent_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    policy_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(id)
);

-- Agents table
CREATE TABLE IF NOT EXISTS agents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    computer_name VARCHAR(100) NOT NULL,
    ip_address VARCHAR(45),
    mac_address VARCHAR(17),
    os_version VARCHAR(100),
    is_active BOOLEAN DEFAULT 1,
    last_heartbeat DATETIME,
    policy_id INTEGER,
    group_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(id),
    FOREIGN KEY (group_id) REFERENCES agent_groups(id)
);

-- Monitoring Data table
CREATE TABLE IF NOT EXISTS monitoring_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    app_name VARCHAR(100),
    window_title VARCHAR(255),
    category VARCHAR(50),
    time_spent REAL DEFAULT 0.0,
    keystrokes INTEGER DEFAULT 0,
    mouse_clicks INTEGER DEFAULT 0,
    screenshot_path VARCHAR(255),
    data_type VARCHAR(50) NOT NULL,
    data TEXT,
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_is_active ON users(is_active);

CREATE INDEX IF NOT EXISTS idx_policies_name ON policies(name);
CREATE INDEX IF NOT EXISTS idx_policies_is_active ON policies(is_active);
CREATE INDEX IF NOT EXISTS idx_policies_monitoring_level ON policies(monitoring_level);

CREATE INDEX IF NOT EXISTS idx_agent_groups_name ON agent_groups(name);
CREATE INDEX IF NOT EXISTS idx_agent_groups_policy_id ON agent_groups(policy_id);

CREATE INDEX IF NOT EXISTS idx_agents_agent_id ON agents(agent_id);
CREATE INDEX IF NOT EXISTS idx_agents_computer_name ON agents(computer_name);
CREATE INDEX IF NOT EXISTS idx_agents_policy_id ON agents(policy_id);
CREATE INDEX IF NOT EXISTS idx_agents_group_id ON agents(group_id);
CREATE INDEX IF NOT EXISTS idx_agents_is_active ON agents(is_active);
CREATE INDEX IF NOT EXISTS idx_agents_last_heartbeat ON agents(last_heartbeat);

CREATE INDEX IF NOT EXISTS idx_monitoring_data_agent_id ON monitoring_data(agent_id);
CREATE INDEX IF NOT EXISTS idx_monitoring_data_timestamp ON monitoring_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_monitoring_data_data_type ON monitoring_data(data_type);
CREATE INDEX IF NOT EXISTS idx_monitoring_data_app_name ON monitoring_data(app_name);
CREATE INDEX IF NOT EXISTS idx_monitoring_data_category ON monitoring_data(category);

-- Create triggers for updated_at timestamps
CREATE TRIGGER IF NOT EXISTS update_users_updated_at 
    AFTER UPDATE ON users
    BEGIN
        UPDATE users SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;

CREATE TRIGGER IF NOT EXISTS update_policies_updated_at 
    AFTER UPDATE ON policies
    BEGIN
        UPDATE policies SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;

CREATE TRIGGER IF NOT EXISTS update_agent_groups_updated_at 
    AFTER UPDATE ON agent_groups
    BEGIN
        UPDATE agent_groups SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;

CREATE TRIGGER IF NOT EXISTS update_agents_updated_at 
    AFTER UPDATE ON agents
    BEGIN
        UPDATE agents SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;
