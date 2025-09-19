using EmployeeMonitoringAgent.Services;
using EmployeeMonitoringAgent.Configuration;

var builder = Host.CreateApplicationBuilder(args);

// Configure Windows Service
builder.Services.AddWindowsService(options =>
{
    options.ServiceName = "EmployeeMonitoringAgent";
});

// Add services
builder.Services.AddSingleton<IConfigurationService, ConfigurationService>();
builder.Services.AddSingleton<IMonitoringService, MonitoringService>();
builder.Services.AddSingleton<IWebSocketService, WebSocketService>();
builder.Services.AddSingleton<IAgentService, AgentService>();

// Add hosted service
builder.Services.AddHostedService<Worker>();

// Configure logging
builder.Services.AddLogging(logging =>
{
    logging.AddEventLog();
    logging.AddConsole();
});

var host = builder.Build();

// Run the service
host.Run();
