// Dashboard functionality
class Dashboard {
    constructor() {
        this.chart = null;
        this.agents = [];
        this.policies = [];
        this.init();
    }

    async init() {
        // Authentication removed for development
        await this.loadInitialData();
        this.setupEventListeners();
        this.setupWebSocketListeners();
        this.initializeChart();
        this.startPeriodicUpdates();
    }

    async loadInitialData() {
        try {
            // Check if API client is available
            if (typeof api === 'undefined' || !api) {
                console.error('API client not available');
                this.showError('API client not available');
                return;
            }

            // Load agents and policies in parallel
            const [agents, policies] = await Promise.all([
                api.getAgents(),
                api.getPolicies()
            ]);

            this.agents = agents || [];
            this.policies = policies || [];

            this.updateDashboard();
            this.updateAgentsTable();
            this.updateStats();
            this.populatePolicySelect();
            this.populateGeneratedPolicySelect();

        } catch (error) {
            console.error('Failed to load initial data:', error);
            this.showError('Failed to load dashboard data: ' + error.message);
        }
    }

    setupEventListeners() {
        // Navigation
        document.querySelectorAll('[data-page]').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const page = e.target.getAttribute('data-page');
                this.navigateToPage(page);
            });
        });

        // Refresh button
        const refreshBtn = document.getElementById('refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.loadInitialData();
            });
        }

        // Add agent button
        const addAgentBtn = document.getElementById('add-agent-btn');
        if (addAgentBtn) {
            addAgentBtn.addEventListener('click', () => {
                this.showAddAgentModal();
            });
        }

        // Generate agent button
        const generateAgentBtn = document.getElementById('generate-agent-btn');
        if (generateAgentBtn) {
            generateAgentBtn.addEventListener('click', () => {
                this.showGenerateAgentModal();
            });
        }

        // Save agent button
        const saveAgentBtn = document.getElementById('save-agent-btn');
        if (saveAgentBtn) {
            saveAgentBtn.addEventListener('click', () => {
                this.saveAgent();
            });
        }

        // Generate agent form submit
        const generateAgentForm = document.getElementById('generate-agent-form');
        if (generateAgentForm) {
            generateAgentForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.generateAgent();
            });
        }

        // Logout
        const logoutBtn = document.getElementById('logout');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', () => {
                this.logout();
            });
        }
    }

    setupWebSocketListeners() {
        if (typeof wsClient !== 'undefined' && wsClient) {
            wsClient.on('message', (data) => {
                this.handleWebSocketMessage(data);
            });

            wsClient.on('connected', () => {
                console.log('WebSocket connected - dashboard ready');
            });

            wsClient.on('disconnected', () => {
                console.log('WebSocket disconnected - some features may be limited');
            });
        } else {
            console.warn('WebSocket client not available');
        }
    }

    handleWebSocketMessage(data) {
        // Handle real-time updates from WebSocket
        if (data.type === 'agent_heartbeat') {
            this.updateAgentHeartbeat(data.agent_id);
        } else if (data.type === 'monitoring_data') {
            this.addRecentActivity(data);
        } else if (data.type === 'agent_status_change') {
            this.updateAgentStatus(data.agent_id, data.status);
        }
    }

    navigateToPage(page) {
        // Update active nav link
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        document.querySelector(`[data-page="${page}"]`).classList.add('active');

        // Update page title
        const titles = {
            'dashboard': 'Dashboard',
            'agents': 'Agents',
            'policies': 'Policies',
            'reports': 'Reports',
            'settings': 'Settings'
        };
        document.getElementById('page-title').textContent = titles[page] || 'Dashboard';

        // Load page content
        this.loadPageContent(page);
    }

    loadPageContent(page) {
        const content = document.getElementById('page-content');
        
        switch (page) {
            case 'dashboard':
                this.loadDashboardContent();
                break;
            case 'agents':
                this.loadAgentsContent();
                break;
            case 'policies':
                this.loadPoliciesContent();
                break;
            case 'reports':
                this.loadReportsContent();
                break;
            case 'settings':
                this.loadSettingsContent();
                break;
            default:
                this.loadDashboardContent();
        }
    }

    loadDashboardContent() {
        const content = document.getElementById('page-content');
        content.innerHTML = `
            <div class="row">
                <div class="col-xl-8">
                    <div class="card">
                        <div class="card-header">
                            <h5 class="card-title">Real-time Activity</h5>
                        </div>
                        <div class="card-body">
                            <div id="activity-chart" style="height: 300px;">
                                <canvas id="activityCanvas"></canvas>
                            </div>
                        </div>
                    </div>
                </div>
                <div class="col-xl-4">
                    <div class="card">
                        <div class="card-header">
                            <h5 class="card-title">Recent Activity</h5>
                        </div>
                        <div class="card-body">
                            <div id="recent-activity" class="list-group list-group-flush">
                                <!-- Recent activity items will be loaded here -->
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="row mt-4">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header">
                            <h5 class="card-title">Agent Status</h5>
                        </div>
                        <div class="card-body">
                            <div class="table-responsive">
                                <table class="table table-striped" id="agents-table">
                                    <thead>
                                        <tr>
                                            <th>Agent Name</th>
                                            <th>Computer</th>
                                            <th>Status</th>
                                            <th>Last Heartbeat</th>
                                            <th>Policy</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <!-- Agent data will be loaded here -->
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        this.updateAgentsTable();
        this.initializeChart();
    }

    updateDashboard() {
        // Update dashboard with current data
        this.updateStats();
        this.updateAgentsTable();
    }

    updateStats() {
        const activeAgents = this.agents.filter(agent => agent.is_active).length;
        const totalPolicies = this.policies.length;
        const alertsToday = 0; // This would be calculated from monitoring data

        const activeAgentsCount = document.getElementById('active-agents-count');
        const totalPoliciesCount = document.getElementById('total-policies-count');
        const alertsCount = document.getElementById('alerts-count');

        if (activeAgentsCount) activeAgentsCount.textContent = activeAgents;
        if (totalPoliciesCount) totalPoliciesCount.textContent = totalPolicies;
        if (alertsCount) alertsCount.textContent = alertsToday;
    }

    updateAgentsTable() {
        const tbody = document.querySelector('#agents-table tbody');
        if (!tbody) return;

        tbody.innerHTML = this.agents.map(agent => {
            const statusClass = agent.is_active ? 'status-online' : 'status-offline';
            const statusText = agent.is_active ? 'Online' : 'Offline';
            const lastHeartbeat = agent.last_heartbeat ? 
                new Date(agent.last_heartbeat).toLocaleString() : 'Never';
            const policyName = agent.policy_id ? 
                this.policies.find(p => p.id === agent.policy_id)?.name || 'Unknown' : 'No Policy';

            return `
                <tr>
                    <td>${agent.name}</td>
                    <td>${agent.computer_name}</td>
                    <td><span class="${statusClass}">${statusText}</span></td>
                    <td>${lastHeartbeat}</td>
                    <td>${policyName}</td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary" onclick="dashboard.viewAgent(${agent.id})">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-warning" onclick="dashboard.editAgent(${agent.id})">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="dashboard.deleteAgent(${agent.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }

    initializeChart() {
        const ctx = document.getElementById('activityCanvas');
        if (!ctx) return;

        if (this.chart) {
            this.chart.destroy();
        }

        this.chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: this.generateTimeLabels(),
                datasets: [{
                    label: 'Active Agents',
                    data: this.generateActivityData(),
                    borderColor: 'rgb(75, 192, 192)',
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    generateTimeLabels() {
        const labels = [];
        const now = new Date();
        for (let i = 23; i >= 0; i--) {
            const time = new Date(now.getTime() - i * 60 * 60 * 1000);
            labels.push(time.getHours() + ':00');
        }
        return labels;
    }

    generateActivityData() {
        // Generate sample data - in real implementation, this would come from monitoring data
        return Array.from({ length: 24 }, () => Math.floor(Math.random() * 10) + 5);
    }

    showAddAgentModal() {
        const modalElement = document.getElementById('addAgentModal');
        if (modalElement) {
            const modal = new bootstrap.Modal(modalElement);
            modal.show();
        }
    }

    showGenerateAgentModal() {
        const modalElement = document.getElementById('generateAgentModal');
        if (modalElement) {
            const modal = new bootstrap.Modal(modalElement);
            modal.show();
        }
    }

    async saveAgent() {
        const form = document.getElementById('add-agent-form');
        if (!form) return;

        const agentName = document.getElementById('agent-name');
        const computerName = document.getElementById('computer-name');
        const policySelect = document.getElementById('policy-select');

        if (!agentName || !computerName) {
            this.showError('Required fields are missing');
            return;
        }

        const agentData = {
            agent_id: 'AGENT_' + Date.now(),
            name: agentName.value,
            computer_name: computerName.value,
            policy_id: policySelect ? policySelect.value || null : null
        };

        try {
            await api.createAgent(agentData);
            this.showSuccess('Agent created successfully');
            const modalInstance = bootstrap.Modal.getInstance(document.getElementById('addAgentModal'));
            if (modalInstance) {
                modalInstance.hide();
            }
            form.reset();
            this.loadInitialData();
        } catch (error) {
            this.showError('Failed to create agent: ' + error.message);
        }
    }

    async generateAgent() {
        const form = document.getElementById('generate-agent-form');
        if (!form) return;

        const serverUrl = document.getElementById('server-url');
        const agentName = document.getElementById('generated-agent-name');
        const computerName = document.getElementById('generated-computer-name');
        const version = document.getElementById('agent-version');
        const policySelect = document.getElementById('generated-policy-select');

        if (!serverUrl || !version) {
            this.showError('Required fields are missing');
            return;
        }

        const generationData = {
            server_url: serverUrl.value,
            agent_name: agentName ? agentName.value : '',
            computer_name: computerName ? computerName.value : '',
            version: version.value,
            capabilities: {
                track_applications: document.getElementById('track-applications')?.checked || false,
                track_websites: document.getElementById('track-websites')?.checked || false,
                track_keystrokes: document.getElementById('track-keystrokes')?.checked || false,
                track_screenshots: document.getElementById('track-screenshots')?.checked || false,
                track_file_access: document.getElementById('track-file-access')?.checked || false
            },
            policy_id: policySelect ? policySelect.value || null : null,
            include_installer: document.getElementById('include-installer')?.checked || false,
            include_config: document.getElementById('include-config')?.checked || false
        };

        try {
            // Show loading state
            const generateBtn = document.getElementById('generate-agent-submit');
            const originalText = generateBtn ? generateBtn.innerHTML : '';
            if (generateBtn) {
                generateBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Generating...';
                generateBtn.disabled = true;
            }

            const result = await api.generateAgent(generationData);
            
            if (result.success) {
                this.showSuccess('Agent generated successfully!');
                this.showAgentDownloadModal(result);
                const modalInstance = bootstrap.Modal.getInstance(document.getElementById('generateAgentModal'));
                if (modalInstance) {
                    modalInstance.hide();
                }
                form.reset();
                this.loadInitialData();
            } else {
                this.showError('Failed to generate agent: ' + (result.error || result.message));
            }
        } catch (error) {
            this.showError('Failed to generate agent: ' + error.message);
        } finally {
            // Reset button state
            const generateBtn = document.getElementById('generate-agent-submit');
            if (generateBtn) {
                generateBtn.innerHTML = originalText;
                generateBtn.disabled = false;
            }
        }
    }

    showAgentDownloadModal(generationResult) {
        const modalHtml = `
            <div class="modal fade" id="agentDownloadModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Agent Generated Successfully</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="alert alert-success">
                                <i class="fas fa-check-circle me-2"></i>
                                Agent generated successfully! You can now download the files.
                            </div>
                            
                            <div class="row">
                                <div class="col-md-6">
                                    <h6>Generated Files:</h6>
                                    <ul class="list-group list-group-flush">
                                        ${generationResult.generated_files.map(file => 
                                            `<li class="list-group-item d-flex justify-content-between align-items-center">
                                                <span>${file}</span>
                                                <span class="badge bg-primary rounded-pill">Ready</span>
                                            </li>`
                                        ).join('')}
                                    </ul>
                                </div>
                                <div class="col-md-6">
                                    <h6>Download Links:</h6>
                                    <div class="d-grid gap-2">
                                        ${generationResult.download_urls ? Object.entries(generationResult.download_urls).map(([type, url]) => 
                                            `<a href="${url}" class="btn btn-outline-primary btn-sm" download>
                                                <i class="fas fa-download me-1"></i>Download ${type.replace('_', ' ').toUpperCase()}
                                            </a>`
                                        ).join('') : ''}
                                    </div>
                                </div>
                            </div>
                            
                            <div class="mt-3">
                                <h6>Installation Instructions:</h6>
                                <ol>
                                    <li>Download all files to the target computer</li>
                                    <li>Run the installer script (install-agent.bat or install-agent.ps1)</li>
                                    <li>The agent will automatically register with the server</li>
                                    <li>Monitor the agent status in the dashboard</li>
                                </ol>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.getElementById('agentDownloadModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // Add new modal to body
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        
        // Show modal
        const modalElement = document.getElementById('agentDownloadModal');
        if (modalElement) {
            const modal = new bootstrap.Modal(modalElement);
            modal.show();
        }
    }

    populatePolicySelect() {
        const select = document.getElementById('policy-select');
        if (select) {
            select.innerHTML = '<option value="">Select a policy</option>';
            this.policies.forEach(policy => {
                const option = document.createElement('option');
                option.value = policy.id;
                option.textContent = policy.name;
                select.appendChild(option);
            });
        }
    }

    populateGeneratedPolicySelect() {
        const select = document.getElementById('generated-policy-select');
        if (select) {
            select.innerHTML = '<option value="">Select a policy (optional)</option>';
            this.policies.forEach(policy => {
                const option = document.createElement('option');
                option.value = policy.id;
                option.textContent = policy.name;
                select.appendChild(option);
            });
        }
    }

    startPeriodicUpdates() {
        // Update dashboard every 30 seconds
        setInterval(() => {
            this.loadInitialData();
        }, 30000);
    }

    showSuccess(message) {
        this.showAlert(message, 'success');
    }

    showError(message) {
        this.showAlert(message, 'danger');
    }

    showAlert(message, type) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        const container = document.querySelector('.container-fluid');
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    // Authentication removed for development
}

// Initialize dashboard when page loads
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new Dashboard();
});
