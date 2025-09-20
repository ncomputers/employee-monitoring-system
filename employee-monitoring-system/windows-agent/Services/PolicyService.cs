using System;
using System.Net.Http;
using System.Text.Json;
using System.Threading.Tasks;
using Microsoft.Extensions.Logging;
using EmployeeMonitoringAgent.Models;

namespace EmployeeMonitoringAgent.Services
{
    public class PolicyService
    {
        private readonly HttpClient _httpClient;
        private readonly ILogger<PolicyService> _logger;
        private readonly string _serverUrl;
        private readonly string _agentId;
        
        private PolicyConfiguration? _currentPolicy;
        private DateTime _lastPolicyFetch = DateTime.MinValue;
        private readonly TimeSpan _policyRefreshInterval = TimeSpan.FromMinutes(5); // Refresh every 5 minutes

        public PolicyService(HttpClient httpClient, ILogger<PolicyService> logger, string serverUrl, string agentId)
        {
            _httpClient = httpClient;
            _logger = logger;
            _serverUrl = serverUrl;
            _agentId = agentId;
        }

        public PolicyConfiguration? CurrentPolicy => _currentPolicy;

        public async Task<bool> FetchPolicyAsync()
        {
        try
        {
            _logger.LogInformation("Fetching policy for agent {AgentId}", _agentId);
            
            // Try the new policy-by-string endpoint first
            var response = await _httpClient.GetAsync($"{_serverUrl}/api/agents/{Uri.EscapeDataString(_agentId)}/policy-by-string");
            
            if (response.IsSuccessStatusCode)
            {
                var jsonContent = await response.Content.ReadAsStringAsync();
                var policy = JsonSerializer.Deserialize<PolicyConfiguration>(jsonContent, new JsonSerializerOptions
                {
                    PropertyNameCaseInsensitive = true
                });

                if (policy != null)
                {
                    _currentPolicy = policy;
                    _lastPolicyFetch = DateTime.UtcNow;
                    _logger.LogInformation("Policy fetched successfully: {PolicyName} (ID: {PolicyId})", 
                        policy.Name, policy.Id);
                    return true;
                }
            }
            else if (response.StatusCode == System.Net.HttpStatusCode.NotFound)
            {
                _logger.LogWarning("No policy assigned to agent {AgentId}", _agentId);
                _currentPolicy = null;
                return false;
            }
            else
            {
                var errorContent = await response.Content.ReadAsStringAsync();
                _logger.LogError("Failed to fetch policy from policy-by-string endpoint. Status: {StatusCode}, Response: {Response}", 
                    response.StatusCode, errorContent);
                
                // Fallback: Try to get agent info and then policy
                _logger.LogInformation("Attempting fallback policy fetch...");
                return await FetchPolicyFallbackAsync();
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error fetching policy for agent {AgentId}", _agentId);
            return await FetchPolicyFallbackAsync();
        }

        return false;
    }

    private async Task<bool> FetchPolicyFallbackAsync()
    {
        try
        {
            _logger.LogInformation("Attempting fallback policy fetch for agent {AgentId}", _agentId);
            
            // First, get the agent info to get the integer ID
            var agentResponse = await _httpClient.GetAsync($"{_serverUrl}/api/agents/");
            if (agentResponse.IsSuccessStatusCode)
            {
                var agentsJson = await agentResponse.Content.ReadAsStringAsync();
                var agents = JsonSerializer.Deserialize<List<dynamic>>(agentsJson, new JsonSerializerOptions
                {
                    PropertyNameCaseInsensitive = true
                });

                var agent = agents?.FirstOrDefault(a => a.GetProperty("agent_id").GetString() == _agentId);
                if (agent != null)
                {
                    var agentId = agent.GetProperty("id").GetInt32();
                    var policyId = agent.GetProperty("policy_id").GetInt32();
                    
                    if (policyId > 0)
                    {
                        // Fetch the policy directly
                        var policyResponse = await _httpClient.GetAsync($"{_serverUrl}/api/policies/{policyId}");
                        if (policyResponse.IsSuccessStatusCode)
                        {
                            var policyJson = await policyResponse.Content.ReadAsStringAsync();
                            var policy = JsonSerializer.Deserialize<PolicyConfiguration>(policyJson, new JsonSerializerOptions
                            {
                                PropertyNameCaseInsensitive = true
                            });

                            if (policy != null)
                            {
                                _currentPolicy = policy;
                                _lastPolicyFetch = DateTime.UtcNow;
                                _logger.LogInformation("Policy fetched via fallback: {PolicyName} (ID: {PolicyId})", 
                                    policy.Name, policy.Id);
                                return true;
                            }
                        }
                    }
                }
            }
            
            _logger.LogWarning("Fallback policy fetch failed for agent {AgentId}", _agentId);
            _currentPolicy = null;
            return false;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error in fallback policy fetch for agent {AgentId}", _agentId);
            _currentPolicy = null;
            return false;
        }
    }

    public async Task<bool> RefreshPolicyIfNeededAsync()
        {
            if (_currentPolicy == null || DateTime.UtcNow - _lastPolicyFetch > _policyRefreshInterval)
            {
                return await FetchPolicyAsync();
            }
            return true;
        }

        public bool IsApplicationAllowed(string applicationName)
        {
            if (_currentPolicy == null)
                return true; // Default to allowed if no policy

            return _currentPolicy.IsApplicationAllowed(applicationName);
        }

        public bool IsWebsiteAllowed(string websiteUrl)
        {
            if (_currentPolicy == null)
                return true; // Default to allowed if no policy

            return _currentPolicy.IsWebsiteAllowed(websiteUrl);
        }

        public bool ShouldTrackApplications()
        {
            return _currentPolicy?.ShouldTrack() == true && _currentPolicy.TrackApplications;
        }

        public bool ShouldTrackWebsites()
        {
            return _currentPolicy?.ShouldTrack() == true && _currentPolicy.TrackWebsites;
        }

        public bool ShouldTrackKeystrokes()
        {
            return _currentPolicy?.ShouldTrack() == true && _currentPolicy.TrackKeystrokes;
        }

        public bool ShouldTrackScreenshots()
        {
            return _currentPolicy?.ShouldTrack() == true && _currentPolicy.TrackScreenshots;
        }

        public bool ShouldTrackFileAccess()
        {
            return _currentPolicy?.ShouldTrack() == true && _currentPolicy.TrackFileAccess;
        }

        public bool IsWorkTime()
        {
            return _currentPolicy?.IsWorkTime() ?? true; // Default to work time if no policy
        }

        public string GetPolicyStatus()
        {
            if (_currentPolicy == null)
                return "No policy assigned";

            var status = $"Policy: {_currentPolicy.Name} (ID: {_currentPolicy.Id})";
            status += $"\nActive: {_currentPolicy.IsActive}";
            status += $"\nWork Time: {IsWorkTime()}";
            status += $"\nTrack Applications: {_currentPolicy.TrackApplications}";
            status += $"\nTrack Websites: {_currentPolicy.TrackWebsites}";
            status += $"\nWork Hours: {_currentPolicy.WorkHoursStart} - {_currentPolicy.WorkHoursEnd}";
            status += $"\nWork Days: {string.Join(", ", _currentPolicy.WorkDays)}";
            
            return status;
        }
    }
}
