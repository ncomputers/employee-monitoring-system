// Dashboard functionality
class Dashboard {
    constructor() {
        this.chart = null;
        this.agents = [];
        this.policies = [];
        this.init();
    }

    async init() {
        await this.loadInitialData();
        this.setupEventListeners();
        this.setupWebSocketListeners();
        this.initializeChart();
        this.startPeriodicUpdates();
    }

    async loadInitialData() {
        try {
            // Load agents and policies in parallel
            const [agents, policies] = await Promise.all([
                api.getAgents(),
                api.getPolicies()
            ]);

            this.agents = agents;
            this.policies = policies;

            this.updateDashboard();
            this.updateAgentsTable();
            this.updateStats();
            this.populatePolicySelect();

        } catch (error) {
            console.error('Failed to load initial data:', error);
            this.showError('Failed to load dashboard data');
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
        document.getElementById('refresh-btn').addEventListener('click', () => {
            this.loadInitialData();
        });

        // Add agent button
        document.getElementById('add-agent-btn').addEventListener('click', () => {
            this.showAddAgentModal();
        });

        // Save agent button
        document.getElementById('save-agent-btn').addEventListener('click', () => {
            this.saveAgent();
        });

        // Logout
        document.getElementById('logout').addEventListener('click', () => {
            this.logout();
        });
    }

    setupWebSocketListeners() {
        wsClient.on('message', (data) => {
            this.handleWebSocketMessage(data);
        });

        wsClient.on('connected', () => {
            console.log('WebSocket connected - dashboard ready');
        });

        wsClient.on('disconnected', () => {
            console.log('WebSocket disconnected - some features may be limited');
        });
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

        document.getElementById('active-agents-count').textContent = activeAgents;
        document.getElementById('total-policies-count').textContent = totalPolicies;
        document.getElementById('alerts-count').textContent = alertsToday;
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
        const modal = new bootstrap.Modal(document.getElementById('addAgentModal'));
        modal.show();
    }

    async saveAgent() {
        const form = document.getElementById('add-agent-form');
        const formData = new FormData(form);
        
        const agentData = {
            agent_id: 'AGENT_' + Date.now(),
            name: document.getElementById('agent-name').value,
            computer_name: document.getElementById('computer-name').value,
            policy_id: document.getElementById('policy-select').value || null
        };

        try {
            await api.createAgent(agentData);
            this.showSuccess('Agent created successfully');
            bootstrap.Modal.getInstance(document.getElementById('addAgentModal')).hide();
            form.reset();
            this.loadInitialData();
        } catch (error) {
            this.showError('Failed to create agent: ' + error.message);
        }
    }

    populatePolicySelect() {
        const select = document.getElementById('policy-select');
        select.innerHTML = '<option value="">Select a policy</option>';
        this.policies.forEach(policy => {
            const option = document.createElement('option');
            option.value = policy.id;
            option.textContent = policy.name;
            select.appendChild(option);
        });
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

    async logout() {
        try {
            await api.logout();
            window.location.href = '/login.html';
        } catch (error) {
            console.error('Logout failed:', error);
            // Force logout even if API call fails
            window.location.href = '/login.html';
        }
    }
}

// Initialize dashboard when page loads
let dashboard;
document.addEventListener('DOMContentLoaded', () => {
    dashboard = new Dashboard();
});
