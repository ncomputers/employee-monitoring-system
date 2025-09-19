namespace EmployeeMonitoringAgent.Models;

public class AgentConfiguration
{
    public string AgentId { get; set; } = string.Empty;
    public string ServerUrl { get; set; } = "http://localhost:8000";
    public string AgentName { get; set; } = Environment.MachineName;
    public int HeartbeatInterval { get; set; } = 30; // seconds
    public int DataSyncInterval { get; set; } = 60; // seconds
    
    // Monitoring settings
    public bool TrackApplications { get; set; } = true;
    public bool TrackWebsites { get; set; } = true;
    public bool TrackKeystrokes { get; set; } = false;
    public bool TrackScreenshots { get; set; } = false;
    public bool TrackFileAccess { get; set; } = false;
    
    // Policy settings
    public List<string> AllowedApplications { get; set; } = new();
    public List<string> BlockedApplications { get; set; } = new();
    public List<string> AllowedWebsites { get; set; } = new();
    public List<string> BlockedWebsites { get; set; } = new();
    
    // Time restrictions
    public string WorkHoursStart { get; set; } = "09:00";
    public string WorkHoursEnd { get; set; } = "17:00";
    public List<int> WorkDays { get; set; } = new() { 1, 2, 3, 4, 5 }; // Monday to Friday
}
