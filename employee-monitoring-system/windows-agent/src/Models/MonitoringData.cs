namespace EmployeeMonitoringAgent.Models;

public class MonitoringData
{
    public string DataType { get; set; } = string.Empty;
    public Dictionary<string, object> Data { get; set; } = new();
    public DateTime Timestamp { get; set; } = DateTime.UtcNow;
}
