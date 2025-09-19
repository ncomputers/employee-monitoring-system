namespace EmployeeMonitoringAgent.Services;

public interface IAgentService
{
    Task InitializeAsync();
    Task SendHeartbeatAsync();
    Task RegisterWithServerAsync();
    string AgentId { get; }
    string ComputerName { get; }
}
