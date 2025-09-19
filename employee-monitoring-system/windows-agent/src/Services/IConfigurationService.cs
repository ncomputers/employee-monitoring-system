using EmployeeMonitoringAgent.Models;

namespace EmployeeMonitoringAgent.Services;

public interface IConfigurationService
{
    AgentConfiguration GetConfiguration();
    Task SaveConfigurationAsync(AgentConfiguration configuration);
    Task LoadConfigurationAsync();
}
