-- Migration 001: Initial Schema
-- This migration creates the initial database schema

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- Users table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT 1,
    is_admin BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Agent Groups table
CREATE TABLE agent_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Policies table
CREATE TABLE policies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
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

-- Agents table
CREATE TABLE agents (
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
CREATE TABLE monitoring_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    data_type VARCHAR(50) NOT NULL,
    data TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id)
);

-- Create indexes
CREATE INDEX idx_agents_agent_id ON agents(agent_id);
CREATE INDEX idx_agents_computer_name ON agents(computer_name);
CREATE INDEX idx_agents_policy_id ON agents(policy_id);
CREATE INDEX idx_agents_group_id ON agents(group_id);
CREATE INDEX idx_agents_is_active ON agents(is_active);
CREATE INDEX idx_agents_last_heartbeat ON agents(last_heartbeat);

CREATE INDEX idx_monitoring_data_agent_id ON monitoring_data(agent_id);
CREATE INDEX idx_monitoring_data_data_type ON monitoring_data(data_type);
CREATE INDEX idx_monitoring_data_timestamp ON monitoring_data(timestamp);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);
