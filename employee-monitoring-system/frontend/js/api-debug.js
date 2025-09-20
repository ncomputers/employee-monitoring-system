// API Debug Tool JavaScript
class APIDebugTool {
    constructor() {
        this.apiBaseUrl = 'http://localhost:8000';
        this.testResults = [];
        this.apiEndpoints = this.initializeEndpoints();
        this.init();
    }

    init() {
        this.renderAPICategories();
        this.setupEventListeners();
        this.updateStatistics();
    }

    initializeEndpoints() {
        return {
            'Authentication': [
                {
                    method: 'POST',
                    path: '/api/auth/login',
                    description: 'User login authentication',
                    category: 'Authentication',
                    requiresAuth: false,
                    testData: {
                        username: 'admin',
                        password: 'password'
                    }
                },
                {
                    method: 'POST',
                    path: '/api/auth/register',
                    description: 'User registration',
                    category: 'Authentication',
                    requiresAuth: false,
                    testData: {
                        username: 'testuser',
                        email: 'test@example.com',
                        password: 'password123'
                    }
                },
                {
                    method: 'GET',
                    path: '/api/auth/me',
                    description: 'Get current user information',
                    category: 'Authentication',
                    requiresAuth: true
                }
            ],
            'Agents': [
                {
                    method: 'GET',
                    path: '/api/agents/',
                    description: 'Get all agents',
                    category: 'Agents',
                    requiresAuth: false
                },
                {
                    method: 'POST',
                    path: '/api/agents/register',
                    description: 'Register a new agent',
                    category: 'Agents',
                    requiresAuth: false,
                    testData: {
                        agent_id: 'TEST_AGENT_' + Date.now(),
                        name: 'Test Agent',
                        computer_name: 'TEST-COMPUTER',
                        ip_address: '127.0.0.1',
                        os_version: 'Windows 10',
                        version: '1.0.0',
                        capabilities: {
                            track_applications: true,
                            track_websites: true,
                            track_keystrokes: false,
                            track_screenshots: false,
                            track_file_access: false
                        }
                    }
                },
                {
                    method: 'GET',
                    path: '/api/agents/{agent_id}',
                    description: 'Get specific agent by ID',
                    category: 'Agents',
                    requiresAuth: false,
                    dynamicPath: true
                },
                {
                    method: 'PUT',
                    path: '/api/agents/{agent_id}',
                    description: 'Update agent information',
                    category: 'Agents',
                    requiresAuth: false,
                    dynamicPath: true,
                    testData: {
                        name: 'Updated Agent Name',
                        is_active: true
                    }
                },
                {
                    method: 'DELETE',
                    path: '/api/agents/{agent_id}',
                    description: 'Delete an agent',
                    category: 'Agents',
                    requiresAuth: false,
                    dynamicPath: true
                },
                {
                    method: 'POST',
                    path: '/api/agents/{agent_id}/heartbeat',
                    description: 'Update agent heartbeat',
                    category: 'Agents',
                    requiresAuth: false,
                    dynamicPath: true
                }
            ],
            'Policies': [
                {
                    method: 'GET',
                    path: '/api/policies/',
                    description: 'Get all policies',
                    category: 'Policies',
                    requiresAuth: false
                },
                {
                    method: 'POST',
                    path: '/api/policies/',
                    description: 'Create a new policy',
                    category: 'Policies',
                    requiresAuth: false,
                    testData: {
                        name: 'Test Policy',
                        description: 'A test policy for debugging',
                        rules: {
                            allowed_applications: ['notepad.exe', 'chrome.exe'],
                            blocked_websites: ['facebook.com', 'twitter.com'],
                            work_hours: {
                                start: '09:00',
                                end: '17:00',
                                days: [1, 2, 3, 4, 5]
                            }
                        }
                    }
                },
                {
                    method: 'GET',
                    path: '/api/policies/{policy_id}',
                    description: 'Get specific policy by ID',
                    category: 'Policies',
                    requiresAuth: false,
                    dynamicPath: true
                },
                {
                    method: 'PUT',
                    path: '/api/policies/{policy_id}',
                    description: 'Update policy information',
                    category: 'Policies',
                    requiresAuth: false,
                    dynamicPath: true,
                    testData: {
                        name: 'Updated Policy Name',
                        description: 'Updated policy description'
                    }
                },
                {
                    method: 'DELETE',
                    path: '/api/policies/{policy_id}',
                    description: 'Delete a policy',
                    category: 'Policies',
                    requiresAuth: false,
                    dynamicPath: true
                }
            ],
            'Monitoring': [
                {
                    method: 'GET',
                    path: '/api/monitoring/data/{agent_id}',
                    description: 'Get monitoring data for specific agent',
                    category: 'Monitoring',
                    requiresAuth: false,
                    dynamicPath: true,
                    queryParams: {
                        hours: 24,
                        data_type: null
                    }
                },
                {
                    method: 'POST',
                    path: '/api/monitoring/data',
                    description: 'Create monitoring data entry',
                    category: 'Monitoring',
                    requiresAuth: false,
                    testData: {
                        agent_id: 1,
                        data_type: 'system_info',
                        data: {
                            machine_name: 'TEST-MACHINE',
                            user_name: 'testuser',
                            timestamp: new Date().toISOString()
                        },
                        timestamp: new Date().toISOString()
                    }
                },
                {
                    method: 'POST',
                    path: '/api/monitoring/data/bulk',
                    description: 'Bulk create monitoring data',
                    category: 'Monitoring',
                    requiresAuth: false,
                    testData: {
                        agent_id: 'TEST_AGENT_123',
                        timestamp: new Date().toISOString(),
                        data: [
                            {
                                data_type: 'system_info',
                                data: {
                                    machine_name: 'TEST-MACHINE',
                                    user_name: 'testuser'
                                },
                                timestamp: new Date().toISOString()
                            }
                        ]
                    }
                },
                {
                    method: 'GET',
                    path: '/api/monitoring/stats/{agent_id}',
                    description: 'Get agent statistics',
                    category: 'Monitoring',
                    requiresAuth: false,
                    dynamicPath: true
                }
            ],
            'System': [
                {
                    method: 'GET',
                    path: '/health',
                    description: 'Health check endpoint',
                    category: 'System',
                    requiresAuth: false
                },
                {
                    method: 'GET',
                    path: '/',
                    description: 'API root endpoint',
                    category: 'System',
                    requiresAuth: false
                }
            ]
        };
    }

    setupEventListeners() {
        // Search functionality
        document.getElementById('searchInput').addEventListener('input', (e) => {
            this.filterEndpoints();
        });

        // Filter functionality
        document.getElementById('methodFilter').addEventListener('change', (e) => {
            this.filterEndpoints();
        });

        document.getElementById('statusFilter').addEventListener('change', (e) => {
            this.filterEndpoints();
        });
    }

    renderAPICategories() {
        const container = document.getElementById('apiCategories');
        let html = '';

        Object.entries(this.apiEndpoints).forEach(([categoryName, endpoints]) => {
            html += `
                <div class="category-header">
                    <h4><i class="fas fa-folder me-2"></i>${categoryName} APIs</h4>
                    <p class="mb-0">${endpoints.length} endpoints available</p>
                </div>
                <div class="row" id="category-${categoryName.toLowerCase()}">
                    ${endpoints.map(endpoint => this.renderEndpoint(endpoint)).join('')}
                </div>
            `;
        });

        container.innerHTML = html;
    }

    renderEndpoint(endpoint) {
        const status = this.getEndpointStatus(endpoint);
        const statusClass = this.getStatusClass(status);
        const methodClass = `method-${endpoint.method.toLowerCase()}`;
        
        return `
            <div class="col-md-6 col-lg-4">
                <div class="api-endpoint ${statusClass}" data-endpoint="${endpoint.path}" data-method="${endpoint.method}" data-status="${status}">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start mb-2">
                            <div>
                                <span class="method-badge ${methodClass}">${endpoint.method}</span>
                                <span class="status-indicator status-${status}"></span>
                            </div>
                            <small class="text-muted">${endpoint.category}</small>
                        </div>
                        <h6 class="card-title">${endpoint.path}</h6>
                        <p class="card-text text-muted small">${endpoint.description}</p>
                        <div class="d-flex justify-content-between align-items-center">
                            <button class="btn btn-sm btn-primary" onclick="apiDebug.testEndpoint('${endpoint.path}', '${endpoint.method}')">
                                <i class="fas fa-play me-1"></i>Test
                            </button>
                            <small class="text-muted" id="status-${endpoint.path.replace(/[^a-zA-Z0-9]/g, '_')}">Not tested</small>
                        </div>
                        <div id="details-${endpoint.path.replace(/[^a-zA-Z0-9]/g, '_')}" class="mt-3" style="display: none;">
                            <!-- Request/Response details will be shown here -->
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    async testEndpoint(path, method) {
        const endpoint = this.findEndpoint(path, method);
        if (!endpoint) return;

        const startTime = Date.now();
        const endpointId = path.replace(/[^a-zA-Z0-9]/g, '_');
        const statusElement = document.getElementById(`status-${endpointId}`);
        const detailsElement = document.getElementById(`details-${endpointId}`);

        // Update status
        statusElement.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Testing...';
        statusElement.className = 'text-warning';

        try {
            // Prepare request
            const url = this.buildURL(path, endpoint);
            const options = this.buildRequestOptions(method, endpoint);
            
            // Show request details
            this.showRequestDetails(detailsElement, method, url, options);

            // Make request
            const response = await fetch(url, options);
            const endTime = Date.now();
            const responseTime = endTime - startTime;

            // Parse response
            let responseData;
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                responseData = await response.json();
            } else {
                responseData = await response.text();
            }

            // Show response details
            this.showResponseDetails(detailsElement, response, responseData, responseTime);

            // Update status
            if (response.ok) {
                statusElement.innerHTML = `<i class="fas fa-check me-1"></i>Success (${responseTime}ms)`;
                statusElement.className = 'text-success';
                this.updateEndpointStatus(path, method, 'success');
            } else {
                statusElement.innerHTML = `<i class="fas fa-times me-1"></i>Error ${response.status} (${responseTime}ms)`;
                statusElement.className = 'text-danger';
                this.updateEndpointStatus(path, method, 'error');
            }

            // Store test result
            this.testResults.push({
                endpoint: path,
                method: method,
                status: response.ok ? 'success' : 'error',
                responseTime: responseTime,
                statusCode: response.status,
                request: { method, url, options },
                response: { status: response.status, data: responseData },
                timestamp: new Date().toISOString()
            });

        } catch (error) {
            const endTime = Date.now();
            const responseTime = endTime - startTime;

            statusElement.innerHTML = `<i class="fas fa-exclamation-triangle me-1"></i>Error (${responseTime}ms)`;
            statusElement.className = 'text-danger';

            this.showErrorDetails(detailsElement, error, responseTime);
            this.updateEndpointStatus(path, method, 'error');

            this.testResults.push({
                endpoint: path,
                method: method,
                status: 'error',
                responseTime: responseTime,
                error: error.message,
                timestamp: new Date().toISOString()
            });
        }

        // Show details
        detailsElement.style.display = 'block';
        this.updateStatistics();
    }

    findEndpoint(path, method) {
        for (const category of Object.values(this.apiEndpoints)) {
            const endpoint = category.find(ep => ep.path === path && ep.method === method);
            if (endpoint) return endpoint;
        }
        return null;
    }

    buildURL(path, endpoint) {
        let url = this.apiBaseUrl + path;
        
        // Replace dynamic path parameters
        if (endpoint.dynamicPath) {
            if (path.includes('{agent_id}')) {
                // Try to get a real agent ID, or use a test one
                url = url.replace('{agent_id}', '1');
            }
            if (path.includes('{policy_id}')) {
                url = url.replace('{policy_id}', '1');
            }
        }

        // Add query parameters
        if (endpoint.queryParams) {
            const params = new URLSearchParams();
            Object.entries(endpoint.queryParams).forEach(([key, value]) => {
                if (value !== null) {
                    params.append(key, value);
                }
            });
            if (params.toString()) {
                url += '?' + params.toString();
            }
        }

        return url;
    }

    buildRequestOptions(method, endpoint) {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (endpoint.testData) {
            options.body = JSON.stringify(endpoint.testData);
        }

        return options;
    }

    showRequestDetails(element, method, url, options) {
        const requestHtml = `
            <div class="request-details">
                <h6><i class="fas fa-paper-plane me-2"></i>Request Details</h6>
                <div><strong>Method:</strong> ${method}</div>
                <div><strong>URL:</strong> ${url}</div>
                <div><strong>Headers:</strong></div>
                <pre>${JSON.stringify(options.headers, null, 2)}</pre>
                ${options.body ? `
                    <div><strong>Body:</strong></div>
                    <pre>${JSON.stringify(JSON.parse(options.body), null, 2)}</pre>
                ` : ''}
            </div>
        `;
        element.innerHTML = requestHtml;
    }

    showResponseDetails(element, response, responseData, responseTime) {
        const responseHtml = `
            <div class="response-details">
                <h6><i class="fas fa-reply me-2"></i>Response Details</h6>
                <div><strong>Status:</strong> ${response.status} ${response.statusText}</div>
                <div><strong>Response Time:</strong> ${responseTime}ms</div>
                <div><strong>Headers:</strong></div>
                <pre>${JSON.stringify(Object.fromEntries(response.headers.entries()), null, 2)}</pre>
                <div><strong>Body:</strong></div>
                <pre>${typeof responseData === 'string' ? responseData : JSON.stringify(responseData, null, 2)}</pre>
                <div class="mt-2">
                    <button class="btn btn-sm btn-outline-primary" onclick="apiDebug.copyToClipboard('${JSON.stringify(responseData, null, 2)}')">
                        <i class="fas fa-copy me-1"></i>Copy Response
                    </button>
                </div>
            </div>
        `;
        element.innerHTML = responseHtml;
    }

    showErrorDetails(element, error, responseTime) {
        const errorHtml = `
            <div class="response-details">
                <h6><i class="fas fa-exclamation-triangle me-2"></i>Error Details</h6>
                <div><strong>Error:</strong> ${error.message}</div>
                <div><strong>Response Time:</strong> ${responseTime}ms</div>
                <div><strong>Type:</strong> ${error.name}</div>
                <pre>${error.stack || 'No stack trace available'}</pre>
            </div>
        `;
        element.innerHTML = errorHtml;
    }

    updateEndpointStatus(path, method, status) {
        const endpointElement = document.querySelector(`[data-endpoint="${path}"][data-method="${method}"]`);
        if (endpointElement) {
            endpointElement.className = `api-endpoint ${this.getStatusClass(status)}`;
            endpointElement.setAttribute('data-status', status);
        }
    }

    getEndpointStatus(endpoint) {
        const result = this.testResults.find(r => r.endpoint === endpoint.path && r.method === endpoint.method);
        return result ? result.status : 'unknown';
    }

    getStatusClass(status) {
        switch (status) {
            case 'success': return 'success';
            case 'error': return 'error';
            case 'warning': return 'warning';
            default: return 'info';
        }
    }

    filterEndpoints() {
        const searchTerm = document.getElementById('searchInput').value.toLowerCase();
        const methodFilter = document.getElementById('methodFilter').value;
        const statusFilter = document.getElementById('statusFilter').value;

        const endpoints = document.querySelectorAll('.api-endpoint');
        endpoints.forEach(endpoint => {
            const path = endpoint.getAttribute('data-endpoint').toLowerCase();
            const method = endpoint.getAttribute('data-method');
            const status = endpoint.getAttribute('data-status');
            const description = endpoint.querySelector('.card-text').textContent.toLowerCase();

            const matchesSearch = !searchTerm || 
                path.includes(searchTerm) || 
                method.toLowerCase().includes(searchTerm) || 
                description.includes(searchTerm);

            const matchesMethod = !methodFilter || method === methodFilter;
            const matchesStatus = !statusFilter || status === statusFilter;

            if (matchesSearch && matchesMethod && matchesStatus) {
                endpoint.parentElement.style.display = 'block';
            } else {
                endpoint.parentElement.style.display = 'none';
            }
        });
    }

    updateStatistics() {
        const totalTests = this.testResults.length;
        const successTests = this.testResults.filter(r => r.status === 'success').length;
        const errorTests = this.testResults.filter(r => r.status === 'error').length;
        const avgResponseTime = totalTests > 0 ? 
            Math.round(this.testResults.reduce((sum, r) => sum + r.responseTime, 0) / totalTests) : 0;

        document.getElementById('totalTests').textContent = totalTests;
        document.getElementById('successTests').textContent = successTests;
        document.getElementById('errorTests').textContent = errorTests;
        document.getElementById('avgResponseTime').textContent = avgResponseTime + 'ms';
    }

    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            // Show success message
            const button = event.target;
            const originalText = button.innerHTML;
            button.innerHTML = '<i class="fas fa-check me-1"></i>Copied!';
            button.className = 'btn btn-sm btn-success';
            setTimeout(() => {
                button.innerHTML = originalText;
                button.className = 'btn btn-sm btn-outline-primary';
            }, 2000);
        } catch (err) {
            console.error('Failed to copy: ', err);
        }
    }

    exportResults() {
        const format = document.getElementById('exportFormat').value;
        const includeRequests = document.getElementById('exportRequests').checked;
        const includeResponses = document.getElementById('exportResponses').checked;
        const includeTimings = document.getElementById('exportTimings').checked;

        let exportData = this.testResults.map(result => {
            const exportResult = {
                endpoint: result.endpoint,
                method: result.method,
                status: result.status,
                timestamp: result.timestamp
            };

            if (includeTimings) {
                exportResult.responseTime = result.responseTime;
            }

            if (includeRequests && result.request) {
                exportResult.request = result.request;
            }

            if (includeResponses && result.response) {
                exportResult.response = result.response;
            }

            if (result.error) {
                exportResult.error = result.error;
            }

            return exportResult;
        });

        let content, filename, mimeType;

        switch (format) {
            case 'json':
                content = JSON.stringify(exportData, null, 2);
                filename = `api-test-results-${new Date().toISOString().split('T')[0]}.json`;
                mimeType = 'application/json';
                break;
            case 'csv':
                content = this.convertToCSV(exportData);
                filename = `api-test-results-${new Date().toISOString().split('T')[0]}.csv`;
                mimeType = 'text/csv';
                break;
            case 'txt':
                content = this.convertToText(exportData);
                filename = `api-test-results-${new Date().toISOString().split('T')[0]}.txt`;
                mimeType = 'text/plain';
                break;
        }

        this.downloadFile(content, filename, mimeType);
    }

    convertToCSV(data) {
        if (data.length === 0) return '';
        
        const headers = Object.keys(data[0]);
        const csvContent = [
            headers.join(','),
            ...data.map(row => headers.map(header => {
                const value = row[header];
                if (typeof value === 'object') {
                    return `"${JSON.stringify(value).replace(/"/g, '""')}"`;
                }
                return `"${value}"`;
            }).join(','))
        ].join('\n');
        
        return csvContent;
    }

    convertToText(data) {
        return data.map((result, index) => {
            return `Test ${index + 1}:
Endpoint: ${result.method} ${result.endpoint}
Status: ${result.status}
Timestamp: ${result.timestamp}
${result.responseTime ? `Response Time: ${result.responseTime}ms` : ''}
${result.error ? `Error: ${result.error}` : ''}
${result.response ? `Response: ${JSON.stringify(result.response, null, 2)}` : ''}
---`;
        }).join('\n\n');
    }

    downloadFile(content, filename, mimeType) {
        const blob = new Blob([content], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    }
}

// Global functions
function exportResults() {
    if (window.apiDebug) {
        window.apiDebug.exportResults();
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.apiDebug = new APIDebugTool();
});
