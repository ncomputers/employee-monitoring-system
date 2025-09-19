-- Data Retention Cleanup Script
-- This script removes monitoring data older than the retention period defined in policies

-- Create a view to get retention days for each agent based on their policy
CREATE VIEW IF NOT EXISTS agent_retention AS
SELECT 
    a.id as agent_id,
    a.agent_id as agent_name,
    COALESCE(p.data_retention_days, 30) as retention_days
FROM agents a
LEFT JOIN policies p ON a.policy_id = p.id;

-- Delete monitoring data older than retention period
DELETE FROM monitoring_data 
WHERE id IN (
    SELECT md.id 
    FROM monitoring_data md
    JOIN agent_retention ar ON md.agent_id = ar.agent_id
    WHERE md.timestamp < datetime('now', '-' || ar.retention_days || ' days')
);

-- Clean up old user sessions (if you have a sessions table)
-- DELETE FROM user_sessions WHERE created_at < datetime('now', '-30 days');

-- Clean up old audit logs (if you have an audit_logs table)
-- DELETE FROM audit_logs WHERE created_at < datetime('now', '-90 days');

-- Update statistics after cleanup
ANALYZE;

-- Show cleanup summary
SELECT 
    'monitoring_data' as table_name,
    COUNT(*) as remaining_records,
    MIN(timestamp) as oldest_record,
    MAX(timestamp) as newest_record
FROM monitoring_data
UNION ALL
SELECT 
    'agents' as table_name,
    COUNT(*) as remaining_records,
    MIN(created_at) as oldest_record,
    MAX(created_at) as newest_record
FROM agents
UNION ALL
SELECT 
    'policies' as table_name,
    COUNT(*) as remaining_records,
    MIN(created_at) as oldest_record,
    MAX(created_at) as newest_record
FROM policies;
