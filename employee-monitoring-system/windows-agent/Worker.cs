using EmployeeMonitoringAgent.Services;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

namespace EmployeeMonitoringAgent;

public class Worker : BackgroundService
{
    private readonly ILogger<Worker> _logger;
    private readonly IMonitoringService _monitoringService;
    private readonly IWebSocketService _webSocketService;
    private readonly IAgentService _agentService;

    public Worker(
        ILogger<Worker> logger,
        IMonitoringService monitoringService,
        IWebSocketService webSocketService,
        IAgentService agentService)
    {
        _logger = logger;
        _monitoringService = monitoringService;
        _webSocketService = webSocketService;
        _agentService = agentService;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        _logger.LogInformation("Employee Monitoring Agent started at: {time}", DateTimeOffset.Now);

        try
        {
            // Initialize agent
            await _agentService.InitializeAsync();

            // Connect to WebSocket
            await _webSocketService.ConnectAsync();

            // Start monitoring
            _monitoringService.StartMonitoring();

            // Keep the service running
            while (!stoppingToken.IsCancellationRequested)
            {
                try
                {
                    // Send heartbeat
                    await _agentService.SendHeartbeatAsync();

                    // Collect and send monitoring data
                    var monitoringData = await _monitoringService.CollectDataAsync();
                    if (monitoringData != null && monitoringData.Any())
                    {
                        await _webSocketService.SendDataAsync(monitoringData);
                    }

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

    public override async Task StopAsync(CancellationToken cancellationToken)
    {
        _logger.LogInformation("Stopping Employee Monitoring Agent...");

        _monitoringService.StopMonitoring();
        await _webSocketService.DisconnectAsync();

        await base.StopAsync(cancellationToken);
    }
}
