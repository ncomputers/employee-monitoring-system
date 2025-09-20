import os
import json
import uuid
import tempfile
import subprocess
import shutil
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from datetime import datetime
from app.schemas.agent import AgentGenerationRequest, AgentGenerationResponse, AgentCapabilities
from app.core.config import settings

class AgentGenerationService:
    def __init__(self):
        self.templates_dir = Path("templates/agents")
        self.output_dir = Path("generated_agents")
        self.temp_dir = Path(tempfile.gettempdir()) / "agent_generation"
        
        # Ensure directories exist
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize templates
        self._initialize_templates()
    
    def _initialize_templates(self):
        """Initialize agent templates if they don't exist"""
        if not (self.templates_dir / "agent_source.cs").exists():
            self._create_agent_source_template()
        if not (self.templates_dir / "agent_config.json").exists():
            self._create_agent_config_template()
        if not (self.templates_dir / "agent_project.csproj").exists():
            self._create_agent_project_template()
        if not (self.templates_dir / "installer.bat").exists():
            self._create_installer_template()
        if not (self.templates_dir / "installer.ps1").exists():
            self._create_powershell_installer_template()
    
    def _create_agent_source_template(self):
        """Create the main agent source code template"""
        template = '''using System;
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
}'''
        
        with open(self.templates_dir / "agent_source.cs", "w", encoding="utf-8") as f:
            f.write(template)
    
    def _create_agent_config_template(self):
        """Create agent configuration template"""
        template = '''{
  "AgentConfiguration": {
    "AgentId": "{{AGENT_ID}}",
    "ServerUrl": "{{SERVER_URL}}",
    "AgentName": "{{AGENT_NAME}}",
    "HeartbeatInterval": {{HEARTBEAT_INTERVAL}},
    "DataSyncInterval": {{DATA_SYNC_INTERVAL}},
    "TrackApplications": {{TRACK_APPLICATIONS}},
    "TrackWebsites": {{TRACK_WEBSITES}},
    "TrackKeystrokes": {{TRACK_KEYSTROKES}},
    "TrackScreenshots": {{TRACK_SCREENSHOTS}},
    "TrackFileAccess": {{TRACK_FILE_ACCESS}},
    "AllowedApplications": {{ALLOWED_APPLICATIONS}},
    "BlockedApplications": {{BLOCKED_APPLICATIONS}},
    "AllowedWebsites": {{ALLOWED_WEBSITES}},
    "BlockedWebsites": {{BLOCKED_WEBSITES}},
    "WorkHoursStart": "{{WORK_HOURS_START}}",
    "WorkHoursEnd": "{{WORK_HOURS_END}}",
    "WorkDays": [{{WORK_DAYS}}]
  }
}'''
        
        with open(self.templates_dir / "agent_config.json", "w", encoding="utf-8") as f:
            f.write(template)
    
    def _create_agent_project_template(self):
        """Create .NET project file template"""
        template = '''<Project Sdk="Microsoft.NET.Sdk.Worker">

  <PropertyGroup>
    <TargetFramework>net6.0</TargetFramework>
    <Nullable>enable</Nullable>
    <ImplicitUsings>enable</ImplicitUsings>
    <UserSecretsId>dotnet-EmployeeMonitoringAgent-{{AGENT_ID}}</UserSecretsId>
    <OutputType>Exe</OutputType>
    <AssemblyName>EmployeeMonitoringAgent</AssemblyName>
    <RootNamespace>EmployeeMonitoringAgent</RootNamespace>
    <PublishSingleFile>true</PublishSingleFile>
    <SelfContained>true</SelfContained>
    <RuntimeIdentifier>win-x64</RuntimeIdentifier>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.Extensions.Hosting" Version="6.0.1" />
    <PackageReference Include="Microsoft.Extensions.Hosting.WindowsServices" Version="6.0.1" />
    <PackageReference Include="Microsoft.Extensions.Logging" Version="6.0.0" />
    <PackageReference Include="Microsoft.Extensions.Logging.EventLog" Version="6.0.0" />
    <PackageReference Include="Microsoft.Extensions.Configuration" Version="6.0.1" />
    <PackageReference Include="Microsoft.Extensions.Configuration.Json" Version="6.0.0" />
    <PackageReference Include="System.Text.Json" Version="6.0.0" />
  </ItemGroup>

  <ItemGroup>
    <None Update="appsettings.json">
      <CopyToOutputDirectory>PreserveNewest</CopyToOutputDirectory>
    </None>
  </ItemGroup>

</Project>'''
        
        with open(self.templates_dir / "agent_project.csproj", "w", encoding="utf-8") as f:
            f.write(template)
    
    def _create_installer_template(self):
        """Create batch installer template"""
        template = '''@echo off
echo Installing Employee Monitoring Agent...

REM Set server URL
set SERVER_URL={{SERVER_URL}}
set AGENT_NAME={{AGENT_NAME}}

REM Create service directory
set SERVICE_DIR=C:\\Program Files\\EmployeeMonitoringAgent
if not exist "%SERVICE_DIR%" mkdir "%SERVICE_DIR%"

REM Copy agent files
echo Copying agent files...
copy "EmployeeMonitoringAgent.exe" "%SERVICE_DIR%\\"
copy "appsettings.json" "%SERVICE_DIR%\\"

REM Create configuration
echo Creating configuration...
echo {{
echo   "AgentConfiguration": {{
echo     "AgentId": "{{AGENT_ID}}",
echo     "ServerUrl": "%SERVER_URL%",
echo     "AgentName": "%AGENT_NAME%",
echo     "HeartbeatInterval": {{HEARTBEAT_INTERVAL}},
echo     "DataSyncInterval": {{DATA_SYNC_INTERVAL}},
echo     "TrackApplications": {{TRACK_APPLICATIONS}},
echo     "TrackWebsites": {{TRACK_WEBSITES}},
echo     "TrackKeystrokes": {{TRACK_KEYSTROKES}},
echo     "TrackScreenshots": {{TRACK_SCREENSHOTS}},
echo     "TrackFileAccess": {{TRACK_FILE_ACCESS}},
echo     "AllowedApplications": {{ALLOWED_APPLICATIONS}},
echo     "BlockedApplications": {{BLOCKED_APPLICATIONS}},
echo     "AllowedWebsites": {{ALLOWED_WEBSITES}},
echo     "BlockedWebsites": {{BLOCKED_WEBSITES}},
echo     "WorkHoursStart": "{{WORK_HOURS_START}}",
echo     "WorkHoursEnd": "{{WORK_HOURS_END}}",
echo     "WorkDays": [{{WORK_DAYS}}]
echo   }}
echo }} > "%SERVICE_DIR%\\appsettings.json"

REM Install Windows Service
echo Installing Windows Service...
sc create "EmployeeMonitoringAgent" binPath= "%SERVICE_DIR%\\EmployeeMonitoringAgent.exe" start= auto DisplayName= "Employee Monitoring Agent"

REM Start service
echo Starting service...
sc start "EmployeeMonitoringAgent"

echo Installation completed!
echo Service Name: EmployeeMonitoringAgent
echo Service Directory: %SERVICE_DIR%
echo Server URL: %SERVER_URL%
pause'''
        
        with open(self.templates_dir / "installer.bat", "w", encoding="utf-8") as f:
            f.write(template)
    
    def _create_powershell_installer_template(self):
        """Create PowerShell installer template"""
        template = '''# Employee Monitoring Agent PowerShell Installer
param(
    [string]$ServerUrl = "{{SERVER_URL}}",
    [string]$AgentName = "{{AGENT_NAME}}"
)

Write-Host "Installing Employee Monitoring Agent..." -ForegroundColor Green

# Create service directory
$serviceDir = "C:\\Program Files\\EmployeeMonitoringAgent"
if (!(Test-Path $serviceDir)) {
    New-Item -ItemType Directory -Path $serviceDir -Force | Out-Null
}

# Copy agent files
Write-Host "Copying agent files..." -ForegroundColor Yellow
Copy-Item "EmployeeMonitoringAgent.exe" -Destination "$serviceDir\\" -Force
Copy-Item "appsettings.json" -Destination "$serviceDir\\" -Force

# Create configuration
Write-Host "Creating configuration..." -ForegroundColor Yellow
$config = @{
    AgentConfiguration = @{
        AgentId = "{{AGENT_ID}}"
        ServerUrl = $ServerUrl
        AgentName = $AgentName
        HeartbeatInterval = {{HEARTBEAT_INTERVAL}}
        DataSyncInterval = {{DATA_SYNC_INTERVAL}}
        TrackApplications = {{TRACK_APPLICATIONS}}
        TrackWebsites = {{TRACK_WEBSITES}}
        TrackKeystrokes = {{TRACK_KEYSTROKES}}
        TrackScreenshots = {{TRACK_SCREENSHOTS}}
        TrackFileAccess = {{TRACK_FILE_ACCESS}}
        AllowedApplications = @({{ALLOWED_APPLICATIONS}})
        BlockedApplications = @({{BLOCKED_APPLICATIONS}})
        AllowedWebsites = @({{ALLOWED_WEBSITES}})
        BlockedWebsites = @({{BLOCKED_WEBSITES}})
        WorkHoursStart = "{{WORK_HOURS_START}}"
        WorkHoursEnd = "{{WORK_HOURS_END}}"
        WorkDays = @({{WORK_DAYS}})
    }
} | ConvertTo-Json -Depth 10

$config | Out-File -FilePath "$serviceDir\\appsettings.json" -Encoding UTF8

# Install Windows Service
$serviceName = "EmployeeMonitoringAgent"
$serviceDisplayName = "Employee Monitoring Agent"
$serviceDescription = "Monitors employee computer activity"

# Check if service already exists
if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {
    Write-Host "Stopping existing service..." -ForegroundColor Yellow
    Stop-Service -Name $serviceName -Force -ErrorAction SilentlyContinue
    sc.exe delete $serviceName
}

# Create service
Write-Host "Creating Windows Service..." -ForegroundColor Yellow
New-Service -Name $serviceName -BinaryPathName "$serviceDir\\EmployeeMonitoringAgent.exe" -DisplayName $serviceDisplayName -Description $serviceDescription -StartupType Automatic

# Start service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName

Write-Host "Employee Monitoring Agent installed successfully!" -ForegroundColor Green
Write-Host "Service Name: $serviceName" -ForegroundColor Cyan
Write-Host "Service Directory: $serviceDir" -ForegroundColor Cyan
Write-Host "Server URL: $ServerUrl" -ForegroundColor Cyan'''
        
        with open(self.templates_dir / "installer.ps1", "w", encoding="utf-8") as f:
            f.write(template)
    
    def generate_agent(self, request: AgentGenerationRequest) -> AgentGenerationResponse:
        """Generate agent executable and related files"""
        try:
            # Generate unique agent ID
            agent_id = str(uuid.uuid4())
            
            # Create temporary directory for this generation
            temp_agent_dir = self.temp_dir / agent_id
            temp_agent_dir.mkdir(parents=True, exist_ok=True)
            
            # Prepare template variables
            template_vars = self._prepare_template_variables(request, agent_id)
            
            # Generate source files
            generated_files = []
            
            # Generate main source file
            source_file = self._generate_source_file(temp_agent_dir, template_vars)
            generated_files.append(source_file)
            
            # Generate project file
            project_file = self._generate_project_file(temp_agent_dir, template_vars)
            generated_files.append(project_file)
            
            # Generate configuration file
            config_file = self._generate_config_file(temp_agent_dir, template_vars)
            generated_files.append(config_file)
            
            # Compile the agent
            executable_file = self._compile_agent(temp_agent_dir, agent_id)
            if executable_file:
                generated_files.append(executable_file)
            
            # Generate installer files
            installer_files = []
            if request.include_installer:
                installer_files.extend(self._generate_installer_files(temp_agent_dir, template_vars))
            
            # Move files to output directory
            output_agent_dir = self.output_dir / agent_id
            output_agent_dir.mkdir(parents=True, exist_ok=True)
            
            for file_path in generated_files + installer_files:
                if file_path and file_path.exists():
                    shutil.copy2(file_path, output_agent_dir)
            
            # Create download URLs
            download_urls = {
                "executable": f"/api/agents/download/{agent_id}/executable",
                "config": f"/api/agents/download/{agent_id}/config",
                "installer_bat": f"/api/agents/download/{agent_id}/installer.bat",
                "installer_ps1": f"/api/agents/download/{agent_id}/installer.ps1"
            }
            
            # Clean up temporary directory
            shutil.rmtree(temp_agent_dir, ignore_errors=True)
            
            return AgentGenerationResponse(
                success=True,
                message="Agent generated successfully",
                agent_id=agent_id,
                download_urls=download_urls,
                generated_files=[f.name for f in output_agent_dir.iterdir()]
            )
            
        except Exception as e:
            return AgentGenerationResponse(
                success=False,
                message="Failed to generate agent",
                error=str(e)
            )
    
    def _prepare_template_variables(self, request: AgentGenerationRequest, agent_id: str) -> Dict[str, str]:
        """Prepare template variables for agent generation"""
        capabilities = request.capabilities or AgentCapabilities()
        
        return {
            "AGENT_ID": agent_id,
            "SERVER_URL": request.server_url,
            "AGENT_NAME": request.agent_name or "GeneratedAgent",
            "AGENT_VERSION": request.version,
            "HEARTBEAT_INTERVAL": "30",
            "DATA_SYNC_INTERVAL": "60",
            "TRACK_APPLICATIONS": str(capabilities.track_applications).lower(),
            "TRACK_WEBSITES": str(capabilities.track_websites).lower(),
            "TRACK_KEYSTROKES": str(capabilities.track_keystrokes).lower(),
            "TRACK_SCREENSHOTS": str(capabilities.track_screenshots).lower(),
            "TRACK_FILE_ACCESS": str(capabilities.track_file_access).lower(),
            "ALLOWED_APPLICATIONS": "[]",
            "BLOCKED_APPLICATIONS": "[]",
            "ALLOWED_WEBSITES": "[]",
            "BLOCKED_WEBSITES": "[]",
            "WORK_HOURS_START": "09:00",
            "WORK_HOURS_END": "17:00",
            "WORK_DAYS": "1, 2, 3, 4, 5"
        }
    
    def _generate_source_file(self, temp_dir: Path, template_vars: Dict[str, str]) -> Path:
        """Generate the main agent source file"""
        source_template = self.templates_dir / "agent_source.cs"
        output_file = temp_dir / "Program.cs"
        
        with open(source_template, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Replace template variables
        for key, value in template_vars.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        
        return output_file
    
    def _generate_project_file(self, temp_dir: Path, template_vars: Dict[str, str]) -> Path:
        """Generate the .NET project file"""
        project_template = self.templates_dir / "agent_project.csproj"
        output_file = temp_dir / "EmployeeMonitoringAgent.csproj"
        
        with open(project_template, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Replace template variables
        for key, value in template_vars.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        
        return output_file
    
    def _generate_config_file(self, temp_dir: Path, template_vars: Dict[str, str]) -> Path:
        """Generate the agent configuration file"""
        config_template = self.templates_dir / "agent_config.json"
        output_file = temp_dir / "appsettings.json"
        
        with open(config_template, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Replace template variables
        for key, value in template_vars.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        
        return output_file
    
    def _compile_agent(self, temp_dir: Path, agent_id: str) -> Optional[Path]:
        """Compile the .NET agent executable"""
        try:
            # Check if dotnet is available
            result = subprocess.run(["dotnet", "--version"], capture_output=True, text=True)
            if result.returncode != 0:
                print("Warning: .NET SDK not found. Agent compilation skipped.")
                return None
            
            # Build the project
            build_result = subprocess.run(
                ["dotnet", "publish", "-c", "Release", "-r", "win-x64", "--self-contained", "true"],
                cwd=temp_dir,
                capture_output=True,
                text=True
            )
            
            if build_result.returncode != 0:
                print(f"Build failed: {build_result.stderr}")
                return None
            
            # Find the generated executable
            publish_dir = temp_dir / "bin" / "Release" / "net6.0" / "win-x64" / "publish"
            executable = publish_dir / "EmployeeMonitoringAgent.exe"
            
            if executable.exists():
                return executable
            else:
                print("Executable not found after build")
                return None
                
        except Exception as e:
            print(f"Error compiling agent: {e}")
            return None
    
    def _generate_installer_files(self, temp_dir: Path, template_vars: Dict[str, str]) -> List[Path]:
        """Generate installer files"""
        installer_files = []
        
        # Generate batch installer
        bat_template = self.templates_dir / "installer.bat"
        bat_output = temp_dir / "install-agent.bat"
        
        with open(bat_template, "r", encoding="utf-8") as f:
            content = f.read()
        
        for key, value in template_vars.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        
        with open(bat_output, "w", encoding="utf-8") as f:
            f.write(content)
        
        installer_files.append(bat_output)
        
        # Generate PowerShell installer
        ps1_template = self.templates_dir / "installer.ps1"
        ps1_output = temp_dir / "install-agent.ps1"
        
        with open(ps1_template, "r", encoding="utf-8") as f:
            content = f.read()
        
        for key, value in template_vars.items():
            content = content.replace(f"{{{{{key}}}}}", value)
        
        with open(ps1_output, "w", encoding="utf-8") as f:
            f.write(content)
        
        installer_files.append(ps1_output)
        
        return installer_files
    
    def get_agent_file(self, agent_id: str, file_type: str) -> Optional[Path]:
        """Get a specific agent file for download"""
        agent_dir = self.output_dir / agent_id
        
        if not agent_dir.exists():
            return None
        
        file_mapping = {
            "executable": "EmployeeMonitoringAgent.exe",
            "config": "appsettings.json",
            "installer.bat": "install-agent.bat",
            "installer.ps1": "install-agent.ps1"
        }
        
        filename = file_mapping.get(file_type)
        if not filename:
            return None
        
        file_path = agent_dir / filename
        return file_path if file_path.exists() else None
