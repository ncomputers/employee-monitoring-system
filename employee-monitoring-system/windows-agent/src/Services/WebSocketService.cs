using EmployeeMonitoringAgent.Models;
using Microsoft.Extensions.Logging;
using System.Net.WebSockets;
using System.Text;
using System.Text.Json;

namespace EmployeeMonitoringAgent.Services;

public class WebSocketService : IWebSocketService
{
    private readonly ILogger<WebSocketService> _logger;
    private readonly IConfigurationService _configService;
    private ClientWebSocket _webSocket;
    private CancellationTokenSource _cancellationTokenSource;

    public bool IsConnected => _webSocket?.State == WebSocketState.Open;

    public WebSocketService(ILogger<WebSocketService> logger, IConfigurationService configService)
    {
        _logger = logger;
        _configService = configService;
    }

    public async Task ConnectAsync()
    {
        try
        {
            var config = _configService.GetConfiguration();
            _webSocket = new ClientWebSocket();
            _cancellationTokenSource = new CancellationTokenSource();

            var uri = new Uri(config.ServerUrl.Replace("http", "ws") + "/ws");
            await _webSocket.ConnectAsync(uri, _cancellationTokenSource.Token);

            _logger.LogInformation("Connected to WebSocket server at {Uri}", uri);

            // Start listening for messages
            _ = Task.Run(ReceiveMessagesAsync);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to connect to WebSocket server");
            throw;
        }
    }

    public async Task DisconnectAsync()
    {
        try
        {
            if (_webSocket?.State == WebSocketState.Open)
            {
                await _webSocket.CloseAsync(WebSocketCloseStatus.NormalClosure, "Agent shutting down", CancellationToken.None);
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error disconnecting from WebSocket server");
        }
        finally
        {
            _webSocket?.Dispose();
            _cancellationTokenSource?.Cancel();
            _logger.LogInformation("Disconnected from WebSocket server");
        }
    }

    public async Task SendDataAsync(List<MonitoringData> data)
    {
        if (!IsConnected || data == null || !data.Any())
            return;

        try
        {
            var message = new
            {
                type = "monitoring_data",
                agent_id = _configService.GetConfiguration().AgentId,
                data = data
            };

            var json = JsonSerializer.Serialize(message);
            var bytes = Encoding.UTF8.GetBytes(json);

            await _webSocket.SendAsync(
                new ArraySegment<byte>(bytes),
                WebSocketMessageType.Text,
                true,
                _cancellationTokenSource.Token
            );

            _logger.LogDebug("Sent {Count} monitoring data items", data.Count);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to send monitoring data");
        }
    }

    public async Task SendHeartbeatAsync()
    {
        if (!IsConnected)
            return;

        try
        {
            var message = new
            {
                type = "agent_heartbeat",
                agent_id = _configService.GetConfiguration().AgentId,
                timestamp = DateTime.UtcNow
            };

            var json = JsonSerializer.Serialize(message);
            var bytes = Encoding.UTF8.GetBytes(json);

            await _webSocket.SendAsync(
                new ArraySegment<byte>(bytes),
                WebSocketMessageType.Text,
                true,
                _cancellationTokenSource.Token
            );

            _logger.LogDebug("Sent heartbeat");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Failed to send heartbeat");
        }
    }

    private async Task ReceiveMessagesAsync()
    {
        var buffer = new byte[1024 * 4];

        try
        {
            while (_webSocket.State == WebSocketState.Open)
            {
                var result = await _webSocket.ReceiveAsync(
                    new ArraySegment<byte>(buffer),
                    _cancellationTokenSource.Token
                );

                if (result.MessageType == WebSocketMessageType.Text)
                {
                    var message = Encoding.UTF8.GetString(buffer, 0, result.Count);
                    await HandleMessageAsync(message);
                }
                else if (result.MessageType == WebSocketMessageType.Close)
                {
                    _logger.LogInformation("WebSocket connection closed by server");
                    break;
                }
            }
        }
        catch (OperationCanceledException)
        {
            _logger.LogInformation("WebSocket receive operation cancelled");
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error receiving WebSocket messages");
        }
    }

    private async Task HandleMessageAsync(string message)
    {
        try
        {
            var messageObj = JsonSerializer.Deserialize<JsonElement>(message);
            var messageType = messageObj.GetProperty("type").GetString();

            switch (messageType)
            {
                case "policy_update":
                    await HandlePolicyUpdateAsync(messageObj);
                    break;
                case "agent_config":
                    await HandleAgentConfigAsync(messageObj);
                    break;
                default:
                    _logger.LogWarning("Unknown message type: {Type}", messageType);
                    break;
            }
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Error handling WebSocket message: {Message}", message);
        }
    }

    private async Task HandlePolicyUpdateAsync(JsonElement message)
    {
        _logger.LogInformation("Received policy update from server");
        // Handle policy update logic here
    }

    private async Task HandleAgentConfigAsync(JsonElement message)
    {
        _logger.LogInformation("Received agent configuration from server");
        // Handle agent configuration update logic here
    }
}
