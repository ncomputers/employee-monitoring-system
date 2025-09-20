# Development Mode Guide

This guide explains how to use the Employee Monitoring System in development mode, where authentication is disabled for easier development and testing.

## 🚨 Important Warnings

- **NEVER use development mode in production!**
- **Authentication is completely disabled in development mode**
- **All API endpoints are accessible without authentication**
- **This mode is intended for development and testing only**

## Quick Start

### Starting the System in Development Mode

```bash
# Start all services with development mode
python manage.py --start --dev

# Or start specific services
python manage.py --start --service backend --dev
```

### What Happens in Development Mode

1. **Backend**: All authentication requirements are bypassed
2. **Frontend**: Automatically skips login and redirects to dashboard
3. **API**: All endpoints work without JWT tokens
4. **Warnings**: Clear indicators show that authentication is disabled

## Features

### Backend Changes

- **Authentication Bypass**: All API endpoints work without authentication
- **Mock User**: A development user is automatically provided
- **Development Status**: `/dev-status` endpoint shows current mode
- **Clear Warnings**: Console shows development mode warnings

### Frontend Changes

- **Auto-Redirect**: Login page automatically redirects to dashboard
- **No Token Required**: API calls work without authentication tokens
- **Visual Indicators**: 
  - Warning banner at top of page
  - "DEV MODE" badge in navigation
  - Console warnings

### API Endpoints

All API endpoints work without authentication in development mode:

- `GET /api/agents/` - List all agents
- `POST /api/agents/` - Create new agent
- `GET /api/policies/` - List all policies
- `POST /api/policies/` - Create new policy
- `GET /api/monitoring/stats/{agent_id}` - Get agent statistics
- `GET /dev-status` - Check development mode status

## Testing

### Run the Test Script

```bash
# Start the system in development mode first
python manage.py --start --dev

# Then run the test script
python test_dev_mode.py
```

### Manual Testing

1. **Start the system**: `python manage.py --start --dev`
2. **Open browser**: Go to `http://localhost:8000` or `http://localhost:3000`
3. **Verify**: You should see the dashboard without login
4. **Check indicators**: Look for "DEV MODE" badge and warning banner

## Configuration

### Environment Variables

You can also set development mode via environment variables:

```bash
export DEVELOPMENT_MODE=true
export DISABLE_AUTH=true
```

### Configuration File

The settings are in `backend/app/core/config.py`:

```python
class Settings(BaseSettings):
    development_mode: bool = False
    disable_auth: bool = False
    # ... other settings
```

## Switching Back to Production Mode

To use the system with authentication enabled:

```bash
# Start without --dev flag
python manage.py --start

# Or explicitly disable development mode
python manage.py --start --no-dev  # (if implemented)
```

## Troubleshooting

### Common Issues

1. **Frontend still shows login page**
   - Check that the backend is running with `--dev` flag
   - Verify the `/dev-status` endpoint returns `development_mode: true`

2. **API calls still require authentication**
   - Ensure the backend was started with `--dev` flag
   - Check the console for development mode warnings

3. **Development mode not detected**
   - Restart the backend with `--dev` flag
   - Check the `/dev-status` endpoint manually

### Debug Commands

```bash
# Check if development mode is active
curl http://localhost:8000/dev-status

# Test API without authentication
curl http://localhost:8000/api/agents/

# Check backend logs
python manage.py --logs
```

## Security Considerations

### Development Mode Security

- **Local Only**: Only use on local development machines
- **No Sensitive Data**: Don't use with real employee data
- **Network Isolation**: Ensure the system is not accessible from external networks
- **Clear Indicators**: Always check for development mode warnings

### Production Deployment

When deploying to production:

1. **Remove --dev flag**: Never use `--dev` in production
2. **Enable Authentication**: Ensure authentication is properly configured
3. **Secure Configuration**: Use proper JWT secrets and database credentials
4. **Environment Variables**: Set production environment variables

## Development Workflow

### Typical Development Session

1. **Start in dev mode**: `python manage.py --start --dev`
2. **Develop features**: Work on frontend/backend without auth concerns
3. **Test functionality**: Use the test script to verify changes
4. **Switch to production**: Test with authentication enabled
5. **Deploy**: Deploy with production settings

### Code Changes

When making changes that affect authentication:

1. **Test in dev mode**: Ensure changes work without auth
2. **Test with auth**: Verify changes work with authentication
3. **Update tests**: Add tests for both modes if needed
4. **Document changes**: Update this guide if needed

## API Reference

### Development Status Endpoint

```http
GET /dev-status
```

Response:
```json
{
  "development_mode": true,
  "authentication_disabled": true,
  "warning": "DEVELOPMENT MODE - Authentication is disabled!"
}
```

### Authentication Bypass

In development mode, all endpoints that normally require authentication will work without it. The system automatically provides a mock user:

```json
{
  "id": 1,
  "username": "dev_user",
  "email": "dev@example.com",
  "is_active": true
}
```

## Support

If you encounter issues with development mode:

1. Check the console output for warnings
2. Verify the `/dev-status` endpoint
3. Restart the system with `--dev` flag
4. Check the logs: `python manage.py --logs`

Remember: Development mode is a convenience feature for development only. Always test with authentication enabled before deploying to production!
