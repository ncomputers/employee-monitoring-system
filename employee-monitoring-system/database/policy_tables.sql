-- Additional Policy Management Tables
-- Policy Violations and History Tracking

-- Policy Violations table
CREATE TABLE IF NOT EXISTS policy_violations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    violation_type VARCHAR(50) NOT NULL, -- 'application', 'website', 'time', 'keystroke', 'screenshot'
    violation_data TEXT, -- JSON data about the violation
    severity VARCHAR(20) DEFAULT 'medium', -- 'low', 'medium', 'high', 'critical'
    is_resolved BOOLEAN DEFAULT 0,
    resolved_at DATETIME,
    resolved_by INTEGER, -- user_id who resolved it
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id),
    FOREIGN KEY (policy_id) REFERENCES policies(id),
    FOREIGN KEY (resolved_by) REFERENCES users(id)
);

-- Policy History table for tracking changes
CREATE TABLE IF NOT EXISTS policy_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    policy_id INTEGER NOT NULL,
    changed_by INTEGER NOT NULL, -- user_id who made the change
    change_type VARCHAR(20) NOT NULL, -- 'created', 'updated', 'deleted', 'assigned', 'unassigned'
    old_values TEXT, -- JSON of old values
    new_values TEXT, -- JSON of new values
    change_reason TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (policy_id) REFERENCES policies(id),
    FOREIGN KEY (changed_by) REFERENCES users(id)
);

-- Policy Templates table
CREATE TABLE IF NOT EXISTS policy_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    template_type VARCHAR(20) NOT NULL, -- 'default', 'strict', 'relaxed', 'custom'
    settings TEXT NOT NULL, -- JSON settings for the template
    is_system_template BOOLEAN DEFAULT 0, -- system templates cannot be deleted
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Policy Compliance Status table
CREATE TABLE IF NOT EXISTS policy_compliance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent_id INTEGER NOT NULL,
    policy_id INTEGER NOT NULL,
    compliance_score REAL DEFAULT 100.0, -- 0-100 compliance score
    last_check DATETIME DEFAULT CURRENT_TIMESTAMP,
    violations_count INTEGER DEFAULT 0,
    last_violation DATETIME,
    status VARCHAR(20) DEFAULT 'compliant', -- 'compliant', 'warning', 'violation', 'critical'
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (agent_id) REFERENCES agents(id),
    FOREIGN KEY (policy_id) REFERENCES policies(id),
    UNIQUE(agent_id, policy_id)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_policy_violations_agent_id ON policy_violations(agent_id);
CREATE INDEX IF NOT EXISTS idx_policy_violations_policy_id ON policy_violations(policy_id);
CREATE INDEX IF NOT EXISTS idx_policy_violations_type ON policy_violations(violation_type);
CREATE INDEX IF NOT EXISTS idx_policy_violations_severity ON policy_violations(severity);
CREATE INDEX IF NOT EXISTS idx_policy_violations_created_at ON policy_violations(created_at);
CREATE INDEX IF NOT EXISTS idx_policy_violations_is_resolved ON policy_violations(is_resolved);

CREATE INDEX IF NOT EXISTS idx_policy_history_policy_id ON policy_history(policy_id);
CREATE INDEX IF NOT EXISTS idx_policy_history_changed_by ON policy_history(changed_by);
CREATE INDEX IF NOT EXISTS idx_policy_history_change_type ON policy_history(change_type);
CREATE INDEX IF NOT EXISTS idx_policy_history_created_at ON policy_history(created_at);

CREATE INDEX IF NOT EXISTS idx_policy_templates_name ON policy_templates(name);
CREATE INDEX IF NOT EXISTS idx_policy_templates_type ON policy_templates(template_type);
CREATE INDEX IF NOT EXISTS idx_policy_templates_is_system ON policy_templates(is_system_template);

CREATE INDEX IF NOT EXISTS idx_policy_compliance_agent_id ON policy_compliance(agent_id);
CREATE INDEX IF NOT EXISTS idx_policy_compliance_policy_id ON policy_compliance(policy_id);
CREATE INDEX IF NOT EXISTS idx_policy_compliance_status ON policy_compliance(status);
CREATE INDEX IF NOT EXISTS idx_policy_compliance_score ON policy_compliance(compliance_score);

-- Create triggers for updated_at timestamps
CREATE TRIGGER IF NOT EXISTS update_policy_templates_updated_at 
    AFTER UPDATE ON policy_templates
    BEGIN
        UPDATE policy_templates SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;

CREATE TRIGGER IF NOT EXISTS update_policy_compliance_updated_at 
    AFTER UPDATE ON policy_compliance
    BEGIN
        UPDATE policy_compliance SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
    END;
