using EmployeeMonitoringAgent.Models;
using Microsoft.Extensions.Logging;
using System.Management;

namespace EmployeeMonitoringAgent.Services;

public class AgentService : IAgentService
{
    private readonly ILogger<AgentService> _logger;
    private readonly IConfigurationService _configService;
    private readonly IWebSocketService _webSocketService;

    public string AgentId { get; private set; }
    public string ComputerName { get; private set; }

    public AgentService(
        ILogger<AgentService> logger,
        IConfigurationService configService,
        IWebSocketService webSocketService)
    {
        _logger = logger;
        _configService = configService;
        _webSocketService = webSocketService;
    }

    public async Task InitializeAsync()
    {
        try
        {
            // Load configuration
            await _configService.LoadConfigurationAsync();
            var config = _configService.GetConfiguration();

            // Generate or retrieve agent ID
            AgentId = config.AgentId ?? GenerateAgentId();
            ComputerName = Environment.MachineName;

            // Update configuration with generated values
            if (config.AgentId != AgentId)
            {
                config.AgentId = AgentId;
                await _configService.SaveConfigurationAsync(config);
            }

            _logger.LogInformation("Agent initialized - ID: {AgentId}, Computer: {ComputerName}", AgentId, ComputerName);

            // Register with server
            await RegisterWithServerAsync();
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to initialize agent");
            throw;
        }
    }

    public async Task SendHeartbeatAsync()
    {
        if (_webSocketService.IsConnected)
        {
            await _webSocketService.SendHeartbeatAsync();
        }
    }

    public async Task RegisterWithServerAsync()
    {
        try
        {
            // In a real implementation, this would make an HTTP API call to register the agent
            // For now, we'll just log the registration
            _logger.LogInformation("Agent registered with server - ID: {AgentId}", AgentId);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to register agent with server");
        }
    }

    private string GenerateAgentId()
    {
        var computerName = Environment.MachineName;
        var timestamp = DateTime.UtcNow.Ticks;
        var random = new Random().Next(1000, 9999);
        
        return $"AGENT_{computerName}_{timestamp}_{random}";
    }
}
