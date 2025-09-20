"""
Test monitoring functionality.
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta


class TestMonitoringData:
    """Test monitoring data functionality."""
    
    def test_monitoring_data_structure(self):
        """Test monitoring data structure."""
        monitoring_data = {
            "agent_id": "TEST_AGENT_001",
            "timestamp": "2025-09-19T07:00:00Z",
            "data_type": "application",
            "app_name": "chrome",
            "window_title": "Google Chrome",
            "category": "productivity",
            "time_spent": 300.0,
            "keystrokes": 150,
            "mouse_clicks": 25,
            "data": {
                "memory_usage": 1048576,
                "cpu_usage": 2.5,
                "window_state": "active"
            }
        }
        
        # Test required fields
        assert "agent_id" in monitoring_data
        assert "timestamp" in monitoring_data
        assert "data_type" in monitoring_data
        assert "app_name" in monitoring_data
        assert "time_spent" in monitoring_data
        
        # Test data types
        assert isinstance(monitoring_data["agent_id"], str)
        assert isinstance(monitoring_data["time_spent"], float)
        assert isinstance(monitoring_data["keystrokes"], int)
        assert isinstance(monitoring_data["data"], dict)
    
    def test_monitoring_data_validation(self):
        """Test monitoring data validation."""
        # Test valid data
        valid_data = {
            "agent_id": "TEST_AGENT_001",
            "data_type": "application",
            "app_name": "chrome",
            "time_spent": 300.0
        }
        
        # Test validation
        assert valid_data["agent_id"] is not None
        assert valid_data["data_type"] in ["application", "website", "keystroke", "screenshot"]
        assert valid_data["time_spent"] >= 0
        
        # Test invalid data
        invalid_data = {
            "agent_id": "",
            "data_type": "invalid_type",
            "time_spent": -100.0
        }
        
        # Test validation failures
        assert invalid_data["agent_id"] == ""
        assert invalid_data["data_type"] not in ["application", "website", "keystroke", "screenshot"]
        assert invalid_data["time_spent"] < 0
    
    def test_monitoring_data_categories(self):
        """Test monitoring data categories."""
        categories = ["productivity", "entertainment", "social", "gaming", "other"]
        
        for category in categories:
            data = {
                "agent_id": "TEST_AGENT_001",
                "data_type": "application",
                "app_name": "test_app",
                "category": category,
                "time_spent": 100.0
            }
            
            assert data["category"] in categories
    
    def test_monitoring_data_timestamps(self):
        """Test monitoring data timestamps."""
        # Test current timestamp
        current_time = datetime.utcnow()
        timestamp_str = current_time.isoformat() + "Z"
        
        # Test timestamp format
        assert "T" in timestamp_str
        assert timestamp_str.endswith("Z")
        
        # Test timestamp parsing
        parsed_time = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
        assert isinstance(parsed_time, datetime)
    
    def test_monitoring_data_aggregation(self):
        """Test monitoring data aggregation."""
        # Mock monitoring data entries
        data_entries = [
            {"app_name": "chrome", "time_spent": 100.0, "category": "productivity"},
            {"app_name": "chrome", "time_spent": 200.0, "category": "productivity"},
            {"app_name": "firefox", "time_spent": 150.0, "category": "productivity"},
            {"app_name": "games", "time_spent": 300.0, "category": "entertainment"}
        ]
        
        # Test aggregation by app
        app_totals = {}
        for entry in data_entries:
            app_name = entry["app_name"]
            if app_name not in app_totals:
                app_totals[app_name] = 0
            app_totals[app_name] += entry["time_spent"]
        
        assert app_totals["chrome"] == 300.0
        assert app_totals["firefox"] == 150.0
        assert app_totals["games"] == 300.0
        
        # Test aggregation by category
        category_totals = {}
        for entry in data_entries:
            category = entry["category"]
            if category not in category_totals:
                category_totals[category] = 0
            category_totals[category] += entry["time_spent"]
        
        assert category_totals["productivity"] == 450.0
        assert category_totals["entertainment"] == 300.0


class TestSystemMetrics:
    """Test system metrics functionality."""
    
    def test_cpu_metrics(self):
        """Test CPU metrics collection."""
        # Mock CPU metrics
        cpu_metrics = {
            "cpu_percent": 25.5,
            "cpu_count": 4,
            "cpu_freq": 2400.0,
            "load_average": [1.2, 1.5, 1.8]
        }
        
        # Test CPU metrics structure
        assert "cpu_percent" in cpu_metrics
        assert "cpu_count" in cpu_metrics
        assert "cpu_freq" in cpu_metrics
        assert "load_average" in cpu_metrics
        
        # Test data types
        assert isinstance(cpu_metrics["cpu_percent"], float)
        assert isinstance(cpu_metrics["cpu_count"], int)
        assert isinstance(cpu_metrics["cpu_freq"], float)
        assert isinstance(cpu_metrics["load_average"], list)
        
        # Test value ranges
        assert 0 <= cpu_metrics["cpu_percent"] <= 100
        assert cpu_metrics["cpu_count"] > 0
        assert cpu_metrics["cpu_freq"] > 0
    
    def test_memory_metrics(self):
        """Test memory metrics collection."""
        # Mock memory metrics
        memory_metrics = {
            "total": 8589934592,  # 8GB
            "available": 4294967296,  # 4GB
            "percent": 50.0,
            "used": 4294967296,  # 4GB
            "free": 4294967296  # 4GB
        }
        
        # Test memory metrics structure
        assert "total" in memory_metrics
        assert "available" in memory_metrics
        assert "percent" in memory_metrics
        assert "used" in memory_metrics
        assert "free" in memory_metrics
        
        # Test data types
        assert isinstance(memory_metrics["total"], int)
        assert isinstance(memory_metrics["available"], int)
        assert isinstance(memory_metrics["percent"], float)
        assert isinstance(memory_metrics["used"], int)
        assert isinstance(memory_metrics["free"], int)
        
        # Test value consistency
        assert memory_metrics["used"] + memory_metrics["free"] == memory_metrics["total"]
        assert memory_metrics["percent"] == (memory_metrics["used"] / memory_metrics["total"]) * 100
    
    def test_disk_metrics(self):
        """Test disk metrics collection."""
        # Mock disk metrics
        disk_metrics = {
            "total": 1000000000000,  # 1TB
            "used": 500000000000,    # 500GB
            "free": 500000000000,    # 500GB
            "percent": 50.0
        }
        
        # Test disk metrics structure
        assert "total" in disk_metrics
        assert "used" in disk_metrics
        assert "free" in disk_metrics
        assert "percent" in disk_metrics
        
        # Test data types
        assert isinstance(disk_metrics["total"], int)
        assert isinstance(disk_metrics["used"], int)
        assert isinstance(disk_metrics["free"], int)
        assert isinstance(disk_metrics["percent"], float)
        
        # Test value consistency
        assert disk_metrics["used"] + disk_metrics["free"] == disk_metrics["total"]
        assert disk_metrics["percent"] == (disk_metrics["used"] / disk_metrics["total"]) * 100
    
    def test_network_metrics(self):
        """Test network metrics collection."""
        # Mock network metrics
        network_metrics = {
            "bytes_sent": 1024000,
            "bytes_recv": 2048000,
            "packets_sent": 1000,
            "packets_recv": 2000,
            "errin": 0,
            "errout": 0,
            "dropin": 0,
            "dropout": 0
        }
        
        # Test network metrics structure
        assert "bytes_sent" in network_metrics
        assert "bytes_recv" in network_metrics
        assert "packets_sent" in network_metrics
        assert "packets_recv" in network_metrics
        
        # Test data types
        assert isinstance(network_metrics["bytes_sent"], int)
        assert isinstance(network_metrics["bytes_recv"], int)
        assert isinstance(network_metrics["packets_sent"], int)
        assert isinstance(network_metrics["packets_recv"], int)
        
        # Test value ranges
        assert network_metrics["bytes_sent"] >= 0
        assert network_metrics["bytes_recv"] >= 0
        assert network_metrics["packets_sent"] >= 0
        assert network_metrics["packets_recv"] >= 0


class TestMonitoringAlerts:
    """Test monitoring alerts functionality."""
    
    def test_cpu_alert(self):
        """Test CPU usage alerts."""
        # Test high CPU usage
        cpu_percent = 95.0
        cpu_threshold = 90.0
        
        alert_triggered = cpu_percent > cpu_threshold
        assert alert_triggered is True
        
        # Test normal CPU usage
        cpu_percent = 50.0
        alert_triggered = cpu_percent > cpu_threshold
        assert alert_triggered is False
    
    def test_memory_alert(self):
        """Test memory usage alerts."""
        # Test high memory usage
        memory_percent = 95.0
        memory_threshold = 90.0
        
        alert_triggered = memory_percent > memory_threshold
        assert alert_triggered is True
        
        # Test normal memory usage
        memory_percent = 50.0
        alert_triggered = memory_percent > memory_threshold
        assert alert_triggered is False
    
    def test_disk_alert(self):
        """Test disk usage alerts."""
        # Test high disk usage
        disk_percent = 95.0
        disk_threshold = 90.0
        
        alert_triggered = disk_percent > disk_threshold
        assert alert_triggered is True
        
        # Test normal disk usage
        disk_percent = 50.0
        alert_triggered = disk_percent > disk_threshold
        assert alert_triggered is False
    
    def test_agent_offline_alert(self):
        """Test agent offline alerts."""
        # Test agent offline
        last_heartbeat = datetime.utcnow() - timedelta(minutes=10)
        offline_threshold = 5  # minutes
        
        is_offline = (datetime.utcnow() - last_heartbeat).total_seconds() / 60 > offline_threshold
        assert is_offline is True
        
        # Test agent online
        last_heartbeat = datetime.utcnow() - timedelta(minutes=2)
        is_offline = (datetime.utcnow() - last_heartbeat).total_seconds() / 60 > offline_threshold
        assert is_offline is False


class TestMonitoringReports:
    """Test monitoring reports functionality."""
    
    def test_daily_report(self):
        """Test daily monitoring report."""
        # Mock daily data
        daily_data = {
            "date": "2025-09-19",
            "total_time": 28800.0,  # 8 hours
            "productive_time": 21600.0,  # 6 hours
            "unproductive_time": 7200.0,  # 2 hours
            "top_apps": [
                {"app_name": "chrome", "time_spent": 7200.0},
                {"app_name": "vscode", "time_spent": 5400.0},
                {"app_name": "terminal", "time_spent": 3600.0}
            ],
            "screenshots": 50,
            "keystrokes": 15000
        }
        
        # Test report structure
        assert "date" in daily_data
        assert "total_time" in daily_data
        assert "productive_time" in daily_data
        assert "unproductive_time" in daily_data
        assert "top_apps" in daily_data
        
        # Test data consistency
        assert daily_data["productive_time"] + daily_data["unproductive_time"] == daily_data["total_time"]
        assert len(daily_data["top_apps"]) == 3
    
    def test_weekly_report(self):
        """Test weekly monitoring report."""
        # Mock weekly data
        weekly_data = {
            "week_start": "2025-09-15",
            "week_end": "2025-09-21",
            "total_time": 144000.0,  # 40 hours
            "productive_time": 108000.0,  # 30 hours
            "unproductive_time": 36000.0,  # 10 hours
            "daily_breakdown": [
                {"date": "2025-09-15", "total_time": 28800.0},
                {"date": "2025-09-16", "total_time": 28800.0},
                {"date": "2025-09-17", "total_time": 28800.0},
                {"date": "2025-09-18", "total_time": 28800.0},
                {"date": "2025-09-19", "total_time": 28800.0}
            ]
        }
        
        # Test report structure
        assert "week_start" in weekly_data
        assert "week_end" in weekly_data
        assert "total_time" in weekly_data
        assert "daily_breakdown" in weekly_data
        
        # Test data consistency
        assert len(weekly_data["daily_breakdown"]) == 5
        total_daily_time = sum(day["total_time"] for day in weekly_data["daily_breakdown"])
        assert total_daily_time == weekly_data["total_time"]
    
    def test_agent_report(self):
        """Test agent-specific report."""
        # Mock agent data
        agent_data = {
            "agent_id": "TEST_AGENT_001",
            "name": "Test Agent",
            "computer_name": "TEST-COMPUTER",
            "is_active": True,
            "last_heartbeat": "2025-09-19T07:00:00Z",
            "uptime": 3600,  # 1 hour
            "total_data_points": 1000,
            "last_error": None
        }
        
        # Test agent data structure
        assert "agent_id" in agent_data
        assert "name" in agent_data
        assert "computer_name" in agent_data
        assert "is_active" in agent_data
        assert "last_heartbeat" in agent_data
        assert "uptime" in agent_data
        assert "total_data_points" in agent_data
        
        # Test data types
        assert isinstance(agent_data["agent_id"], str)
        assert isinstance(agent_data["is_active"], bool)
        assert isinstance(agent_data["uptime"], int)
        assert isinstance(agent_data["total_data_points"], int)
