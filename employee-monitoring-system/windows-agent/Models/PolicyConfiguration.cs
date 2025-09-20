using System;
using System.Collections.Generic;
using System.Text.Json.Serialization;

namespace EmployeeMonitoringAgent.Models
{
    public class PolicyConfiguration
    {
        [JsonPropertyName("id")]
        public int Id { get; set; }

        [JsonPropertyName("name")]
        public string Name { get; set; } = string.Empty;

        [JsonPropertyName("description")]
        public string? Description { get; set; }

        [JsonPropertyName("isActive")]
        public bool IsActive { get; set; } = true;

        [JsonPropertyName("trackApplications")]
        public bool TrackApplications { get; set; } = true;

        [JsonPropertyName("trackWebsites")]
        public bool TrackWebsites { get; set; } = true;

        [JsonPropertyName("trackKeystrokes")]
        public bool TrackKeystrokes { get; set; } = false;

        [JsonPropertyName("trackScreenshots")]
        public bool TrackScreenshots { get; set; } = false;

        [JsonPropertyName("trackFileAccess")]
        public bool TrackFileAccess { get; set; } = false;

        [JsonPropertyName("allowedApplications")]
        public List<string> AllowedApplications { get; set; } = new List<string>();

        [JsonPropertyName("blockedApplications")]
        public List<string> BlockedApplications { get; set; } = new List<string>();

        [JsonPropertyName("allowedWebsites")]
        public List<string> AllowedWebsites { get; set; } = new List<string>();

        [JsonPropertyName("blockedWebsites")]
        public List<string> BlockedWebsites { get; set; } = new List<string>();

        [JsonPropertyName("workHoursStart")]
        public string WorkHoursStart { get; set; } = "09:00";

        [JsonPropertyName("workHoursEnd")]
        public string WorkHoursEnd { get; set; } = "17:00";

        [JsonPropertyName("workDays")]
        public List<int> WorkDays { get; set; } = new List<int> { 1, 2, 3, 4, 5 }; // Monday to Friday

        [JsonPropertyName("createdAt")]
        public DateTime CreatedAt { get; set; }

        [JsonPropertyName("updatedAt")]
        public DateTime? UpdatedAt { get; set; }

        // Helper methods
        public bool IsWorkTime()
        {
            var now = DateTime.Now;
            var currentDay = (int)now.DayOfWeek;
            var currentTime = now.TimeOfDay;

            // Check if current day is a work day
            if (!WorkDays.Contains(currentDay))
                return false;

            // Parse work hours
            if (TimeSpan.TryParse(WorkHoursStart, out var startTime) &&
                TimeSpan.TryParse(WorkHoursEnd, out var endTime))
            {
                return currentTime >= startTime && currentTime <= endTime;
            }

            return true; // Default to work time if parsing fails
        }

        public bool IsApplicationAllowed(string applicationName)
        {
            if (!TrackApplications)
                return false;

            // If there are allowed applications, check if this one is in the list
            if (AllowedApplications.Count > 0)
                return AllowedApplications.Contains(applicationName, StringComparer.OrdinalIgnoreCase);

            // If there are blocked applications, check if this one is NOT in the list
            if (BlockedApplications.Count > 0)
                return !BlockedApplications.Contains(applicationName, StringComparer.OrdinalIgnoreCase);

            return true; // Default to allowed if no restrictions
        }

        public bool IsWebsiteAllowed(string websiteUrl)
        {
            if (!TrackWebsites)
                return false;

            // If there are allowed websites, check if this one is in the list
            if (AllowedWebsites.Count > 0)
                return AllowedWebsites.Any(url => websiteUrl.Contains(url, StringComparison.OrdinalIgnoreCase));

            // If there are blocked websites, check if this one is NOT in the list
            if (BlockedWebsites.Count > 0)
                return !BlockedWebsites.Any(url => websiteUrl.Contains(url, StringComparison.OrdinalIgnoreCase));

            return true; // Default to allowed if no restrictions
        }

        public bool ShouldTrack()
        {
            return IsActive && IsWorkTime();
        }
    }
}

