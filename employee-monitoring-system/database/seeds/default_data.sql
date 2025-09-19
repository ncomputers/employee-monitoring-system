-- Default seed data for Employee Monitoring System

-- Insert default admin users
-- Password: admin123 (hashed with bcrypt)
INSERT OR IGNORE INTO users (id, username, email, hashed_password, full_name, is_admin, is_active) 
VALUES 
(1, 'admin', 'admin@company.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/4QZ8K2', 'System Administrator', 1, 1),
(2, 'manager', 'manager@company.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/4QZ8K2', 'IT Manager', 1, 1),
(3, 'supervisor', 'supervisor@company.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/4QZ8K2', 'Team Supervisor', 0, 1);

-- Insert monitoring policies
INSERT OR IGNORE INTO policies (id, name, description, monitoring_level, screenshot_interval, data_retention_days, settings, track_applications, track_websites, track_keystrokes, track_screenshots, track_file_access, allowed_applications, blocked_applications, allowed_websites, blocked_websites, work_hours_start, work_hours_end, work_days) 
VALUES 
(1, 'Standard Policy', 'Standard monitoring policy for office workers', 'standard', 300, 30, '{"idle_timeout": 300, "alert_threshold": 0.8}', 1, 1, 0, 0, 0, '["chrome", "firefox", "edge", "notepad", "word", "excel", "powerpoint", "outlook", "teams", "slack"]', '["tor", "vpn", "gaming"]', '["*.company.com", "*.google.com", "*.microsoft.com", "*.office.com"]', '["*.facebook.com", "*.twitter.com", "*.instagram.com", "*.youtube.com"]', '09:00', '17:00', '[1,2,3,4,5]'),
(2, 'Strict Policy', 'Strict monitoring policy with all features enabled', 'strict', 60, 90, '{"idle_timeout": 120, "alert_threshold": 0.6, "screenshot_quality": "high"}', 1, 1, 1, 1, 1, '["chrome", "firefox", "edge", "notepad", "word", "excel", "powerpoint", "outlook", "teams", "slack", "vscode", "visualstudio"]', '["tor", "vpn", "gaming", "entertainment", "streaming"]', '["*.company.com", "*.google.com", "*.microsoft.com", "*.office.com", "*.github.com", "*.stackoverflow.com"]', '["*.facebook.com", "*.twitter.com", "*.instagram.com", "*.youtube.com", "*.gaming.com", "*.entertainment.com"]', '08:00', '18:00', '[1,2,3,4,5]'),
(3, 'Minimal Policy', 'Minimal monitoring policy for trusted employees', 'basic', 600, 7, '{"idle_timeout": 600, "alert_threshold": 0.9}', 1, 0, 0, 0, 0, '["chrome", "firefox", "edge", "notepad", "word", "excel", "powerpoint", "outlook"]', '[]', '["*.company.com", "*.google.com", "*.microsoft.com"]', '[]', '09:00', '17:00', '[1,2,3,4,5]'),
(4, 'Development Policy', 'Policy for development team with relaxed restrictions', 'standard', 300, 14, '{"idle_timeout": 300, "alert_threshold": 0.7, "allow_development_tools": true}', 1, 1, 0, 0, 0, '["chrome", "firefox", "edge", "vscode", "visualstudio", "intellij", "eclipse", "git", "docker", "postman", "notepad++"]', '["gaming", "entertainment"]', '["*.company.com", "*.google.com", "*.microsoft.com", "*.github.com", "*.stackoverflow.com", "*.docker.com"]', '["*.facebook.com", "*.twitter.com", "*.instagram.com"]', '09:00', '18:00', '[1,2,3,4,5]');

-- Insert agent groups
INSERT OR IGNORE INTO agent_groups (id, name, description, policy_id) 
VALUES 
(1, 'Office Workers', 'General office workers group', 1),
(2, 'Management', 'Management team group', 3),
(3, 'Development Team', 'Software development team', 4),
(4, 'Strict Monitoring', 'High-security monitoring group', 2);

-- Insert sample agents
INSERT OR IGNORE INTO agents (id, agent_id, name, computer_name, ip_address, mac_address, os_version, is_active, policy_id, group_id) 
VALUES 
(1, 'AGENT_DESKTOP001_20240101_1234', 'Desktop-001', 'DESKTOP-001', '192.168.1.100', '00:1B:44:11:3A:B7', 'Windows 11 Pro', 1, 1, 1),
(2, 'AGENT_LAPTOP002_20240101_1235', 'Laptop-002', 'LAPTOP-002', '192.168.1.101', '00:1B:44:11:3A:B8', 'Windows 11 Pro', 1, 2, 4),
(3, 'AGENT_DESKTOP003_20240101_1236', 'Desktop-003', 'DESKTOP-003', '192.168.1.102', '00:1B:44:11:3A:B9', 'Windows 10 Pro', 1, 1, 1),
(4, 'AGENT_DEV001_20240101_1237', 'Dev-Machine-001', 'DEV-MACHINE-001', '192.168.1.103', '00:1B:44:11:3A:BA', 'Windows 11 Pro', 1, 4, 3),
(5, 'AGENT_MGR001_20240101_1238', 'Manager-Laptop', 'MGR-LAPTOP-001', '192.168.1.104', '00:1B:44:11:3A:BB', 'Windows 11 Pro', 1, 3, 2),
(6, 'AGENT_OFFLINE001_20240101_1239', 'Offline-Desktop', 'OFFLINE-DESKTOP', '192.168.1.105', '00:1B:44:11:3A:BC', 'Windows 10 Pro', 0, 1, 1);

-- Insert sample monitoring data (last 7 days)
INSERT OR IGNORE INTO monitoring_data (agent_id, timestamp, app_name, window_title, category, time_spent, keystrokes, mouse_clicks, data_type, data) 
VALUES 
-- Agent 1 (Desktop-001) - Office Worker
(1, datetime('now', '-6 days', '+9 hours'), 'chrome', 'Google Chrome - Company Portal', 'productivity', 1800.0, 150, 45, 'application', '{"memory_usage": 1048576, "cpu_usage": 2.5}'),
(1, datetime('now', '-6 days', '+9 hours', '+30 minutes'), 'excel', 'Workbook1 - Microsoft Excel', 'productivity', 2700.0, 300, 80, 'application', '{"memory_usage": 2097152, "cpu_usage": 5.2}'),
(1, datetime('now', '-6 days', '+10 hours'), 'outlook', 'Inbox - Microsoft Outlook', 'productivity', 900.0, 120, 25, 'application', '{"memory_usage": 1572864, "cpu_usage": 1.8}'),
(1, datetime('now', '-6 days', '+11 hours'), 'teams', 'Microsoft Teams', 'communication', 1200.0, 80, 15, 'application', '{"memory_usage": 3145728, "cpu_usage": 3.1}'),

-- Agent 2 (Laptop-002) - Strict Monitoring
(2, datetime('now', '-5 days', '+8 hours'), 'chrome', 'Google Chrome - Development Portal', 'productivity', 2400.0, 200, 60, 'application', '{"memory_usage": 1048576, "cpu_usage": 2.5}'),
(2, datetime('now', '-5 days', '+8 hours', '+40 minutes'), 'vscode', 'Visual Studio Code', 'development', 3600.0, 500, 120, 'application', '{"memory_usage": 4194304, "cpu_usage": 8.5}'),
(2, datetime('now', '-5 days', '+10 hours'), 'git', 'Git Bash', 'development', 600.0, 100, 20, 'application', '{"memory_usage": 524288, "cpu_usage": 1.2}'),
(2, datetime('now', '-5 days', '+11 hours'), 'docker', 'Docker Desktop', 'development', 1800.0, 50, 10, 'application', '{"memory_usage": 8388608, "cpu_usage": 12.3}'),

-- Agent 3 (Desktop-003) - Office Worker
(3, datetime('now', '-4 days', '+9 hours'), 'word', 'Document1 - Microsoft Word', 'productivity', 2100.0, 400, 90, 'application', '{"memory_usage": 1572864, "cpu_usage": 3.2}'),
(3, datetime('now', '-4 days', '+9 hours', '+35 minutes'), 'powerpoint', 'Presentation1 - Microsoft PowerPoint', 'productivity', 1800.0, 200, 50, 'application', '{"memory_usage": 2097152, "cpu_usage": 4.1}'),
(3, datetime('now', '-4 days', '+10 hours', '+30 minutes'), 'slack', 'Slack', 'communication', 900.0, 150, 30, 'application', '{"memory_usage": 1048576, "cpu_usage": 2.0}'),

-- Agent 4 (Dev-Machine-001) - Development Team
(4, datetime('now', '-3 days', '+9 hours'), 'vscode', 'Visual Studio Code - Project Alpha', 'development', 7200.0, 800, 200, 'application', '{"memory_usage": 6291456, "cpu_usage": 15.2}'),
(4, datetime('now', '-3 days', '+11 hours'), 'chrome', 'Google Chrome - Stack Overflow', 'development', 1800.0, 100, 40, 'application', '{"memory_usage": 1048576, "cpu_usage": 2.5}'),
(4, datetime('now', '-3 days', '+12 hours'), 'postman', 'Postman', 'development', 1200.0, 80, 25, 'application', '{"memory_usage": 2097152, "cpu_usage": 3.8}'),

-- Agent 5 (Manager-Laptop) - Management
(5, datetime('now', '-2 days', '+8 hours'), 'outlook', 'Inbox - Microsoft Outlook', 'productivity', 3600.0, 500, 100, 'application', '{"memory_usage": 1572864, "cpu_usage": 2.1}'),
(5, datetime('now', '-2 days', '+9 hours'), 'teams', 'Microsoft Teams - Management Meeting', 'communication', 1800.0, 50, 15, 'application', '{"memory_usage": 3145728, "cpu_usage": 3.5}'),
(5, datetime('now', '-2 days', '+10 hours'), 'excel', 'Budget Report - Microsoft Excel', 'productivity', 2400.0, 300, 80, 'application', '{"memory_usage": 2097152, "cpu_usage": 4.2}'),

-- Recent activity (today)
(1, datetime('now', '-2 hours'), 'chrome', 'Google Chrome - Company Dashboard', 'productivity', 1200.0, 100, 30, 'application', '{"memory_usage": 1048576, "cpu_usage": 2.1}'),
(2, datetime('now', '-1 hour'), 'vscode', 'Visual Studio Code - Bug Fix', 'development', 1800.0, 250, 60, 'application', '{"memory_usage": 4194304, "cpu_usage": 8.5}'),
(3, datetime('now', '-30 minutes'), 'word', 'Report Draft - Microsoft Word', 'productivity', 900.0, 200, 45, 'application', '{"memory_usage": 1572864, "cpu_usage": 3.2}'),
(4, datetime('now', '-15 minutes'), 'chrome', 'Google Chrome - GitHub', 'development', 600.0, 50, 20, 'application', '{"memory_usage": 1048576, "cpu_usage": 2.0}'),
(5, datetime('now', '-5 minutes'), 'teams', 'Microsoft Teams - Team Standup', 'communication', 300.0, 20, 5, 'application', '{"memory_usage": 3145728, "cpu_usage": 3.1}');
