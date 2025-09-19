using EmployeeMonitoringAgent.Models;
using Microsoft.Extensions.Logging;
using System.Text.Json;

namespace EmployeeMonitoringAgent.Services;

public class ConfigurationService : IConfigurationService
{
    private readonly ILogger<ConfigurationService> _logger;
    private readonly string _configPath;
    private AgentConfiguration _configuration;

    public ConfigurationService(ILogger<ConfigurationService> logger)
    {
        _logger = logger;
        _configPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "agent-config.json");
        _configuration = new AgentConfiguration();
    }

    public AgentConfiguration GetConfiguration()
    {
        return _configuration;
    }

    public async Task SaveConfigurationAsync(AgentConfiguration configuration)
    {
        try
        {
            var json = JsonSerializer.Serialize(configuration, new JsonSerializerOptions
            {
                WriteIndented = true
            });

            await File.WriteAllTextAsync(_configPath, json);
            _configuration = configuration;
            _logger.LogInformation("Configuration saved successfully");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to save configuration");
            throw;
        }
    }

    public async Task LoadConfigurationAsync()
    {
        try
        {
            if (File.Exists(_configPath))
            {
                var json = await File.ReadAllTextAsync(_configPath);
                _configuration = JsonSerializer.Deserialize<AgentConfiguration>(json) ?? new AgentConfiguration();
                _logger.LogInformation("Configuration loaded successfully");
            }
            else
            {
                _logger.LogInformation("No configuration file found, using defaults");
                await SaveConfigurationAsync(_configuration);
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to load configuration, using defaults");
            _configuration = new AgentConfiguration();
        }
    }
}
