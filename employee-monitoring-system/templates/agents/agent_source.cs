using System;
using System.Collections.Generic;
using System.IO;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace EmployeeMonitoringAgent
{
    public class Program
    {
        public static void Main(string[] args)
        {
            CreateHostBuilder(args).Build().Run();
        }

        public static IHostBuilder CreateHostBuilder(string[] args) =>
            Host.CreateDefaultBuilder(args)
                .UseWindowsService()
                .ConfigureServices((hostContext, services) =>
                {
                    services.AddHostedService<Worker>();
                    services.AddSingleton<IAgentService, AgentService>();
                    services.AddSingleton<IConfigurationService, ConfigurationService>();
                    services.AddSingleton<IMonitoringService, MonitoringService>();
                    services.AddSingleton<IWebSocketService, WebSocketService>();
                });
    }

    public class Worker : BackgroundService
    {
        private readonly ILogger<Worker> _logger;
        private readonly IAgentService _agentService;
        private readonly IConfigurationService _configService;
        private readonly IMonitoringService _monitoringService;
        private readonly IWebSocketService _webSocketService;

        public Worker(ILogger<Worker> logger, IAgentService agentService, 
                     IConfigurationService configService, IMonitoringService monitoringService,
                     IWebSocketService webSocketService)
        {
            _logger = logger;
            _agentService = agentService;
            _configService = configService;
            _monitoringService = monitoringService;
            _webSocketService = webSocketService;
        }

        protected override async Task ExecuteAsync(CancellationToken stoppingToken)
        {
            _logger.LogInformation("Employee Monitoring Agent started at: {time}", DateTimeOffset.Now);

            // Initialize configuration
            await _configService.LoadConfigurationAsync();
            var config = _configService.GetConfiguration();

            // Register with server
            await _agentService.RegisterWithServerAsync(config);

            // Start monitoring
            _monitoringService.StartMonitoring(config);

            // Start WebSocket connection
            await _webSocketService.ConnectAsync(config.ServerUrl);

            while (!stoppingToken.IsCancellationRequested)
            {
                try
                {
                    // Send heartbeat
                    await _agentService.SendHeartbeatAsync();
                    
                    // Sync monitoring data
                    await _monitoringService.SyncDataAsync();

                    await Task.Delay(TimeSpan.FromSeconds(config.HeartbeatInterval), stoppingToken);
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "Error in main worker loop");
                    await Task.Delay(TimeSpan.FromSeconds(30), stoppingToken);
                }
            }
        }
    }

    public class AgentConfiguration
    {
        public string AgentId { get; set; } = "{{AGENT_ID}}";
        public string ServerUrl { get; set; } = "{{SERVER_URL}}";
        public string AgentName { get; set; } = "{{AGENT_NAME}}";
        public int HeartbeatInterval { get; set; } = {{HEARTBEAT_INTERVAL}};
        public int DataSyncInterval { get; set; } = {{DATA_SYNC_INTERVAL}};
        
        // Monitoring settings
        public bool TrackApplications { get; set; } = {{TRACK_APPLICATIONS}};
        public bool TrackWebsites { get; set; } = {{TRACK_WEBSITES}};
        public bool TrackKeystrokes { get; set; } = {{TRACK_KEYSTROKES}};
        public bool TrackScreenshots { get; set; } = {{TRACK_SCREENSHOTS}};
        public bool TrackFileAccess { get; set; } = {{TRACK_FILE_ACCESS}};
        
        // Policy settings
        public List<string> AllowedApplications { get; set; } = new();
        public List<string> BlockedApplications { get; set; } = new();
        public List<string> AllowedWebsites { get; set; } = new();
        public List<string> BlockedWebsites { get; set; } = new();
        
        // Time restrictions
        public string WorkHoursStart { get; set; } = "{{WORK_HOURS_START}}";
        public string WorkHoursEnd { get; set; } = "{{WORK_HOURS_END}}";
        public List<int> WorkDays { get; set; } = new() { {{WORK_DAYS}} };
    }

    public class MonitoringData
    {
        public string AgentId { get; set; } = string.Empty;
        public DateTime Timestamp { get; set; } = DateTime.UtcNow;
        public string DataType { get; set; } = string.Empty;
        public string Data { get; set; } = string.Empty;
        public string ComputerName { get; set; } = Environment.MachineName;
        public string UserName { get; set; } = Environment.UserName;
    }

    public interface IAgentService
    {
        Task RegisterWithServerAsync(AgentConfiguration config);
        Task SendHeartbeatAsync();
    }

    public interface IConfigurationService
    {
        Task LoadConfigurationAsync();
        AgentConfiguration GetConfiguration();
    }

    public interface IMonitoringService
    {
        void StartMonitoring(AgentConfiguration config);
        Task SyncDataAsync();
    }

    public interface IWebSocketService
    {
        Task ConnectAsync(string serverUrl);
        Task DisconnectAsync();
    }

    public class AgentService : IAgentService
    {
        private readonly HttpClient _httpClient;
        private readonly ILogger<AgentService> _logger;
        private string _agentId = string.Empty;

        public AgentService(HttpClient httpClient, ILogger<AgentService> logger)
        {
            _httpClient = httpClient;
            _logger = logger;
        }

        public async Task RegisterWithServerAsync(AgentConfiguration config)
        {
            try
            {
                var agentData = new
                {
                    agent_id = config.AgentId,
                    name = config.AgentName,
                    computer_name = Environment.MachineName,
                    ip_address = GetLocalIPAddress(),
                    os_version = Environment.OSVersion.ToString(),
                    version = "{{AGENT_VERSION}}",
                    capabilities = new
                    {
                        track_applications = config.TrackApplications,
                        track_websites = config.TrackWebsites,
                        track_keystrokes = config.TrackKeystrokes,
                        track_screenshots = config.TrackScreenshots,
                        track_file_access = config.TrackFileAccess
                    }
                };

                var json = JsonSerializer.Serialize(agentData);
                var content = new StringContent(json, Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync($"{config.ServerUrl}/api/agents/register", content);
                
                if (response.IsSuccessStatusCode)
                {
                    _agentId = config.AgentId;
                    _logger.LogInformation("Successfully registered with server");
                }
                else
                {
                    _logger.LogError("Failed to register with server: {statusCode}", response.StatusCode);
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error registering with server");
            }
        }

        public async Task SendHeartbeatAsync()
        {
            if (string.IsNullOrEmpty(_agentId))
                return;

            try
            {
                var response = await _httpClient.PostAsync($"{_httpClient.BaseAddress}/api/agents/{_agentId}/heartbeat", null);
                if (!response.IsSuccessStatusCode)
                {
                    _logger.LogWarning("Heartbeat failed: {statusCode}", response.StatusCode);
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error sending heartbeat");
            }
        }

        private string GetLocalIPAddress()
        {
            // Simplified IP address detection
            return "127.0.0.1";
        }
    }

    public class ConfigurationService : IConfigurationService
    {
        private AgentConfiguration _config = new();
        private readonly ILogger<ConfigurationService> _logger;

        public ConfigurationService(ILogger<ConfigurationService> logger)
        {
            _logger = logger;
        }

        public async Task LoadConfigurationAsync()
        {
            try
            {
                var configPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "appsettings.json");
                if (File.Exists(configPath))
                {
                    var json = await File.ReadAllTextAsync(configPath);
                    var config = JsonSerializer.Deserialize<AgentConfiguration>(json);
                    if (config != null)
                    {
                        _config = config;
                    }
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error loading configuration");
            }
        }

        public AgentConfiguration GetConfiguration()
        {
            return _config;
        }
    }

    public class MonitoringService : IMonitoringService
    {
        private readonly ILogger<MonitoringService> _logger;
        private readonly HttpClient _httpClient;
        private AgentConfiguration _config = new();

        public MonitoringService(ILogger<MonitoringService> logger, HttpClient httpClient)
        {
            _logger = logger;
            _httpClient = httpClient;
        }

        public void StartMonitoring(AgentConfiguration config)
        {
            _config = config;
            _logger.LogInformation("Monitoring started with configuration: {config}", JsonSerializer.Serialize(config));
        }

        public async Task SyncDataAsync()
        {
            try
            {
                // Simulate monitoring data collection
                var data = new MonitoringData
                {
                    AgentId = _config.AgentId,
                    DataType = "heartbeat",
                    Data = JsonSerializer.Serialize(new { timestamp = DateTime.UtcNow })
                };

                var json = JsonSerializer.Serialize(data);
                var content = new StringContent(json, Encoding.UTF8, "application/json");

                var response = await _httpClient.PostAsync($"{_config.ServerUrl}/api/monitoring/data", content);
                if (!response.IsSuccessStatusCode)
                {
                    _logger.LogWarning("Failed to sync monitoring data: {statusCode}", response.StatusCode);
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error syncing monitoring data");
            }
        }
    }

    public class WebSocketService : IWebSocketService
    {
        private readonly ILogger<WebSocketService> _logger;

        public WebSocketService(ILogger<WebSocketService> logger)
        {
            _logger = logger;
        }

        public async Task ConnectAsync(string serverUrl)
        {
            _logger.LogInformation("WebSocket connection to {serverUrl} would be established here", serverUrl);
            await Task.CompletedTask;
        }

        public async Task DisconnectAsync()
        {
            _logger.LogInformation("WebSocket connection would be closed here");
            await Task.CompletedTask;
        }
    }
}