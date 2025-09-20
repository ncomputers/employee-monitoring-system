/**
 * Policy Dashboard JavaScript
 * Handles policy management functionality
 */

const API_BASE_URL = 'http://localhost:8000/api';

let currentPolicy = null;
let policies = [];
let templates = [];
let violations = [];
let compliance = [];

// Initialize dashboard
document.addEventListener('DOMContentLoaded', function() {
    loadDashboardData();
    setupEventListeners();
});

function setupEventListeners() {
    // Monitoring level change handler
    document.getElementById('monitoringLevel').addEventListener('change', function() {
        updateTrackingSettings();
    });
}

function updateTrackingSettings() {
    const level = document.getElementById('monitoringLevel').value;
    const trackKeystrokes = document.getElementById('trackKeystrokes');
    const trackScreenshots = document.getElementById('trackScreenshots');
    const trackFileAccess = document.getElementById('trackFileAccess');
    
    switch(level) {
        case 'basic':
            trackKeystrokes.checked = false;
            trackScreenshots.checked = false;
            trackFileAccess.checked = false;
            break;
        case 'standard':
            trackKeystrokes.checked = false;
            trackScreenshots.checked = false;
            trackFileAccess.checked = false;
            break;
        case 'strict':
            trackKeystrokes.checked = true;
            trackScreenshots.checked = true;
            trackFileAccess.checked = true;
            break;
        case 'custom':
            // Keep current settings
            break;
    }
}

async function loadDashboardData() {
    try {
        await Promise.all([
            loadPolicies(),
            loadTemplates(),
            loadViolations(),
            loadCompliance(),
            loadStatistics()
        ]);
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showAlert('Error loading dashboard data', 'danger');
    }
}

async function loadPolicies() {
    try {
        const response = await fetch(`${API_BASE_URL}/policies/`);
        if (!response.ok) throw new Error('Failed to load policies');
        
        policies = await response.json();
        renderPolicies();
    } catch (error) {
        console.error('Error loading policies:', error);
    }
}

async function loadTemplates() {
    try {
        const response = await fetch(`${API_BASE_URL}/policies/templates/`);
        if (!response.ok) throw new Error('Failed to load templates');
        
        templates = await response.json();
        renderTemplates();
    } catch (error) {
        console.error('Error loading templates:', error);
    }
}

async function loadViolations() {
    try {
        // Load violations from all policies
        const violationsPromises = policies.map(policy => 
            fetch(`${API_BASE_URL}/policies/${policy.id}/violations/`)
                .then(res => res.json())
                .catch(() => [])
        );
        
        const allViolations = await Promise.all(violationsPromises);
        violations = allViolations.flat();
        renderViolations();
    } catch (error) {
        console.error('Error loading violations:', error);
    }
}

async function loadCompliance() {
    try {
        // Load compliance from all policies
        const compliancePromises = policies.map(policy => 
            fetch(`${API_BASE_URL}/policies/${policy.id}/compliance/`)
                .then(res => res.json())
                .catch(() => [])
        );
        
        const allCompliance = await Promise.all(compliancePromises);
        compliance = allCompliance.flat();
        renderCompliance();
    } catch (error) {
        console.error('Error loading compliance:', error);
    }
}

async function loadStatistics() {
    try {
        // Calculate statistics
        const totalPolicies = policies.length;
        const compliantAgents = compliance.filter(c => c.status === 'compliant').length;
        const violationsCount = violations.filter(v => !v.is_resolved).length;
        const avgCompliance = compliance.length > 0 ? 
            (compliance.reduce((sum, c) => sum + c.compliance_score, 0) / compliance.length).toFixed(1) : 0;
        
        // Update UI
        document.getElementById('totalPolicies').textContent = totalPolicies;
        document.getElementById('compliantAgents').textContent = compliantAgents;
        document.getElementById('violationsCount').textContent = violationsCount;
        document.getElementById('avgCompliance').textContent = avgCompliance + '%';
    } catch (error) {
        console.error('Error loading statistics:', error);
    }
}

function renderPolicies() {
    const container = document.getElementById('policiesList');
    container.innerHTML = '';
    
    if (policies.length === 0) {
        container.innerHTML = '<div class="col-12 text-center text-muted"><p>No policies found</p></div>';
        return;
    }
    
    policies.forEach(policy => {
        const policyCard = createPolicyCard(policy);
        container.appendChild(policyCard);
    });
}

function createPolicyCard(policy) {
    const col = document.createElement('div');
    col.className = 'col-md-6 col-lg-4 mb-4';
    
    const card = document.createElement('div');
    card.className = 'card policy-card h-100';
    card.onclick = () => showPolicyDetails(policy);
    
    const badge = document.createElement('span');
    badge.className = `badge bg-${getMonitoringLevelColor(policy.monitoring_level)} template-badge`;
    badge.textContent = policy.monitoring_level.toUpperCase();
    
    card.innerHTML = `
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <h6 class="card-title">${policy.name}</h6>
                <span class="badge bg-${policy.is_active ? 'success' : 'secondary'}">${policy.is_active ? 'Active' : 'Inactive'}</span>
            </div>
            <p class="card-text text-muted small">${policy.description || 'No description'}</p>
            
            <div class="row text-center mb-3">
                <div class="col-4">
                    <small class="text-muted">Applications</small>
                    <div><i class="fas fa-${policy.track_applications ? 'check text-success' : 'times text-danger'}"></i></div>
                </div>
                <div class="col-4">
                    <small class="text-muted">Websites</small>
                    <div><i class="fas fa-${policy.track_websites ? 'check text-success' : 'times text-danger'}"></i></div>
                </div>
                <div class="col-4">
                    <small class="text-muted">Screenshots</small>
                    <div><i class="fas fa-${policy.track_screenshots ? 'check text-success' : 'times text-danger'}"></i></div>
                </div>
            </div>
            
            <div class="d-flex justify-content-between align-items-center">
                <small class="text-muted">Work Hours: ${policy.work_hours_start} - ${policy.work_hours_end}</small>
                <button class="btn btn-sm btn-outline-primary" onclick="event.stopPropagation(); showPolicyDetails(${JSON.stringify(policy).replace(/"/g, '&quot;')})">
                    <i class="fas fa-eye"></i>
                </button>
            </div>
        </div>
    `;
    
    card.appendChild(badge);
    col.appendChild(card);
    return col;
}

function renderTemplates() {
    const container = document.getElementById('templatesList');
    container.innerHTML = '';
    
    if (templates.length === 0) {
        container.innerHTML = '<div class="col-12 text-center text-muted"><p>No templates found</p></div>';
        return;
    }
    
    templates.forEach(template => {
        const templateCard = createTemplateCard(template);
        container.appendChild(templateCard);
    });
}

function createTemplateCard(template) {
    const col = document.createElement('div');
    col.className = 'col-md-6 col-lg-4 mb-4';
    
    const card = document.createElement('div');
    card.className = 'card policy-card h-100';
    
    const badge = document.createElement('span');
    badge.className = `badge bg-${getTemplateTypeColor(template.template_type)} template-badge`;
    badge.textContent = template.template_type.toUpperCase();
    
    card.innerHTML = `
        <div class="card-body">
            <div class="d-flex justify-content-between align-items-start mb-3">
                <h6 class="card-title">${template.name}</h6>
                ${template.is_system_template ? '<span class="badge bg-info">System</span>' : ''}
            </div>
            <p class="card-text text-muted small">${template.description || 'No description'}</p>
            
            <div class="d-flex justify-content-between align-items-center mt-auto">
                <small class="text-muted">Type: ${template.template_type}</small>
                <button class="btn btn-sm btn-primary" onclick="createPolicyFromTemplate(${template.id})">
                    <i class="fas fa-plus me-1"></i>Use Template
                </button>
            </div>
        </div>
    `;
    
    card.appendChild(badge);
    col.appendChild(card);
    return col;
}

function renderViolations() {
    const container = document.getElementById('violationsList');
    container.innerHTML = '';
    
    if (violations.length === 0) {
        container.innerHTML = '<div class="text-center text-muted"><p>No violations found</p></div>';
        return;
    }
    
    violations.forEach(violation => {
        const violationItem = createViolationItem(violation);
        container.appendChild(violationItem);
    });
}

function createViolationItem(violation) {
    const div = document.createElement('div');
    div.className = `violation-item violation-${violation.severity}`;
    
    div.innerHTML = `
        <div class="d-flex justify-content-between align-items-start">
            <div>
                <h6 class="mb-1">
                    <i class="fas fa-exclamation-triangle me-2"></i>
                    ${violation.violation_type.charAt(0).toUpperCase() + violation.violation_type.slice(1)} Violation
                </h6>
                <p class="mb-1 text-muted small">Agent ID: ${violation.agent_id} | Policy ID: ${violation.policy_id}</p>
                <p class="mb-1">${violation.notes || 'No additional details'}</p>
                <small class="text-muted">${new Date(violation.created_at).toLocaleString()}</small>
            </div>
            <div class="text-end">
                <span class="badge bg-${getSeverityColor(violation.severity)}">${violation.severity.toUpperCase()}</span>
                ${violation.is_resolved ? '<span class="badge bg-success ms-1">RESOLVED</span>' : ''}
            </div>
        </div>
    `;
    
    return div;
}

function renderCompliance() {
    const container = document.getElementById('complianceList');
    container.innerHTML = '';
    
    if (compliance.length === 0) {
        container.innerHTML = '<div class="text-center text-muted"><p>No compliance data found</p></div>';
        return;
    }
    
    compliance.forEach(comp => {
        const complianceItem = createComplianceItem(comp);
        container.appendChild(complianceItem);
    });
}

function createComplianceItem(compliance) {
    const div = document.createElement('div');
    div.className = 'card mb-3';
    
    div.innerHTML = `
        <div class="card-body">
            <div class="row align-items-center">
                <div class="col-md-3">
                    <h6>Agent ${compliance.agent_id}</h6>
                    <small class="text-muted">Policy ${compliance.policy_id}</small>
                </div>
                <div class="col-md-2 text-center">
                    <div class="compliance-score status-${compliance.status}">${compliance.compliance_score.toFixed(1)}</div>
                    <small class="text-muted">Score</small>
                </div>
                <div class="col-md-2 text-center">
                    <span class="badge bg-${getStatusColor(compliance.status)} fs-6">${compliance.status.toUpperCase()}</span>
                </div>
                <div class="col-md-2 text-center">
                    <div class="fs-5">${compliance.violations_count}</div>
                    <small class="text-muted">Violations</small>
                </div>
                <div class="col-md-3">
                    <small class="text-muted">Last Check: ${new Date(compliance.last_check).toLocaleString()}</small>
                </div>
            </div>
        </div>
    `;
    
    return div;
}

function showPolicyDetails(policy) {
    currentPolicy = policy;
    
    const content = document.getElementById('policyDetailsContent');
    content.innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <h6><i class="fas fa-info-circle me-2"></i>Basic Information</h6>
                <table class="table table-sm">
                    <tr><td><strong>Name:</strong></td><td>${policy.name}</td></tr>
                    <tr><td><strong>Description:</strong></td><td>${policy.description || 'No description'}</td></tr>
                    <tr><td><strong>Monitoring Level:</strong></td><td><span class="badge bg-${getMonitoringLevelColor(policy.monitoring_level)}">${policy.monitoring_level.toUpperCase()}</span></td></tr>
                    <tr><td><strong>Status:</strong></td><td><span class="badge bg-${policy.is_active ? 'success' : 'secondary'}">${policy.is_active ? 'Active' : 'Inactive'}</span></td></tr>
                    <tr><td><strong>Created:</strong></td><td>${new Date(policy.created_at).toLocaleString()}</td></tr>
                </table>
            </div>
            <div class="col-md-6">
                <h6><i class="fas fa-cogs me-2"></i>Settings</h6>
                <table class="table table-sm">
                    <tr><td><strong>Screenshot Interval:</strong></td><td>${policy.screenshot_interval}s</td></tr>
                    <tr><td><strong>Data Retention:</strong></td><td>${policy.data_retention_days} days</td></tr>
                    <tr><td><strong>Work Hours:</strong></td><td>${policy.work_hours_start} - ${policy.work_hours_end}</td></tr>
                    <tr><td><strong>Work Days:</strong></td><td>${policy.work_days.join(', ')}</td></tr>
                </table>
            </div>
        </div>
        
        <hr>
        
        <div class="row">
            <div class="col-md-6">
                <h6><i class="fas fa-eye me-2"></i>Tracking Settings</h6>
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" ${policy.track_applications ? 'checked' : ''} disabled>
                    <label class="form-check-label">Track Applications</label>
                </div>
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" ${policy.track_websites ? 'checked' : ''} disabled>
                    <label class="form-check-label">Track Websites</label>
                </div>
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" ${policy.track_keystrokes ? 'checked' : ''} disabled>
                    <label class="form-check-label">Track Keystrokes</label>
                </div>
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" ${policy.track_screenshots ? 'checked' : ''} disabled>
                    <label class="form-check-label">Track Screenshots</label>
                </div>
                <div class="form-check">
                    <input class="form-check-input" type="checkbox" ${policy.track_file_access ? 'checked' : ''} disabled>
                    <label class="form-check-label">Track File Access</label>
                </div>
            </div>
            <div class="col-md-6">
                <h6><i class="fas fa-ban me-2"></i>Restrictions</h6>
                <div class="mb-3">
                    <label class="form-label"><strong>Blocked Applications:</strong></label>
                    <div class="border rounded p-2" style="min-height: 60px;">
                        ${policy.blocked_applications.length > 0 ? policy.blocked_applications.join('<br>') : 'None'}
                    </div>
                </div>
                <div class="mb-3">
                    <label class="form-label"><strong>Blocked Websites:</strong></label>
                    <div class="border rounded p-2" style="min-height: 60px;">
                        ${policy.blocked_websites.length > 0 ? policy.blocked_websites.join('<br>') : 'None'}
                    </div>
                </div>
            </div>
        </div>
    `;
    
    const modal = new bootstrap.Modal(document.getElementById('policyDetailsModal'));
    modal.show();
}

async function createPolicy() {
    try {
        const formData = {
            name: document.getElementById('policyName').value,
            description: document.getElementById('policyDescription').value,
            monitoring_level: document.getElementById('monitoringLevel').value,
            screenshot_interval: parseInt(document.getElementById('screenshotInterval').value),
            data_retention_days: parseInt(document.getElementById('dataRetention').value),
            track_applications: document.getElementById('trackApplications').checked,
            track_websites: document.getElementById('trackWebsites').checked,
            track_keystrokes: document.getElementById('trackKeystrokes').checked,
            track_screenshots: document.getElementById('trackScreenshots').checked,
            track_file_access: document.getElementById('trackFileAccess').checked,
            work_hours_start: document.getElementById('workHoursStart').value,
            work_hours_end: document.getElementById('workHoursEnd').value,
            work_days: Array.from(document.querySelectorAll('input[type="checkbox"]:checked')).map(cb => parseInt(cb.value)),
            blocked_applications: document.getElementById('blockedApplications').value.split('\n').filter(app => app.trim()),
            blocked_websites: document.getElementById('blockedWebsites').value.split('\n').filter(site => site.trim())
        };
        
        const response = await fetch(`${API_BASE_URL}/policies/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create policy');
        }
        
        const newPolicy = await response.json();
        showAlert('Policy created successfully!', 'success');
        
        // Close modal and refresh data
        bootstrap.Modal.getInstance(document.getElementById('createPolicyModal')).hide();
        document.getElementById('createPolicyForm').reset();
        await loadDashboardData();
        
    } catch (error) {
        console.error('Error creating policy:', error);
        showAlert('Error creating policy: ' + error.message, 'danger');
    }
}

async function createPolicyFromTemplate(templateId) {
    const policyName = prompt('Enter policy name:');
    if (!policyName) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/policies/from-template/${templateId}?policy_name=${encodeURIComponent(policyName)}`, {
            method: 'POST'
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create policy from template');
        }
        
        showAlert('Policy created from template successfully!', 'success');
        await loadDashboardData();
        
    } catch (error) {
        console.error('Error creating policy from template:', error);
        showAlert('Error creating policy from template: ' + error.message, 'danger');
    }
}

async function deletePolicy() {
    if (!currentPolicy) return;
    
    if (!confirm(`Are you sure you want to delete the policy "${currentPolicy.name}"?`)) {
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/policies/${currentPolicy.id}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to delete policy');
        }
        
        showAlert('Policy deleted successfully!', 'success');
        bootstrap.Modal.getInstance(document.getElementById('policyDetailsModal')).hide();
        await loadDashboardData();
        
    } catch (error) {
        console.error('Error deleting policy:', error);
        showAlert('Error deleting policy: ' + error.message, 'danger');
    }
}

function filterPolicies(filter) {
    // Implementation for filtering policies
    console.log('Filtering policies by:', filter);
}

function filterViolations(filter) {
    // Implementation for filtering violations
    console.log('Filtering violations by:', filter);
}

// Utility functions
function getMonitoringLevelColor(level) {
    const colors = {
        'basic': 'info',
        'standard': 'primary',
        'strict': 'danger',
        'custom': 'warning'
    };
    return colors[level] || 'secondary';
}

function getTemplateTypeColor(type) {
    const colors = {
        'default': 'primary',
        'strict': 'danger',
        'relaxed': 'success',
        'custom': 'warning'
    };
    return colors[type] || 'secondary';
}

function getSeverityColor(severity) {
    const colors = {
        'low': 'warning',
        'medium': 'info',
        'high': 'danger',
        'critical': 'dark'
    };
    return colors[severity] || 'secondary';
}

function getStatusColor(status) {
    const colors = {
        'compliant': 'success',
        'warning': 'warning',
        'violation': 'danger',
        'critical': 'dark'
    };
    return colors[status] || 'secondary';
}

function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.parentNode.removeChild(alertDiv);
        }
    }, 5000);
}
