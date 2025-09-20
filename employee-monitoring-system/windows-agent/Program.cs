using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Logging;
using System.Security.Principal;

namespace EmployeeMonitoringAgent;

public class Program
{
    public static void Main(string[] args)
    {
        // Check for admin privileges
        if (!IsRunningAsAdministrator())
        {
            Console.WriteLine("This application requires administrator privileges.");
            Console.WriteLine("Please run as administrator.");
            Console.WriteLine("Press any key to exit...");
            Console.ReadKey();
            return;
        }

        var builder = Host.CreateDefaultBuilder(args);

        // Configure Windows Service
        builder.UseWindowsService(options =>
        {
            options.ServiceName = "EmployeeMonitoringAgent";
        });

        // Configure services
        builder.ConfigureServices((context, services) =>
        {
            // Add HTTP client
            services.AddSingleton<HttpClient>();
            
            // Add logging
            services.AddLogging(logging =>
            {
                logging.AddEventLog();
                logging.AddConsole();
                logging.SetMinimumLevel(LogLevel.Information);
            });

            // Add hosted service
            services.AddHostedService<Worker>();
        });

        var host = builder.Build();

        // Run the service
        host.Run();
    }

    private static bool IsRunningAsAdministrator()
    {
        try
        {
            var identity = WindowsIdentity.GetCurrent();
            var principal = new WindowsPrincipal(identity);
            return principal.IsInRole(WindowsBuiltInRole.Administrator);
        }
        catch
        {
            return false;
        }
    }
}