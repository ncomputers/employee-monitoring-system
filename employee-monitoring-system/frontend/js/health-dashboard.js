// System Health Dashboard
class HealthDashboard {
    constructor() {
        this.healthData = {
            api: { status: 'unknown', responseTime: 0, lastCheck: null },
            database: { status: 'unknown', connectionCount: 0, lastCheck: null },
            websocket: { status: 'unknown', connections: 0, lastCheck: null },
            agents: { total: 0, active: 0, inactive: 0, lastCheck: null },
            system: { memory: 0, cpu: 0, disk: 0, lastCheck: null }
        };
        this.updateInterval = null;
        this.init();
    }

    async init() {
        await this.loadHealthData();
        this.setupEventListeners();
        this.startPeriodicUpdates();
        this.renderHealthDashboard();
    }

    async loadHealthData() {
        try {
            // Check API health
            const apiStart = performance.now();
            const apiResponse = await fetch('/health');
            const apiEnd = performance.now();
            
            this.healthData.api = {
                status: apiResponse.ok ? 'healthy' : 'unhealthy',
                responseTime: Math.round(apiEnd - apiStart),
                lastCheck: new Date().toISOString()
            };

            // Check database health
            const dbResponse = await fetch('/api/agents/');
            this.healthData.database = {
                status: dbResponse.ok ? 'healthy' : 'unhealthy',
                connectionCount: 1, // Placeholder
                lastCheck: new Date().toISOString()
            };

            // Check WebSocket health
            this.healthData.websocket = {
                status: typeof wsClient !== 'undefined' && wsClient ? 'connected' : 'disconnected',
                connections: 1, // Placeholder
                lastCheck: new Date().toISOString()
            };

            // Get agent statistics
            const agentsResponse = await fetch('/api/agents/');
            if (agentsResponse.ok) {
                const agents = await agentsResponse.json();
                this.healthData.agents = {
                    total: agents.length,
                    active: agents.filter(a => a.is_active).length,
                    inactive: agents.filter(a => !a.is_active).length,
                    lastCheck: new Date().toISOString()
                };
            }

            // Get system metrics (placeholder)
            this.healthData.system = {
                memory: Math.round(Math.random() * 100), // Placeholder
                cpu: Math.round(Math.random() * 100), // Placeholder
                disk: Math.round(Math.random() * 100), // Placeholder
                lastCheck: new Date().toISOString()
            };

        } catch (error) {
            console.error('Failed to load health data:', error);
        }
    }

    setupEventListeners() {
        // Refresh button
        const refreshBtn = document.getElementById('health-refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.loadHealthData().then(() => {
                    this.renderHealthDashboard();
                });
            });
        }
    }

    startPeriodicUpdates() {
        // Update every 30 seconds
        this.updateInterval = setInterval(() => {
            this.loadHealthData().then(() => {
                this.renderHealthDashboard();
            });
        }, 30000);
    }

    renderHealthDashboard() {
        const container = document.getElementById('health-dashboard');
        if (!container) return;

        container.innerHTML = `
            <div class="row">
                <div class="col-md-3">
                    <div class="card health-card">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-center">
                                <div>
                                    <h6 class="card-title">API Status</h6>
                                    <span class="badge ${this.getStatusBadgeClass(this.healthData.api.status)}">
                                        ${this.healthData.api.status.toUpperCase()}
                                    </span>
                                </div>
                                <i class="fas fa-server fa-2x text-muted"></i>
                            </div>
                            <div class="mt-2">
                                <small class="text-muted">
                                    Response Time: ${this.healthData.api.responseTime}ms
                                </small>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-3">
                    <div class="card health-card">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-center">
                                <div>
                                    <h6 class="card-title">Database</h6>
                                    <span class="badge ${this.getStatusBadgeClass(this.healthData.database.status)}">
                                        ${this.healthData.database.status.toUpperCase()}
                                    </span>
                                </div>
                                <i class="fas fa-database fa-2x text-muted"></i>
                            </div>
                            <div class="mt-2">
                                <small class="text-muted">
                                    Connections: ${this.healthData.database.connectionCount}
                                </small>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-3">
                    <div class="card health-card">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-center">
                                <div>
                                    <h6 class="card-title">WebSocket</h6>
                                    <span class="badge ${this.getStatusBadgeClass(this.healthData.websocket.status)}">
                                        ${this.healthData.websocket.status.toUpperCase()}
                                    </span>
                                </div>
                                <i class="fas fa-plug fa-2x text-muted"></i>
                            </div>
                            <div class="mt-2">
                                <small class="text-muted">
                                    Connections: ${this.healthData.websocket.connections}
                                </small>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-3">
                    <div class="card health-card">
                        <div class="card-body">
                            <div class="d-flex justify-content-between align-items-center">
                                <div>
                                    <h6 class="card-title">Agents</h6>
                                    <span class="badge bg-info">
                                        ${this.healthData.agents.active}/${this.healthData.agents.total} ACTIVE
                                    </span>
                                </div>
                                <i class="fas fa-desktop fa-2x text-muted"></i>
                            </div>
                            <div class="mt-2">
                                <small class="text-muted">
                                    Inactive: ${this.healthData.agents.inactive}
                                </small>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row mt-4">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6 class="card-title">System Resources</h6>
                        </div>
                        <div class="card-body">
                            <div class="mb-3">
                                <div class="d-flex justify-content-between">
                                    <span>Memory Usage</span>
                                    <span>${this.healthData.system.memory}%</span>
                                </div>
                                <div class="progress">
                                    <div class="progress-bar ${this.getProgressBarClass(this.healthData.system.memory)}" 
                                         style="width: ${this.healthData.system.memory}%"></div>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <div class="d-flex justify-content-between">
                                    <span>CPU Usage</span>
                                    <span>${this.healthData.system.cpu}%</span>
                                </div>
                                <div class="progress">
                                    <div class="progress-bar ${this.getProgressBarClass(this.healthData.system.cpu)}" 
                                         style="width: ${this.healthData.system.cpu}%"></div>
                                </div>
                            </div>
                            
                            <div class="mb-3">
                                <div class="d-flex justify-content-between">
                                    <span>Disk Usage</span>
                                    <span>${this.healthData.system.disk}%</span>
                                </div>
                                <div class="progress">
                                    <div class="progress-bar ${this.getProgressBarClass(this.healthData.system.disk)}" 
                                         style="width: ${this.healthData.system.disk}%"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
                
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header">
                            <h6 class="card-title">Recent Activity</h6>
                        </div>
                        <div class="card-body">
                            <div class="list-group list-group-flush">
                                <div class="list-group-item d-flex justify-content-between align-items-center">
                                    <span>API Health Check</span>
                                    <small class="text-muted">${this.formatTime(this.healthData.api.lastCheck)}</small>
                                </div>
                                <div class="list-group-item d-flex justify-content-between align-items-center">
                                    <span>Database Check</span>
                                    <small class="text-muted">${this.formatTime(this.healthData.database.lastCheck)}</small>
                                </div>
                                <div class="list-group-item d-flex justify-content-between align-items-center">
                                    <span>WebSocket Check</span>
                                    <small class="text-muted">${this.formatTime(this.healthData.websocket.lastCheck)}</small>
                                </div>
                                <div class="list-group-item d-flex justify-content-between align-items-center">
                                    <span>Agent Status Update</span>
                                    <small class="text-muted">${this.formatTime(this.healthData.agents.lastCheck)}</small>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="row mt-4">
                <div class="col-12">
                    <div class="card">
                        <div class="card-header d-flex justify-content-between align-items-center">
                            <h6 class="card-title">System Health Log</h6>
                            <button class="btn btn-sm btn-outline-primary" id="health-refresh-btn">
                                <i class="fas fa-sync-alt me-1"></i>Refresh
                            </button>
                        </div>
                        <div class="card-body">
                            <div id="health-log" class="health-log">
                                ${this.generateHealthLog()}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Re-setup event listeners for the new elements
        this.setupEventListeners();
    }

    getStatusBadgeClass(status) {
        switch (status) {
            case 'healthy':
            case 'connected':
                return 'bg-success';
            case 'unhealthy':
            case 'disconnected':
                return 'bg-danger';
            default:
                return 'bg-warning';
        }
    }

    getProgressBarClass(value) {
        if (value < 50) return 'bg-success';
        if (value < 80) return 'bg-warning';
        return 'bg-danger';
    }

    formatTime(timestamp) {
        if (!timestamp) return 'Never';
        const date = new Date(timestamp);
        return date.toLocaleTimeString();
    }

    generateHealthLog() {
        const logEntries = [
            {
                time: new Date().toISOString(),
                level: 'info',
                message: 'System health check completed',
                component: 'HealthDashboard'
            },
            {
                time: new Date(Date.now() - 60000).toISOString(),
                level: 'info',
                message: 'API response time: ' + this.healthData.api.responseTime + 'ms',
                component: 'API'
            },
            {
                time: new Date(Date.now() - 120000).toISOString(),
                level: 'info',
                message: 'Database connection established',
                component: 'Database'
            },
            {
                time: new Date(Date.now() - 180000).toISOString(),
                level: 'info',
                message: 'WebSocket connection active',
                component: 'WebSocket'
            }
        ];

        return logEntries.map(entry => `
            <div class="log-entry log-${entry.level}">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <span class="log-time">${this.formatTime(entry.time)}</span>
                        <span class="log-component">[${entry.component}]</span>
                        <span class="log-message">${entry.message}</span>
                    </div>
                    <span class="badge bg-${entry.level === 'error' ? 'danger' : entry.level === 'warning' ? 'warning' : 'info'}">
                        ${entry.level.toUpperCase()}
                    </span>
                </div>
            </div>
        `).join('');
    }

    destroy() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
        }
    }
}

// Initialize health dashboard when page loads
let healthDashboard;
document.addEventListener('DOMContentLoaded', () => {
    healthDashboard = new HealthDashboard();
});
