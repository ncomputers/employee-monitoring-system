using EmployeeMonitoringAgent.Models;
using Microsoft.Extensions.Logging;
using System.Diagnostics;
using System.Management;

namespace EmployeeMonitoringAgent.Services;

public class MonitoringService : IMonitoringService
{
    private readonly ILogger<MonitoringService> _logger;
    private readonly IConfigurationService _configService;
    private bool _isMonitoring;
    private Timer _monitoringTimer;

    public bool IsMonitoring => _isMonitoring;

    public MonitoringService(ILogger<MonitoringService> logger, IConfigurationService configService)
    {
        _logger = logger;
        _configService = configService;
    }

    public void StartMonitoring()
    {
        if (_isMonitoring) return;

        _isMonitoring = true;
        _logger.LogInformation("Monitoring service started");

        // Start periodic data collection
        _monitoringTimer = new Timer(async _ => await CollectDataAsync(), null, TimeSpan.Zero, TimeSpan.FromSeconds(30));
    }

    public void StopMonitoring()
    {
        if (!_isMonitoring) return;

        _isMonitoring = false;
        _monitoringTimer?.Dispose();
        _logger.LogInformation("Monitoring service stopped");
    }

    public async Task<List<MonitoringData>> CollectDataAsync()
    {
        var data = new List<MonitoringData>();
        var config = _configService.GetConfiguration();

        try
        {
            // Monitor applications
            if (config.TrackApplications)
            {
                var appData = await GetApplicationDataAsync();
                data.AddRange(appData);
            }

            // Monitor websites
            if (config.TrackWebsites)
            {
                var webData = await GetWebsiteDataAsync();
                data.AddRange(webData);
            }

            // Monitor keystrokes (if enabled)
            if (config.TrackKeystrokes)
            {
                var keystrokeData = await GetKeystrokeDataAsync();
                data.AddRange(keystrokeData);
            }

            // Monitor screenshots (if enabled)
            if (config.TrackScreenshots)
            {
                var screenshotData = await GetScreenshotDataAsync();
                data.AddRange(screenshotData);
            }

            _logger.LogDebug("Collected {Count} monitoring data items", data.Count);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error collecting monitoring data");
        }

        return data;
    }

    private async Task<List<MonitoringData>> GetApplicationDataAsync()
    {
        var data = new List<MonitoringData>();

        try
        {
            var processes = Process.GetProcesses()
                .Where(p => !string.IsNullOrEmpty(p.MainWindowTitle) && p.MainWindowTitle.Length > 0)
                .Select(p => new
                {
                    Name = p.ProcessName,
                    Title = p.MainWindowTitle,
                    StartTime = p.StartTime,
                    WorkingSet = p.WorkingSet64
                })
                .ToList();

            foreach (var process in processes)
            {
                data.Add(new MonitoringData
                {
                    DataType = "application",
                    Data = new Dictionary<string, object>
                    {
                        ["name"] = process.Name,
                        ["title"] = process.Title,
                        ["start_time"] = process.StartTime.ToString("yyyy-MM-dd HH:mm:ss"),
                        ["memory_usage"] = process.WorkingSet
                    },
                    Timestamp = DateTime.UtcNow
                });
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error collecting application data");
        }

        return data;
    }

    private async Task<List<MonitoringData>> GetWebsiteDataAsync()
    {
        var data = new List<MonitoringData>();

        try
        {
            // This is a simplified implementation
            // In a real scenario, you would need to hook into browser processes
            // or use network monitoring to track websites
            
            var browserProcesses = Process.GetProcesses()
                .Where(p => p.ProcessName.ToLower().Contains("chrome") ||
                           p.ProcessName.ToLower().Contains("firefox") ||
                           p.ProcessName.ToLower().Contains("edge") ||
                           p.ProcessName.ToLower().Contains("iexplore"))
                .ToList();

            foreach (var browser in browserProcesses)
            {
                data.Add(new MonitoringData
                {
                    DataType = "website",
                    Data = new Dictionary<string, object>
                    {
                        ["browser"] = browser.ProcessName,
                        ["title"] = browser.MainWindowTitle,
                        ["url"] = "Unknown" // Would need browser-specific APIs to get actual URL
                    },
                    Timestamp = DateTime.UtcNow
                });
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error collecting website data");
        }

        return data;
    }

    private async Task<List<MonitoringData>> GetKeystrokeDataAsync()
    {
        // Keystroke monitoring would require low-level Windows API hooks
        // This is a placeholder implementation
        return new List<MonitoringData>();
    }

    private async Task<List<MonitoringData>> GetScreenshotDataAsync()
    {
        // Screenshot functionality would require screen capture APIs
        // This is a placeholder implementation
        return new List<MonitoringData>();
    }
}
