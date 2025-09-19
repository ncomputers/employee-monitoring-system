using EmployeeMonitoringAgent.Models;

namespace EmployeeMonitoringAgent.Services;

public interface IMonitoringService
{
    void StartMonitoring();
    void StopMonitoring();
    Task<List<MonitoringData>> CollectDataAsync();
    bool IsMonitoring { get; }
}
