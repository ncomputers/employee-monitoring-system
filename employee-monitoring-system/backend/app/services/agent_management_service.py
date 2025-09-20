import os
import json
import shutil
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.agent import Agent
from app.schemas.agent import AgentUpdate, AgentCapabilities

class AgentManagementService:
    def __init__(self):
        self.agents_dir = Path("generated_agents")
        self.agents_dir.mkdir(parents=True, exist_ok=True)
        
        # Agent metadata file
        self.metadata_file = self.agents_dir / "agent_metadata.json"
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict:
        """Load agent metadata from file"""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_metadata(self):
        """Save agent metadata to file"""
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving metadata: {e}")
    
    def register_agent_generation(self, agent_id: str, generation_data: Dict) -> bool:
        """Register a new agent generation in metadata"""
        try:
            self.metadata[agent_id] = {
                "agent_id": agent_id,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "generation_data": generation_data,
                "version": generation_data.get("version", "1.0.0"),
                "status": "generated",
                "download_count": 0,
                "last_downloaded": None,
                "files": {
                    "executable": "EmployeeMonitoringAgent.exe",
                    "config": "appsettings.json",
                    "installer.bat": "install-agent.bat",
                    "installer.ps1": "install-agent.ps1"
                }
            }
            self._save_metadata()
            return True
        except Exception as e:
            print(f"Error registering agent generation: {e}")
            return False
    
    def record_download(self, agent_id: str, file_type: str) -> bool:
        """Record a file download"""
        try:
            if agent_id in self.metadata:
                self.metadata[agent_id]["download_count"] += 1
                self.metadata[agent_id]["last_downloaded"] = datetime.now(timezone.utc).isoformat()
                self._save_metadata()
                return True
            return False
        except Exception as e:
            print(f"Error recording download: {e}")
            return False
    
    def get_agent_metadata(self, agent_id: str) -> Optional[Dict]:
        """Get metadata for a specific agent"""
        return self.metadata.get(agent_id)
    
    def get_all_agent_metadata(self) -> Dict:
        """Get metadata for all agents"""
        return self.metadata
    
    def update_agent_status(self, agent_id: str, status: str) -> bool:
        """Update agent status"""
        try:
            if agent_id in self.metadata:
                self.metadata[agent_id]["status"] = status
                self.metadata[agent_id]["last_updated"] = datetime.now(timezone.utc).isoformat()
                self._save_metadata()
                return True
            return False
        except Exception as e:
            print(f"Error updating agent status: {e}")
            return False
    
    def get_agent_files(self, agent_id: str) -> List[Path]:
        """Get list of files for an agent"""
        agent_dir = self.agents_dir / agent_id
        if not agent_dir.exists():
            return []
        
        return list(agent_dir.iterdir())
    
    def delete_agent_files(self, agent_id: str) -> bool:
        """Delete all files for an agent"""
        try:
            agent_dir = self.agents_dir / agent_id
            if agent_dir.exists():
                shutil.rmtree(agent_dir)
            
            # Remove from metadata
            if agent_id in self.metadata:
                del self.metadata[agent_id]
                self._save_metadata()
            
            return True
        except Exception as e:
            print(f"Error deleting agent files: {e}")
            return False
    
    def get_agent_statistics(self) -> Dict:
        """Get statistics about generated agents"""
        total_agents = len(self.metadata)
        total_downloads = sum(agent.get("download_count", 0) for agent in self.metadata.values())
        
        # Count by status
        status_counts = {}
        for agent in self.metadata.values():
            status = agent.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Count by version
        version_counts = {}
        for agent in self.metadata.values():
            version = agent.get("version", "unknown")
            version_counts[version] = version_counts.get(version, 0) + 1
        
        return {
            "total_agents": total_agents,
            "total_downloads": total_downloads,
            "status_counts": status_counts,
            "version_counts": version_counts,
            "last_generated": max(
                (agent.get("generated_at", "") for agent in self.metadata.values()),
                default=None
            )
        }
    
    def cleanup_old_agents(self, days_old: int = 30) -> int:
        """Clean up agents older than specified days"""
        try:
            cutoff_date = datetime.now(timezone.utc).timestamp() - (days_old * 24 * 60 * 60)
            cleaned_count = 0
            
            agents_to_remove = []
            for agent_id, metadata in self.metadata.items():
                generated_at = metadata.get("generated_at", "")
                if generated_at:
                    try:
                        generated_timestamp = datetime.fromisoformat(generated_at.replace('Z', '+00:00')).timestamp()
                        if generated_timestamp < cutoff_date:
                            agents_to_remove.append(agent_id)
                    except Exception:
                        continue
            
            for agent_id in agents_to_remove:
                if self.delete_agent_files(agent_id):
                    cleaned_count += 1
            
            return cleaned_count
        except Exception as e:
            print(f"Error cleaning up old agents: {e}")
            return 0
    
    def get_agent_versions(self, agent_id: str) -> List[Dict]:
        """Get version history for an agent (if multiple versions exist)"""
        # This would be implemented if we support multiple versions of the same agent
        # For now, return the current version
        metadata = self.get_agent_metadata(agent_id)
        if metadata:
            return [{
                "version": metadata.get("version", "1.0.0"),
                "generated_at": metadata.get("generated_at"),
                "status": metadata.get("status", "unknown")
            }]
        return []
    
    def update_agent_capabilities(self, agent_id: str, capabilities: AgentCapabilities) -> bool:
        """Update agent capabilities in metadata"""
        try:
            if agent_id in self.metadata:
                self.metadata[agent_id]["generation_data"]["capabilities"] = capabilities.model_dump()
                self.metadata[agent_id]["last_updated"] = datetime.now(timezone.utc).isoformat()
                self._save_metadata()
                return True
            return False
        except Exception as e:
            print(f"Error updating agent capabilities: {e}")
            return False
    
    def get_agent_download_urls(self, agent_id: str) -> Dict[str, str]:
        """Get download URLs for an agent"""
        base_url = "/api/agents/download"
        return {
            "executable": f"{base_url}/{agent_id}/executable",
            "config": f"{base_url}/{agent_id}/config",
            "installer.bat": f"{base_url}/{agent_id}/installer.bat",
            "installer.ps1": f"{base_url}/{agent_id}/installer.ps1"
        }
    
    def validate_agent_files(self, agent_id: str) -> Dict[str, bool]:
        """Validate that all expected files exist for an agent"""
        agent_dir = self.agents_dir / agent_id
        validation_results = {}
        
        if not agent_dir.exists():
            return {"error": "Agent directory not found"}
        
        expected_files = {
            "executable": "EmployeeMonitoringAgent.exe",
            "config": "appsettings.json",
            "installer.bat": "install-agent.bat",
            "installer.ps1": "install-agent.ps1"
        }
        
        for file_type, filename in expected_files.items():
            file_path = agent_dir / filename
            validation_results[file_type] = file_path.exists()
        
        return validation_results
    
    def get_agent_health_status(self, agent_id: str) -> Dict:
        """Get health status of an agent based on files and metadata"""
        metadata = self.get_agent_metadata(agent_id)
        if not metadata:
            return {"status": "not_found", "message": "Agent not found"}
        
        file_validation = self.validate_agent_files(agent_id)
        if "error" in file_validation:
            return {"status": "error", "message": file_validation["error"]}
        
        missing_files = [file_type for file_type, exists in file_validation.items() if not exists]
        
        if missing_files:
            return {
                "status": "incomplete",
                "message": f"Missing files: {', '.join(missing_files)}",
                "missing_files": missing_files
            }
        
        return {
            "status": "healthy",
            "message": "All files present and valid",
            "generated_at": metadata.get("generated_at"),
            "version": metadata.get("version"),
            "download_count": metadata.get("download_count", 0)
        }
