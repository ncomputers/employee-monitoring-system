using EmployeeMonitoringAgent.Models;

namespace EmployeeMonitoringAgent.Services;

public interface IWebSocketService
{
    Task ConnectAsync();
    Task DisconnectAsync();
    Task SendDataAsync(List<MonitoringData> data);
    Task SendHeartbeatAsync();
    bool IsConnected { get; }
}
