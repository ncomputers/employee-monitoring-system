using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;
using System.Diagnostics;
using System.Net.Http;
using System.Text.Json;
using System.Text;
using EmployeeMonitoringAgent.Services;

namespace EmployeeMonitoringAgent;

public class Worker : BackgroundService
{
    private readonly ILogger<Worker> _logger;
    private readonly HttpClient _httpClient;
    private readonly string _serverUrl = "http://localhost:8000";
    private readonly string _agentId;
    private readonly PolicyService _policyService;

    public Worker(ILogger<Worker> logger, HttpClient httpClient)
    {
        _logger = logger;
        _httpClient = httpClient;
        _agentId = $"AGENT_{Environment.MachineName}_{DateTime.UtcNow.Ticks}";
        _policyService = new PolicyService(httpClient, logger, _serverUrl, _agentId);
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        _logger.LogInformation("Employee Monitoring Agent started at: {time}", DateTimeOffset.Now);
        _logger.LogInformation("Agent ID: {AgentId}", _agentId);

        try
        {
            // Register with server
            await RegisterWithServerAsync();

            // Fetch initial policy
            await _policyService.FetchPolicyAsync();
            _logger.LogInformation("Policy status: {PolicyStatus}", _policyService.GetPolicyStatus());

            // Main monitoring loop
            while (!stoppingToken.IsCancellationRequested)
            {
                try
                {
                    // Refresh policy if needed
                    await _policyService.RefreshPolicyIfNeededAsync();
                    
                    // Send heartbeat
                    await SendHeartbeatAsync();
                    
                    // Collect system information (policy-aware)
                    var systemInfo = await CollectSystemInfoAsync();
                    
                    // Send data to server
                    await SendDataToServerAsync(systemInfo);

                    // Wait before next cycle
                    await Task.Delay(TimeSpan.FromSeconds(30), stoppingToken);
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "Error in monitoring cycle");
                    await Task.Delay(TimeSpan.FromSeconds(60), stoppingToken);
                }
            }
        }
        catch (Exception ex)
        {
            _logger.LogCritical(ex, "Fatal error in Worker service");
            throw;
        }
        finally
        {
            _logger.LogInformation("Employee Monitoring Agent stopped at: {time}", DateTimeOffset.Now);
        }
    }

    private async Task RegisterWithServerAsync()
    {
        try
        {
            var agentData = new
            {
                agent_id = _agentId,
                name = Environment.MachineName,
                computer_name = Environment.MachineName,
                ip_address = GetLocalIPAddress(),
                os_version = Environment.OSVersion.VersionString,
                version = "1.0.0",
                capabilities = new
                {
                    track_applications = true,
                    track_websites = true,
                    track_keystrokes = false,
                    track_screenshots = false,
                    track_file_access = false
                }
            };

            var json = JsonSerializer.Serialize(agentData, new JsonSerializerOptions
            {
                PropertyNamingPolicy = JsonNamingPolicy.CamelCase
            });
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync($"{_serverUrl}/api/agents/register", content);
            
            if (response.IsSuccessStatusCode)
            {
                _logger.LogInformation("Agent registered with server successfully");
            }
            else
            {
                var responseContent = await response.Content.ReadAsStringAsync();
                _logger.LogWarning("Agent registration failed with status: {StatusCode}, Response: {Response}", 
                    response.StatusCode, responseContent);
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to register agent with server");
        }
    }

    private async Task<object> CollectSystemInfoAsync()
    {
        try
        {
            var systemInfo = new
            {
                AgentId = _agentId,
                Timestamp = DateTime.UtcNow,
                MachineName = Environment.MachineName,
                UserName = Environment.UserName,
                OSVersion = Environment.OSVersion.ToString(),
                ProcessorCount = Environment.ProcessorCount,
                WorkingSet = Environment.WorkingSet,
                PolicyStatus = _policyService.GetPolicyStatus(),
                IsWorkTime = _policyService.IsWorkTime(),
                RunningApplications = await CollectApplicationDataAsync(),
                WebsiteData = await CollectWebsiteDataAsync()
            };

            return systemInfo;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error collecting system information");
            return new { Error = ex.Message };
        }
    }

    private async Task<List<object>> CollectApplicationDataAsync()
    {
        var applications = new List<object>();

        if (!_policyService.ShouldTrackApplications())
        {
            _logger.LogDebug("Application tracking disabled by policy");
            return applications;
        }

        try
        {
            var processes = Process.GetProcesses()
                .Where(p => !string.IsNullOrEmpty(p.MainWindowTitle))
                .Where(p => _policyService.IsApplicationAllowed(p.ProcessName))
                .Select(p => new
                {
                    ProcessName = p.ProcessName,
                    WindowTitle = p.MainWindowTitle,
                    ProcessId = p.Id,
                    WorkingSet = p.WorkingSet64,
                    IsAllowed = _policyService.IsApplicationAllowed(p.ProcessName)
                })
                .ToList();

            applications.AddRange(processes);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error collecting application data");
        }

        return applications;
    }

    private async Task<List<object>> CollectWebsiteDataAsync()
    {
        var websites = new List<object>();

        if (!_policyService.ShouldTrackWebsites())
        {
            _logger.LogDebug("Website tracking disabled by policy");
            return websites;
        }

        try
        {
            // This is a placeholder for website tracking
            // In a real implementation, you would hook into browser APIs or network monitoring
            // For now, we'll just return an empty list
            _logger.LogDebug("Website tracking not yet implemented");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error collecting website data");
        }

        return websites;
    }

    private async Task SendDataToServerAsync(object data)
    {
        try
        {
            // Format data according to server expectations
            var dataList = new[]
            {
                new
                {
                    data_type = "system_info",
                    data = data,
                    timestamp = DateTime.UtcNow
                }
            };

            var json = JsonSerializer.Serialize(dataList, new JsonSerializerOptions
            {
                PropertyNamingPolicy = JsonNamingPolicy.CamelCase
            });
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            // Use query parameters for agent_id and timestamp
            var url = $"{_serverUrl}/api/monitoring/data/bulk?agent_id={Uri.EscapeDataString(_agentId)}&timestamp={Uri.EscapeDataString(DateTime.UtcNow.ToString("o"))}";
            var response = await _httpClient.PostAsync(url, content);
            
            if (response.IsSuccessStatusCode)
            {
                _logger.LogDebug("Data sent to server successfully");
            }
            else
            {
                var responseContent = await response.Content.ReadAsStringAsync();
                _logger.LogWarning("Failed to send data to server: {StatusCode}, Response: {Response}", 
                    response.StatusCode, responseContent);
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error sending data to server");
        }
    }

    private async Task SendHeartbeatAsync()
    {
        try
        {
            var response = await _httpClient.PostAsync($"{_serverUrl}/api/agents/{Uri.EscapeDataString(_agentId)}/heartbeat", null);
            
            if (response.IsSuccessStatusCode)
            {
                _logger.LogDebug("Heartbeat sent successfully");
            }
            else
            {
                _logger.LogWarning("Heartbeat failed with status: {StatusCode}", response.StatusCode);
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error sending heartbeat");
        }
    }

    private string GetLocalIPAddress()
    {
        try
        {
            var host = System.Net.Dns.GetHostEntry(System.Net.Dns.GetHostName());
            foreach (var ip in host.AddressList)
            {
                if (ip.AddressFamily == System.Net.Sockets.AddressFamily.InterNetwork)
                {
                    return ip.ToString();
                }
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to get local IP address");
        }
        return "Unknown";
    }
}