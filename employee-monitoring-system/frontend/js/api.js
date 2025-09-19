// API Client for Employee Monitoring System
class APIClient {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
        this.token = localStorage.getItem('access_token');
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        if (this.token) {
            config.headers.Authorization = `Bearer ${this.token}`;
        }

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                if (response.status === 401) {
                    // Token expired or invalid
                    this.token = null;
                    localStorage.removeItem('access_token');
                    window.location.href = '/login.html';
                    return;
                }
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            return data;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    // Authentication
    async login(username, password) {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);

        const response = await this.request('/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: new URLSearchParams(formData)
        });

        this.token = response.access_token;
        localStorage.setItem('access_token', this.token);
        return response;
    }

    async logout() {
        this.token = null;
        localStorage.removeItem('access_token');
    }

    // Agents
    async getAgents() {
        return await this.request('/api/agents');
    }

    async getAgent(agentId) {
        return await this.request(`/api/agents/${agentId}`);
    }

    async createAgent(agentData) {
        return await this.request('/api/agents', {
            method: 'POST',
            body: JSON.stringify(agentData)
        });
    }

    async updateAgent(agentId, agentData) {
        return await this.request(`/api/agents/${agentId}`, {
            method: 'PUT',
            body: JSON.stringify(agentData)
        });
    }

    async deleteAgent(agentId) {
        return await this.request(`/api/agents/${agentId}`, {
            method: 'DELETE'
        });
    }

    // Policies
    async getPolicies() {
        return await this.request('/api/policies');
    }

    async getPolicy(policyId) {
        return await this.request(`/api/policies/${policyId}`);
    }

    async createPolicy(policyData) {
        return await this.request('/api/policies', {
            method: 'POST',
            body: JSON.stringify(policyData)
        });
    }

    async updatePolicy(policyId, policyData) {
        return await this.request(`/api/policies/${policyId}`, {
            method: 'PUT',
            body: JSON.stringify(policyData)
        });
    }

    async deletePolicy(policyId) {
        return await this.request(`/api/policies/${policyId}`, {
            method: 'DELETE'
        });
    }

    // Monitoring Data
    async getMonitoringData(agentId, hours = 24, dataType = null) {
        let endpoint = `/api/monitoring/data/${agentId}?hours=${hours}`;
        if (dataType) {
            endpoint += `&data_type=${dataType}`;
        }
        return await this.request(endpoint);
    }

    async getAgentStats(agentId) {
        return await this.request(`/api/monitoring/stats/${agentId}`);
    }

    async createMonitoringData(data) {
        return await this.request('/api/monitoring/data', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
}

// Global API client instance
const api = new APIClient();
